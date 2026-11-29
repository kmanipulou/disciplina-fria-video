"""Render Disciplina Fria a partir de output/<projeto>/cues.json.

Uso (na raiz do repositório):
    python src/render_cues.py output/<projeto> "assets/audio/<arquivo>"

Presets (skill stick-motion-presets):
    StickFoco      -> sticker em destaque (fade + zoom lento) e texto no topo
    ContrasteDuplo -> 1ª linha em cinza (#B3B3B3), 2ª em branco
    TransicaoCorte -> corte seco, sem fade
    PainelTexto    -> texto grande centralizado (sticker opcional)
Os comandos FFmpeg executados ficam em output/<projeto>/ffmpeg-comandos.txt.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE = json.loads((ROOT / "assets/brand/style.json").read_text(encoding="utf-8"))
W, H = STYLE["canvas"]["width"], STYLE["canvas"]["height"]
FPS = STYLE["canvas"]["fps"]
MARGIN = STYLE["canvas"]["safe_margin_px"]
BG = STYLE["palette"]["background"].replace("#", "0x")
WHITE = STYLE["palette"]["primary"].replace("#", "0x")
GRAY = STYLE["palette"]["secondary_text"].replace("#", "0x")
FONT = STYLE["typography"]["font_file"]  # relativo à raiz (evita escapar "C:")
TITLE = STYLE["typography"]["title_size_px"]
STICK_DIR = STYLE["stick"]["dir"]
LUFS = STYLE["audio"]["target_lufs"]

STICK_W = 960
STICK_BOTTOM = 200  # distância do pé do sticker até a borda inferior


def font_size(lines, base):
    longest = max(len(l) for l in lines)
    # Montserrat Bold ~0.68em por caractere em caixa alta
    fit = int((W - 2 * MARGIN) / (0.68 * longest))
    return min(base, fit)


def build_filter(cue, dur, tmp, idx):
    preset = cue["preset"]
    pose = cue.get("pose")
    lines = cue["texto_tela"].split("\n")
    hard = preset == "TransicaoCorte"
    painel = preset == "PainelTexto"
    last = cue.get("_last", False)

    parts = []
    chain_in = "[0:v]"
    if pose:
        zoom = f"{STICK_W}*(1+0.04*t/{dur:.3f})"
        fade = "" if hard else ",fade=in:st=0:d=0.25:alpha=1"
        parts.append(
            f"[1:v]format=rgba,scale=w='{zoom}':h=-1:eval=frame{fade}[st]"
        )
        parts.append(
            f"[0:v][st]overlay=x=(W-w)/2:y=H-h-{STICK_BOTTOM}:shortest=1[bg]"
        )
        chain_in = "[bg]"

    base = int(TITLE * 1.5) if painel else TITLE
    if len(lines) == 1 and not painel:
        base = int(TITLE * 1.4)
    fs = font_size(lines, base)
    lh = int(fs * 1.25)
    block_h = lh * len(lines)
    if painel and not pose:
        top = (H - block_h) // 2
    else:
        top = 280 + (360 - block_h) // 2

    alpha = "1" if hard else "min(1\\,t/0.18)"
    draws = []
    for i, line in enumerate(lines):
        tf = tmp / f"t{idx:02d}_{i}.txt"
        tf.write_text(line, encoding="utf-8")
        color = WHITE
        if preset == "ContrasteDuplo" and (i == 0):
            color = GRAY
        draws.append(
            f"drawtext=fontfile={FONT}:textfile={tf.relative_to(ROOT).as_posix()}:"
            f"fontsize={fs}:fontcolor={color}:x=(w-text_w)/2:y={top + i * lh}:"
            f"alpha='{alpha}'"
        )
    tail = ",".join(draws)
    if last:
        tail += f",fade=out:st={max(0, dur - 0.6):.3f}:d=0.6"
    parts.append(f"{chain_in}{tail},format=yuv420p[v]")
    return ";".join(parts)


def main(proj, audio):
    proj = (ROOT / proj).resolve()
    cues = json.loads((proj / "cues.json").read_text(encoding="utf-8"))
    cues[-1]["_last"] = True
    tmp = proj / "_tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    log = []

    def run(cmd):
        log.append(subprocess.list2cmdline(cmd))
        subprocess.run(cmd, cwd=ROOT, check=True)

    concat = []
    for i, cue in enumerate(cues):
        f0, f1 = round(cue["start"] * FPS), round(cue["end"] * FPS)
        frames = f1 - f0
        dur = frames / FPS
        fscript = tmp / f"f{i:02d}.txt"
        fscript.write_text(build_filter(cue, dur, tmp, i), encoding="utf-8")
        out = tmp / f"c{i:02d}.mp4"
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-f", "lavfi", "-i", f"color=c={BG}:s={W}x{H}:r={FPS}:d={dur + 1:.3f}"]
        if cue.get("pose"):
            cmd += ["-loop", "1", "-framerate", str(FPS), "-i",
                    f"{STICK_DIR}/{cue['pose']}.png"]
        cmd += ["-/filter_complex", fscript.relative_to(ROOT).as_posix(),
                "-map", "[v]", "-frames:v", str(frames), "-r", str(FPS),
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p", out.relative_to(ROOT).as_posix()]
        run(cmd)
        concat.append(f"file '{out.name}'")
        print(f"cena {i + 1}/{len(cues)} ok")

    (tmp / "list.txt").write_text("\n".join(concat), encoding="utf-8")
    video = tmp / "video.mp4"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
         "-safe", "0", "-i", (tmp / "list.txt").relative_to(ROOT).as_posix(),
         "-c", "copy", video.relative_to(ROOT).as_posix()])
    final = proj / "render.mp4"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-i", video.relative_to(ROOT).as_posix(), "-i", audio,
         "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", f"loudnorm=I={LUFS}:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
         final.relative_to(ROOT).as_posix()])
    (proj / "ffmpeg-comandos.txt").write_text("\n\n".join(log), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print("render:", final)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
