"""Voz do Disciplina Fria gerada no próprio PC com Qwen3-TTS (Apache-2.0, uso comercial liberado).

Uso (na raiz do repositório):
    python src/tts_local.py output/<projeto>              # gera assets/audio/<projeto>.wav
    python src/tts_local.py --referencia                  # (re)cria só a voz de referência para ouvir
    python src/tts_local.py --frase "Motivação é para amador."   # teste rápido -> assets/voz/teste.wav

Como a voz fica igual em todos os vídeos:
  1. Uma única vez, a voz é *desenhada* pela descrição em assets/voz/voz.json (modelo VoiceDesign) ou
     vem de uma gravação sua (modo "clone"). O resultado fica em assets/voz/referencia.wav.
  2. Em todo vídeo, o modelo Base *clona* essa referência frase a frase. Mesma referência = mesma voz.

Lê o bloco "Texto limpo para voz IA" do roteiro.md. [pausa curta] e [pausa longa] depois de ponto viram
silêncio exato (pausa_curta / pausa_longa em voz.json); no meio da frase viram reticências.
Placa NVIDIA com 8 GB ou mais: modelos 1.7B em bfloat16. Sem placa: funciona na CPU, bem mais devagar.
"""
import argparse
import gc
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
VOZ_DIR = ROOT / "assets" / "voz"
CFG_FILE = VOZ_DIR / "voz.json"
PADRAO = {
    "modo": "design",
    "design_instrucao": ("Adult Brazilian Portuguese male voice, deep and low-pitched, calm, cold and analytical. "
                         "Slow, deliberate pace with firm, short sentences. Serious documentary narrator, "
                         "no excitement, no smile in the voice, clear diction."),
    "referencia": "assets/voz/referencia.wav",
    "referencia_texto": ("Você não procrastina. Você terceiriza a decisão para o seu humor. "
                         "E o humor nunca assina o compromisso."),
    "tamanho": "1.7B",
    "pausa_curta": 0.30,
    "pausa_longa": 0.75,
    "entre_frases": 0.20,
    "ritmo": 1.0,
    "lote": 6,
    "semente": 7,
}


def cfg() -> dict:
    c = dict(PADRAO)
    if CFG_FILE.exists():
        c.update(json.loads(CFG_FILE.read_text(encoding="utf-8")))
    return c


def salvar_cfg(c: dict) -> None:
    VOZ_DIR.mkdir(parents=True, exist_ok=True)
    CFG_FILE.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------- texto ----------------
def texto_limpo(roteiro: Path) -> str:
    txt = roteiro.read_text(encoding="utf-8")
    m = re.search(r"Texto limpo para voz IA\s*\n(.*)", txt, re.S | re.I)
    if not m:
        sys.exit(f"{roteiro} não tem a seção 'Texto limpo para voz IA'")
    body = m.group(1)
    body = re.split(r"\n#{1,6} ", body)[0]  # para na próxima seção, se houver
    return body.replace("**", "").strip()


def falavel(t: str) -> str:
    """CAIXA ALTA marca ênfase visual; para a voz vira palavra normal (senão pode soletrar)."""
    t = re.sub(r"\s+", " ", t).strip()
    maiuscula = t[:1].isupper()
    t = re.sub(r"\b[A-ZÀ-Ý]{2,}\b", lambda m: m.group(0).lower(), t)
    return t[:1].upper() + t[1:] if maiuscula else t


def pedacos(body: str, c: dict) -> list[tuple[str, float]]:
    """[(frase, silêncio_depois)]. Pausa depois de ponto final vira silêncio exato; pausa no meio da
    frase vira reticências, para a frase continuar com a entonação inteira."""
    body = re.sub(r"(?<=[^\s.!?])\s*\[pausa (?:curta|longa)\]\s*", "… ", body, flags=re.I)
    body = re.sub(r"[,;]\s*…", "…", body)
    out = []
    for f in re.split(r"(?<=[.!?])\s+", body.strip()):
        m = re.match(r"\[pausa (curta|longa)\]\s*", f, re.I)
        if m:  # pausa no começo deste trecho = depois da frase anterior
            if out:
                out[-1] = (out[-1][0], c["pausa_" + m.group(1).lower()])
            f = f[m.end():]
        if re.search(r"\w", f):
            out.append((falavel(f), c["entre_frases"]))
    return out


# ---------------- áudio ----------------
def apara(w: np.ndarray, sr: int, lim_db=-42.0, margem=0.03) -> np.ndarray:
    """Tira silêncio do começo e do fim de cada frase (o ritmo fica nas pausas do roteiro)."""
    hop = max(1, int(sr * .01))
    env = np.array([np.abs(w[i:i + hop]).max(initial=0) for i in range(0, len(w), hop)])
    lim = np.max(env) * 10 ** (lim_db / 20)
    on = np.where(env > lim)[0]
    if not len(on):
        return w
    a = max(0, on[0] * hop - int(sr * margem))
    b = min(len(w), (on[-1] + 1) * hop + int(sr * margem * 2))
    return w[a:b]


