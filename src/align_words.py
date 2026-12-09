"""Tempos palavra por palavra da voz, em português (stable-ts + faster-whisper, roda local).

Uso (na raiz do repositório):
    python src/align_words.py output/<projeto> "assets/audio/<arquivo>"

Lê o "Texto limpo para voz IA" de output/<projeto>/roteiro.md, ouve o áudio e grava
output/<projeto>/words.json: [{"w", "s", "e", "enf", "frase"}, ...].
As palavras saem com a grafia do roteiro; os tempos vêm do alinhamento forçado do texto do
roteiro com o áudio (stable-ts, MIT), com Whisper large-v3-turbo na GPU NVIDIA quando houver.
Palavras em CAIXA ALTA no roteiro ganham "enf": true (ênfase visual + câmera + SFX).
Lógica de casamento roteiro x áudio adaptada de claude-animation-skills (MIT, Artem Novitckii).
"""
import difflib
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL_GPU = "large-v3-turbo"  # ~1,6 GB, baixado uma vez para ~/.cache/huggingface (RTX: ~3 s por vídeo)
MODEL_CPU = "small"  # sem placa NVIDIA
# troque com as variáveis WHISPER_MODEL e WHISPER_DEVICE (cuda/cpu)


def norm(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def script_words(roteiro: Path) -> list[dict]:
    txt = roteiro.read_text(encoding="utf-8")
    m = re.search(r"Texto limpo para voz IA\s*\n(.*)", txt, re.S | re.I)
    body = m.group(1) if m else txt
    body = re.sub(r"\[[^\]]*\]", " ", body)  # [pausa curta] etc.
    body = body.replace("**", "").strip()
    words, frase = [], 0
    for tok in body.split():
        if not norm(tok):
            continue
        letters = re.sub(r"[^A-Za-zÀ-ÿ]", "", tok)
        enf = len(letters) > 2 and letters.isupper()
        words.append({"w": tok, "enf": enf, "frase": frase})
        if re.search(r"[.!?]['\"”]?$", tok):
            frase += 1
    return words


def _model():
    """faster-whisper via stable-ts: GPU (CUDA) se houver, senão CPU com modelo menor."""
    import stable_whisper

    dev = os.environ.get("WHISPER_DEVICE")
    if not dev:
        try:
            import ctranslate2
            dev = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:  # noqa: BLE001
            dev = "cpu"
    name = os.environ.get("WHISPER_MODEL") or (MODEL_GPU if dev == "cuda" else MODEL_CPU)
    ctype = "float16" if dev == "cuda" else "int8"
    print(f"whisper: {name} em {dev} ({ctype})")
    return stable_whisper.load_faster_whisper(name, device=dev, compute_type=ctype)


def heard_words(audio: str, text: str | None = None) -> tuple[list[tuple[str, float, float]], float]:
    """Com `text`: alinhamento forçado (stable-ts) do texto exato do roteiro com o áudio.
    Sem `text`, ou se o alinhamento falhar: transcrição com tempos por palavra."""
    import subprocess

    import numpy as np

    # decodifica com o ffmpeg do sistema (evita depender do PyAV)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "f32le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, dtype=np.float32).copy()
    dur = len(pcm) / 16000
    model = _model()
    res = None
    if text:
        res = model.align(pcm, text, language="pt", failure_threshold=0.35)
        if res is None:
            print("alinhamento forçado falhou; caindo para transcrição")
    if res is None:
        res = model.transcribe(pcm, language="pt", word_timestamps=True, vad=True, beam_size=5)
    out = [(w.word.strip(), float(w.start), float(w.end)) for w in res.all_words() if w.word.strip()]
    return out, dur


def align(script: list[dict], heard, dur: float) -> list[dict]:
    S = [norm(w["w"]) for w in script]
    A = [norm(h[0]) for h in heard]
    start = [None] * len(S)
    end = [None] * len(S)
    sm = difflib.SequenceMatcher(a=S, b=A, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            start[blk.a + k] = heard[blk.b + k][1]
            end[blk.a + k] = heard[blk.b + k][2]
    matched = sum(s is not None for s in start)
    # palavras não casadas: interpola entre vizinhas
    for i in range(len(S)):
        if start[i] is None:
            lo = next((j for j in range(i - 1, -1, -1) if start[j] is not None), None)
            hi = next((j for j in range(i + 1, len(S)) if start[j] is not None), None)
            if lo is not None and hi is not None:
                start[i] = start[lo] + (start[hi] - start[lo]) * (i - lo) / (hi - lo)
            elif lo is not None:
                start[i] = start[lo] + 0.3
            else:
                start[i] = 0.0
    out = []
    for i, w in enumerate(script):
        nxt = start[i + 1] if i + 1 < len(S) else dur
        e = end[i] if end[i] is not None else nxt
        e = min(max(e, start[i] + 0.08), nxt if nxt > start[i] else e)
        out.append({**w, "s": round(start[i], 3), "e": round(e, 3)})
    print(f"casadas {matched}/{len(S)} palavras, duração {dur:.2f}s")
    return out


def main(proj: str, audio: str) -> None:
    p = (ROOT / proj).resolve()
    script = script_words(p / "roteiro.md")
    text = " ".join(w["w"] for w in script)
    heard, dur = heard_words(str((ROOT / audio).resolve()), text)
    words = align(script, heard, dur)
    (p / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
    print(" ".join(f"{w['w']}@{w['s']:.2f}" for w in words[:16]), "...")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
