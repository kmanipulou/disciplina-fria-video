import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import cairosvg


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def hex_to_rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (r, g, b, clamp(alpha, 0, 255))


def load_font(font_path: Path, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size=int(size))
    except OSError:
        pass
    return ImageFont.load_default()


def get_audio_duration(audio_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())


def rasterize_pose_svg(svg_path: Path, target_height: int, stick_hex: str) -> Image.Image:
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_png = Path(tmp.name)
    try:
        cairosvg.svg2png(url=str(svg_path), write_to=str(tmp_png), scale=3.0)
        img = Image.open(tmp_png).convert("RGBA")
        # Forca preenchimento solido da silhueta em branco puro (#FFFFFF) mantendo alfa
        r, g, b, a = img.split()
        sr, sg, sb, _ = hex_to_rgba(stick_hex, 255)
        solid = Image.merge(
            "RGBA",
            (
                Image.new("L", img.size, sr),
                Image.new("L", img.size, sg),
                Image.new("L", img.size, sb),
                a,
            ),
        )
        aspect = solid.width / max(1, solid.height)
        new_h = max(1, int(target_height))
        new_w = max(1, int(new_h * aspect))
        return solid.resize((new_w, new_h), Image.Resampling.LANCZOS)
    finally:
        if tmp_png.exists():
            tmp_png.unlink()