# ---------------- modelos ----------------
def carregar(tipo: str, tamanho: str):
    import torch
    from qwen_tts import Qwen3TTSModel

    cuda = torch.cuda.is_available()
    rid = f"Qwen/Qwen3-TTS-12Hz-{tamanho}-{tipo}"
    kw = {"device_map": "cuda:0" if cuda else "cpu", "dtype": torch.bfloat16 if cuda else torch.float32,
          "attn_implementation": os.environ.get("QWEN_ATTN", "sdpa")}
    print(f"carregando {rid} em {'GPU ' + torch.cuda.get_device_name(0) if cuda else 'CPU (lento)'}")
    return Qwen3TTSModel.from_pretrained(rid, **kw)


def liberar(model) -> None:
    import torch
    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def semear(s: int) -> None:
    import torch
    torch.manual_seed(s)
    np.random.seed(s)


def criar_referencia(c: dict, forcar=False) -> Path:
    ref = ROOT / c["referencia"]
    if ref.exists() and not forcar:
        return ref
    if c["modo"] == "clone":
        sys.exit(f"modo 'clone': grave {ref} (10-20 s, sua voz, sem ruído) e escreva em voz.json o "
                 "'referencia_texto' exatamente como falado")
    semear(c["semente"])
    m = carregar("VoiceDesign", "1.7B")  # VoiceDesign só existe em 1.7B
    wavs, sr = m.generate_voice_design(text=c["referencia_texto"], language="Portuguese",
                                       instruct=c["design_instrucao"])
    liberar(m)
    ref.parent.mkdir(parents=True, exist_ok=True)
    sf.write(ref, apara(wavs[0], sr), sr)
    salvar_cfg(c)
    print(f"voz de referência criada: {ref}\n  ouça antes de seguir. Para outra voz: mude 'design_instrucao' "
          f"ou 'semente' em {CFG_FILE.relative_to(ROOT)} e rode --referencia de novo.")
    return ref


def sintetizar(frases: list[str], c: dict) -> tuple[list[np.ndarray], int]:
    ref = criar_referencia(c)
    semear(c["semente"])
    m = carregar("Base", c["tamanho"])
    prompt = m.create_voice_clone_prompt(ref_audio=str(ref), ref_text=c["referencia_texto"])
    out, sr = [], 24000
    for i in range(0, len(frases), c["lote"]):
        lote = frases[i:i + c["lote"]]
        wavs, sr = m.generate_voice_clone(text=lote, language=["Portuguese"] * len(lote),
                                          voice_clone_prompt=prompt, non_streaming_mode=True)
        out += [np.asarray(w, dtype=np.float32) for w in wavs]
        print(f"  {min(i + c['lote'], len(frases))}/{len(frases)} frases")
    liberar(m)
    return out, sr


def montar(wavs, pausas, sr) -> np.ndarray:
    partes = []
    for w, p in zip(wavs, pausas):
        partes += [apara(w, sr), np.zeros(int(sr * p), dtype=np.float32)]
    voz = np.concatenate(partes)
    return voz / (np.max(np.abs(voz)) + 1e-9) * .89


def ajustar_ritmo(f: Path, ritmo: float) -> None:
    if abs(ritmo - 1.0) < 1e-3:
        return
    tmp = f.with_suffix(".tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", f"atempo={ritmo}", str(tmp)], check=True)
    tmp.replace(f)


def gerar(proj: Path, saida: Path | None = None) -> Path:
    c = cfg()
    body = texto_limpo(proj / "roteiro.md")
    itens = pedacos(body, c)
    n = len(re.sub(r"\[[^\]]*\]", " ", body).split())
    print(f"{len(itens)} frases, {n} palavras no roteiro")
    wavs, sr = sintetizar([t for t, _ in itens], c)
    saida = saida or ROOT / "assets" / "audio" / f"{proj.name}.wav"
    saida.parent.mkdir(parents=True, exist_ok=True)
    sf.write(saida, montar(wavs, [p for _, p in itens], sr), sr)
    ajustar_ritmo(saida, c["ritmo"])
    dur = sf.info(str(saida)).duration
    print(f"voz: {saida.relative_to(ROOT)}  {dur:.1f}s  {n / dur:.2f} palavras/s")
    if not 61 <= dur <= 80:
        print("  ATENÇÃO: fora de 61-80 s. Ajuste 'ritmo' (ex.: 1.05 acelera 5%) ou as pausas em voz.json.")
    return saida


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto", nargs="?")
    ap.add_argument("--referencia", action="store_true", help="(re)cria a voz de referência")
    ap.add_argument("--frase", help="gera só esta frase em assets/voz/teste.wav")
    ap.add_argument("--saida", help="arquivo de saída (padrão: assets/audio/<projeto>.wav)")
    a = ap.parse_args()
    c = cfg()
    if a.referencia:
        criar_referencia(c, forcar=True)
    elif a.frase:
        wavs, sr = sintetizar([falavel(a.frase)], c)
        f = VOZ_DIR / "teste.wav"
        sf.write(f, apara(wavs[0], sr), sr)
        print("teste:", f)
    elif a.projeto:
        p = Path(a.projeto)
        gerar(p if p.is_absolute() else (ROOT / p).resolve(), Path(a.saida).resolve() if a.saida else None)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
