"""Fase 2 completa: palavras -> timeline -> trilha/SFX -> render (canvas) -> render.mp4.

Uso (na raiz do repositório):
    python src/make_video.py output/<projeto> "assets/audio/<arquivo>"            # vídeo completo
    python src/make_video.py output/<projeto> "<audio>" --stills 0.5,16.3,38      # só quadros de checagem
    python src/make_video.py output/<projeto> "<audio>" --realinhar               # refaz words.json
    python src/make_video.py output/<projeto> "<audio>" --gpu                     # codifica na placa NVIDIA

Entradas: output/<projeto>/roteiro.md, cues.json (versão 2) e o áudio.
Saídas:   words.json, render.mp4, preview.jpg (folha de contato com a área segura do TikTok),
          qa.md (checagem automática), _build/ (timeline.json, mix.wav; pode apagar).
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import align_words  # noqa: E402
import qa  # noqa: E402
import sfx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STYLE = json.loads((ROOT / "assets/brand/style.json").read_text(encoding="utf-8"))


def rel(p: Path) -> str:
    return p.resolve().relative_to(ROOT).as_posix()


def load_voice(audio: str):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "f32le", "-ac", "1",
                          "-ar", str(sfx.SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def build_timeline(proj: Path, words: list, voice_dur: float) -> dict:
    cues = json.loads((proj / "cues.json").read_text(encoding="utf-8"))
    if isinstance(cues, list) or cues.get("versao") != 2:
        sys.exit("cues.json precisa estar na versão 2 (veja .claude/skills/sync-audio-cues)")
    for i in cues.get("enfase", []):
        words[i]["enf"] = True
    # corta o silêncio inicial: o gancho cai no frame 1
    lead = max(0.0, words[0]["s"] - .05)
    words = [{**w, "s": round(w["s"] - lead, 3), "e": round(w["e"] - lead, 3)} for w in words]
    dur = round(voice_dur - lead + .5, 3)
    wt = lambda i: words[i]["s"]  # noqa: E731

    cenas = cues["cenas"]
    for k, c in enumerate(cenas):
        if k == 0:
            c["start"] = 0.0
        elif "palavra" in c:
            c["start"] = round(max(0.0, wt(c["palavra"]) - .06), 3)
        else:
            c["start"] = round(c["start"] - lead, 3)
    for k, c in enumerate(cenas):
        c["end"] = cenas[k + 1]["start"] if k + 1 < len(cenas) else dur
        for e in c.get("elementos", []):
            e["t0"] = round(wt(e["palavra"]) - .04, 3) if "palavra" in e else c["start"] + e.get("em", 0)
            for key in [x for x in e if x.endswith("_palavra")]:
                base = key[: -len("_palavra")]
                if base == "ate":
                    e["ate_t"] = round(wt(e[key]), 3)
                else:
                    e[base + "_em"] = round(wt(e[key]) - e["t0"], 3)
    poses = STYLE["stick"]["poses"]
    rep = ROOT / STYLE["stick"]["dir"] / "repertorio.json"
    fumaca = {}
    if rep.exists():  # ponta do cigarro das poses que fumam (fumaça animada no motor)
        fumaca = {p["id"]: p["fumaca"] for p in json.loads(rep.read_text(encoding="utf-8"))["poses"] if p.get("fumaca")}
    return {"fps": STYLE["canvas"]["fps"], "dur": dur, "lead": lead, "pose_dir": STYLE["stick"]["dir"],
            "poses": poses, "fumaca": fumaca, "words": words, "cenas": cenas,
            "trilha_ganho": cues.get("trilha_ganho", .16), "trilha_duck": cues.get("trilha_duck", .6)}


def contact_sheet(video: Path, out: Path, dur: float):
    sa = STYLE["canvas"]["safe_area_tiktok"]
    n = 12
    fps = n / dur
    box = (f"drawbox=x={sa['left']}:y={sa['top']}:w={sa['right'] - sa['left']}:"
           f"h={sa['bottom'] - sa['top']}:color=red@0.8:t=6")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
                    f"fps={fps:.4f},{box},scale=270:480,tile=6x2", "-frames:v", "1", str(out)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto"); ap.add_argument("audio")
    ap.add_argument("--stills"); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--realinhar", action="store_true")
    ap.add_argument("--gpu", action="store_true", help="codifica o vídeo na placa NVIDIA (h264_nvenc)")
    a = ap.parse_args()
    proj = (ROOT / a.projeto).resolve(); audio = str((ROOT / a.audio).resolve())
    build = proj / "_build"; build.mkdir(exist_ok=True)

    wfile = proj / "words.json"
    if a.realinhar or not wfile.exists():
        align_words.main(rel(proj), a.audio)
    words = json.loads(wfile.read_text(encoding="utf-8"))
    voz = load_voice(audio)
    tl = build_timeline(proj, words, len(voz) / sfx.SR)
    tlf = build / "timeline.json"
    tlf.write_text(json.dumps(tl, ensure_ascii=False), encoding="utf-8")
    node = ["node", str(ROOT / "src/engine/render.js")]

    if a.stills:
        subprocess.run(node + ["stills", rel(tlf), rel(proj / "stills"), a.stills], check=True, cwd=ROOT)
        print("stills em", proj / "stills"); return

    i0 = int(tl["lead"] * sfx.SR)
    lufs = STYLE["audio"]["target_lufs"]
    mixed = sfx.mix(tl, voz[i0:], sfx.SR)
    mixed, lu = sfx.normalize(mixed, lufs, peak_db=-2.5)  # pyloudnorm: volume exato; folga para o pico que o AAC cria
    sf.write(build / "mix.wav", mixed, sfx.SR)
    silent = build / "silent.mp4"
    env = {**os.environ, **({"VIDEO_ENCODER": "h264_nvenc"} if a.gpu else {})}
    subprocess.run(node + ["video", rel(tlf), rel(silent), str(a.workers)], check=True, cwd=ROOT, env=env)
    final = proj / "render.mp4"
    af = ("anull" if lu is not None else
          f"alimiter=limit=0.8:attack=2:release=60,loudnorm=I={lufs}:TP=-1.5:LRA=9")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(build / "mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af,
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                    str(final)], check=True)
    contact_sheet(final, proj / "preview.jpg", tl["dur"])
    print(f"render: {final} ({tl['dur']:.1f}s)  |  checagem: {proj / 'preview.jpg'}")
    qa.main(proj)


if __name__ == "__main__":
    main()