def apply_stick_animation(
    base_pose: Image.Image,
    anim_name: str,
    local_t: float,
    duration: float,
    canvas_w: int,
    canvas_h: int,
    safe_margin: int,
) -> Image.Image:
    prog = clamp(local_t / max(0.01, duration), 0.0, 1.0)
    entry = ease_out_cubic(clamp(local_t / 0.35, 0.0, 1.0))

    scale_mult = 1.0
    offset_x = 0.0
    offset_y = 0.0
    angle_deg = 0.0

    if anim_name == "slide_in_breathe":
        offset_x = (1.0 - entry) * (-180.0)
        offset_y = math.sin(local_t * 3.2) * 10.0 * entry
        angle_deg = math.sin(local_t * 2.1) * 1.5 * entry
    elif anim_name == "pulse_impact":
        decay = math.exp(-local_t * 6.0)
        scale_mult = 1.0 + 0.14 * decay * math.cos(local_t * 28.0)
        offset_x = math.sin(local_t * 42.0) * 14.0 * decay
        angle_deg = math.sin(local_t * 35.0) * 3.0 * decay
    elif anim_name == "glide_turn":
        offset_x = (1.0 - entry) * 220.0 + math.sin(prog * math.pi) * 24.0
        angle_deg = (1.0 - entry) * (-5.0) + math.sin(local_t * 2.5) * 1.2
    elif anim_name == "anchor_hold":
        offset_y = math.sin(local_t * 1.8) * 4.0
    else:
        offset_y = (1.0 - entry) * 40.0 + math.sin(local_t * 2.5) * 6.0

    w = max(1, int(base_pose.width * scale_mult))
    h = max(1, int(base_pose.height * scale_mult))
    transformed = base_pose.resize((w, h), Image.Resampling.LANCZOS)
    if abs(angle_deg) > 0.05:
        transformed = transformed.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

    layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    cx = canvas_w // 2 + int(offset_x)
    cy = canvas_h - safe_margin - (transformed.height // 2) + int(offset_y)
    layer.paste(transformed, (cx - transformed.width // 2, cy - transformed.height // 2), transformed)
    return layer


def draw_extra_elements(
    draw: ImageDraw.ImageDraw,
    elements: list[str],
    local_t: float,
    duration: float,
    canvas_w: int,
    canvas_h: int,
    safe_margin: int,
    palette: dict,
) -> None:
    prog = clamp(local_t / max(0.01, duration), 0.0, 1.0)
    entry = ease_out_cubic(clamp(local_t / 0.3, 0.0, 1.0))

    primary = hex_to_rgba(palette.get("primary", "#FFFFFF"), 255)
    secondary = hex_to_rgba(palette.get("secondary_text", "#B3B3B3"), 220)
    accent = hex_to_rgba(palette.get("accent", "#FFFFFF"), 255)

    for el in elements:
        if el == "linha_divisoria":
            y = int(canvas_h * 0.24)
            half_span = int(((canvas_w - 2 * safe_margin) * 0.5) * entry)
            mid_x = canvas_w // 2
            draw.line([(mid_x - half_span, y), (mid_x + half_span, y)], fill=secondary, width=3)

        elif el == "quadro_destaque":
            box_w = int((canvas_w - 2 * safe_margin) * entry)
            box_h = 220
            x0 = (canvas_w - box_w) // 2
            y0 = int(canvas_h * 0.28)
            if box_w > 10:
                draw.rectangle([x0, y0, x0 + box_w, y0 + box_h], outline=primary, width=4)

        elif el == "barra_progresso":
            bar_w = canvas_w - 2 * safe_margin
            y = canvas_h - safe_margin // 2
            draw.rectangle([safe_margin, y - 4, safe_margin + bar_w, y + 4], fill=secondary)
            fill_w = int(bar_w * prog)
            if fill_w > 0:
                draw.rectangle([safe_margin, y - 4, safe_margin + fill_w, y + 4], fill=accent)

        elif el == "seta_contraste":
            pulse = 1.0 + 0.08 * math.sin(local_t * 8.0)
            y = int(canvas_h * 0.52)
            x_start = safe_margin + int(20 * pulse)
            x_end = x_start + 90
            draw.line([(x_start, y), (x_end, y)], fill=accent, width=6)
            draw.polygon([(x_end, y - 16), (x_end + 28, y), (x_end, y + 16)], fill=accent)

        elif el == "contador_pulso":
            pulse_r = int(14 + 6 * math.sin(local_t * 6.0))
            cx = canvas_w - safe_margin - 20
            cy = safe_margin + 20
            draw.ellipse([cx - pulse_r, cy - pulse_r, cx + pulse_r, cy + pulse_r], outline=accent, width=3)
            draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=primary)


def draw_scene_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    local_t: float,
    canvas_w: int,
    canvas_h: int,
    safe_margin: int,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    primary_rgba: tuple[int, int, int, int],
) -> None:
    if not text.strip():
        return
    entry = ease_out_cubic(clamp(local_t / 0.25, 0.0, 1.0))
    alpha = int(255 * entry)
    color = (primary_rgba[0], primary_rgba[1], primary_rgba[2], alpha)

    max_w = canvas_w - 2 * safe_margin
    words = text.split()
    lines: list[str] = []
    current = ""
    for w in words:
        trial = f"{current} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = w
    if current:
        lines.append(current)

    line_h = int((font.size if hasattr(font, "size") else 54) * 1.25)
    total_h = line_h * len(lines)
    y_start = int(canvas_h * 0.31) + int((1.0 - entry) * 24)

    for idx, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        line_w = bbox[2] - bbox[0]
        x = (canvas_w - line_w) // 2
        y = y_start + idx * line_h
        if y + line_h <= canvas_h - safe_margin:
            draw.text((x, y), line, font=font, fill=color)


def apply_camera(frame: Image.Image, camera_mode: str, local_t: float, duration: float) -> Image.Image:
    w, h = frame.size
    prog = clamp(local_t / max(0.01, duration), 0.0, 1.0)
    zoom = 1.0
    pan_x = 0.0
    pan_y = 0.0

    if camera_mode == "zoom_lento_in":
        zoom = 1.0 + 0.08 * prog
    elif camera_mode == "zoom_lento_out":
        zoom = 1.08 - 0.08 * prog
    elif camera_mode == "pan_leve":
        zoom = 1.05
        pan_x = math.sin(prog * math.pi) * 28.0
        pan_y = -12.0 * prog
    elif camera_mode == "corte_seco":
        zoom = 1.04 if local_t < 0.15 else 1.0

    if abs(zoom - 1.0) < 1e-4 and abs(pan_x) < 0.1 and abs(pan_y) < 0.1:
        return frame.convert("RGB")

    zw = max(1, int(w / zoom))
    zh = max(1, int(h / zoom))
    cx = clamp((w // 2) + int(pan_x), zw // 2, w - zw // 2)
    cy = clamp((h // 2) + int(pan_y), zh // 2, h - zh // 2)
    cropped = frame.crop((cx - zw // 2, cy - zh // 2, cx + zw // 2, cy + zh // 2))
    return cropped.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")


def find_cue(cues: list[dict], t: float, default_pose: str) -> dict:
    for cue in cues:
        if float(cue.get("start", 0.0)) <= t < float(cue.get("end", 0.0)):
            return cue
    if cues and t >= float(cues[-1].get("end", 0.0)):
        return cues[-1]
    return {
        "start": 0.0,
        "end": t + 1.0,
        "pose": default_pose,
        "texto_tela": "",
        "anim_boneco": "slide_in_breathe",
        "elementos_extra": [],
        "camera": "estavel",
    }


def render_video(project_dir: Path, audio_path: Path, style_path: Path) -> Path:
    style = json.loads(style_path.read_text(encoding="utf-8"))
    cues_path = project_dir / "cues.json"
    cues = json.loads(cues_path.read_text(encoding="utf-8"))

    canvas = style["canvas"]
    width = int(canvas["width"])
    height = int(canvas["height"])
    fps = int(canvas["fps"])
    safe_margin = int(canvas.get("safe_margin_px", 96))

    palette = style["palette"]
    bg_hex = palette.get("background", "#000000")
    stick_cfg = style.get("stick", {})
    stick_dir = Path(stick_cfg.get("dir", "assets/stick"))
    stick_hex = stick_cfg.get("color", palette.get("primary", "#FFFFFF"))
    default_pose = stick_cfg.get("default_pose", "neutral")

    typo = style.get("typography", {})
    font_file = Path(typo.get("font_file", "assets/brand/fonts/Montserrat-Bold.ttf"))
    panel_size = int(typo.get("panel_text_size_px", 54))
    font = load_font(font_file, panel_size)
    primary_rgba = hex_to_rgba(palette.get("primary", "#FFFFFF"), 255)

    pose_cache: dict[str, Image.Image] = {}
    pose_target_h = int(height * 0.42)
    for pose_name in stick_cfg.get("poses", ["neutral"]):
        svg_file = stick_dir / f"{pose_name}.svg"
        if svg_file.exists():
            pose_cache[pose_name] = rasterize_pose_svg(svg_file, pose_target_h, stick_hex)

    duration = get_audio_duration(audio_path)
    total_frames = max(1, int(math.ceil(duration * fps)))

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        silent_mp4 = tmp_path / "silent.mp4"
        final_mp4 = project_dir / "render.mp4"

        ffmpeg_video_cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-s",
            f"{width}x{height}",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(fps),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "medium",
            "-crf",
            "18",
            str(silent_mp4),
        ]

        proc = subprocess.Popen(ffmpeg_video_cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None

        try:
            for frame_idx in range(total_frames):
                t = frame_idx / fps
                cue = find_cue(cues, t, default_pose)
                start_t = float(cue.get("start", 0.0))
                end_t = max(start_t + 0.1, float(cue.get("end", start_t + 1.0)))
                local_t = max(0.0, t - start_t)
                seg_dur = end_t - start_t

                canvas_rgba = Image.new("RGBA", (width, height), hex_to_rgba(bg_hex, 255))
                draw = ImageDraw.Draw(canvas_rgba)

                elementos = cue.get("elementos_extra", [])
                draw_extra_elements(draw, elementos, local_t, seg_dur, width, height, safe_margin, palette)

                pose_name = cue.get("pose", default_pose)
                pose_img = pose_cache.get(pose_name) or pose_cache.get(default_pose)
                if pose_img is not None:
                    stick_layer = apply_stick_animation(
                        pose_img,
                        cue.get("anim_boneco", "slide_in_breathe"),
                        local_t,
                        seg_dur,
                        width,
                        height,
                        safe_margin,
                    )
                    canvas_rgba = Image.alpha_composite(canvas_rgba, stick_layer)
                    draw = ImageDraw.Draw(canvas_rgba)

                draw_scene_text(
                    draw,
                    cue.get("texto_tela", ""),
                    local_t,
                    width,
                    height,
                    safe_margin,
                    font,
                    primary_rgba,
                )

                final_rgb = apply_camera(canvas_rgba, cue.get("camera", "estavel"), local_t, seg_dur)
                proc.stdin.write(final_rgb.tobytes())
        finally:
            proc.stdin.close()
            proc.wait()

        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg falhou na geracao de video com codigo {proc.returncode}")

        target_lufs = style.get("audio", {}).get("target_lufs", -14)
        mux_cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(silent_mp4),
            "-i",
            str(audio_path),
            "-af",
            f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(final_mp4),
        ]
        subprocess.run(mux_cmd, check=True)
        return final_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Renderizador de video Disciplina Fria")
    parser.add_argument("--project", required=True, help="Caminho para output/YYYY-MM-DD-slug-tema")
    parser.add_argument("--audio", required=True, help="Caminho para o arquivo de voz em assets/audio/")
    parser.add_argument("--style", default="assets/brand/style.json", help="Caminho para style.json")
    args = parser.parse_args()

    out_file = render_video(Path(args.project), Path(args.audio), Path(args.style))
    print(f"Render concluido: {out_file}")


if __name__ == "__main__":
    main()