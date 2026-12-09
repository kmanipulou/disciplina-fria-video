"""Checagem automática do vídeo pronto (roda no fim do make_video.py ou sozinha).

Uso (na raiz do repositório):
    python src/qa.py output/<projeto>

Lê render.mp4, words.json, cues.json, roteiro.md e _build/timeline.json e grava output/<projeto>/qa.md
com uma linha OK / REVISAR / FALHA por regra. Sai com código 1 se houver FALHA.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STYLE = json.loads((ROOT / "assets/brand/style.json").read_text(encoding="utf-8"))
MARCA_TIPO = {"comentario": "cta_comentario", "compartilhar": "cta_compartilhar",
              "salvar": "cta_salvar", "parte2": "cta_parte2"}


def probe_dur(f: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def audio_levels(f: Path):
    """(LUFS integrado, pico em dBFS) do áudio do vídeo; LUFS None sem pyloudnorm."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-f", "f32le", "-ac", "2", "-ar", "48000", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    peak = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
    try:
        import pyloudnorm as pyln
        lu = float(pyln.Meter(48000).integrated_loudness(x))
    except ImportError:
        lu = None
    return lu, peak


def check(proj: Path) -> list[tuple[str, str, str]]:
    res = []
    add = lambda nivel, regra, det: res.append((nivel, regra, det))  # noqa: E731

    # 1. duração (monetização exige > 60 s; alvo do perfil 65-78 s)
    video = proj / "render.mp4"
    if video.exists():
        d = probe_dur(video)
        if d < 61:
            add("FALHA", "duração", f"{d:.1f}s: abaixo de 61s, não entra na monetização")
        elif not 65 <= d <= 78.5:
            add("REVISAR", "duração", f"{d:.1f}s: fora do alvo 65-78s")
        else:
            add("OK", "duração", f"{d:.1f}s")
        # 2. volume
        lu, peak = audio_levels(video)
        alvo = STYLE["audio"]["target_lufs"]
        if lu is None:
            add("REVISAR", "volume", "pyloudnorm não instalado; volume não medido")
        elif abs(lu - alvo) > 1.0:
            add("REVISAR", "volume", f"{lu:.1f} LUFS (alvo {alvo})")
        else:
            add("OK", "volume", f"{lu:.1f} LUFS")
        add("OK" if peak <= -0.9 else "REVISAR", "pico", f"{peak:.1f} dBFS (teto -1)")
    else:
        add("FALHA", "render", "render.mp4 não encontrado")

    # 3. alinhamento: palavras fora de ordem ou instantâneas indicam voz diferente do roteiro
    wf = proj / "words.json"
    if wf.exists():
        words = json.loads(wf.read_text(encoding="utf-8"))
        # palavra curta com duração ~0 é normal no alinhamento; suspeita = fora de ordem ou palavra longa "sumida"
        def ruim(i, w):
            letras = sum(c.isalpha() for c in w["w"])
            return (i and w["s"] < words[i - 1]["s"]) or (letras > 3 and w["e"] - w["s"] < .05)
        ruins = [i for i, w in enumerate(words) if ruim(i, w)]
        frac = len(ruins) / max(1, len(words))
        nivel = "OK" if frac < .03 else "REVISAR"
        add(nivel, "sincronia", f"{len(words)} palavras, {len(ruins)} suspeitas"
            + (f" (índices {ruins})" if ruins else ""))

    # 4. ritmo: nenhuma cena com mais de 4 s
    tlf = proj / "_build" / "timeline.json"
    if tlf.exists():
        tl = json.loads(tlf.read_text(encoding="utf-8"))
        longas = [(k, c["end"] - c["start"]) for k, c in enumerate(tl["cenas"]) if c["end"] - c["start"] > 4.0]
        add("OK" if not longas else "REVISAR", "ritmo",
            f"{len(tl['cenas'])} cenas" + ("" if not longas else
                                           ", longas: " + ", ".join(f"cena {k} ({d:.1f}s)" for k, d in longas)))

    # 5. cues: poses existem, CTAs e lista do roteiro viraram elementos, elementos na área segura
    cf = proj / "cues.json"
    if cf.exists():
        cues = json.loads(cf.read_text(encoding="utf-8"))
        validas = set(STYLE["stick"]["poses"])
        rep = ROOT / STYLE["stick"]["dir"] / "repertorio.json"
        if rep.exists():
            validas |= {p["id"] for p in json.loads(rep.read_text(encoding="utf-8"))["poses"]}
        faltam = sorted({c["pose"] for c in cues["cenas"] if c.get("pose") and c["pose"] not in validas})
        add("OK" if not faltam else "FALHA", "poses", "todas no repertório" if not faltam else f"inexistentes: {faltam}")

        els = [e for c in cues["cenas"] for e in c.get("elementos", [])]
        tipos = {e["tipo"] for e in els}
        listas = {e.get("n") for e in els if e["tipo"] == "lista"}
        rf = proj / "roteiro.md"
        if rf.exists():
            txt = rf.read_text(encoding="utf-8")
            sem = [m for m in re.findall(r"\{CTA:(\w+)", txt) if MARCA_TIPO.get(m) not in tipos]
            sem += [f"LISTA:{n}" for n in re.findall(r"\{LISTA:(\d)\}", txt) if int(n) not in listas]
            add("OK" if not sem else "FALHA", "CTAs e lista", "todos no vídeo" if not sem else f"só na voz: {sorted(set(sem))}")

        sa = STYLE["canvas"]["safe_area_tiktok"]
        fora = [f"{e['tipo']}@y{e['y']}" for e in els if isinstance(e.get("y"), (int, float))
                and not sa["top"] <= e["y"] <= sa["bottom"]]
        fora += [f"{e['tipo']}@x{e['x']}" for e in els if isinstance(e.get("x"), (int, float))
                 and not sa["left"] <= e["x"] <= sa["right"]]
        add("OK" if not fora else "REVISAR", "área segura", "elementos dentro" if not fora else ", ".join(fora))
    return res


def main(proj) -> bool:
    proj = Path(proj)
    proj = proj if proj.is_absolute() else (ROOT / proj).resolve()
    res = check(proj)
    linhas = [f"# QA — {proj.name}", "", "| | regra | detalhe |", "|---|---|---|"]
    linhas += [f"| {n} | {r} | {d} |" for n, r, d in res]
    linhas += ["", "Olhe também o `preview.jpg` (nada importante fora do retângulo vermelho)."]
    (proj / "qa.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    for n, r, d in res:
        print(f"[{n:7}] {r}: {d}")
    ok = not any(r[0] == "FALHA" for r in res)
    print("QA:", "aprovado" if ok else "REPROVADO", "->", proj / "qa.md")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
