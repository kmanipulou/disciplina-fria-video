"""Gera o SVG de uma pose a partir de um desenho.json, com o traço de pincel do guia de estilo.

Uso:  python src/personagem/tracos.py assets/stick/svg/<nome>.json   ->  assets/stick/svg/<nome>.svg

desenho.json (coordenadas no canvas 1254x1254; camadas desenhadas nesta ordem):
{
  "base":   [{"arquivo": "assets/stick/neutral.png", "pos": [0, 0], "escala": 1.0, "espelhar": false,
              "recorte": [x, y, w, h]}],                 # reaproveita uma pose existente (opcional)
  "pretos": [{"pts": [[x,y], ...], "curva": false}],     # apaga regiões (polígono preto)
  "formas": [{"pts": [[x,y], ...], "curva": false}],     # massas brancas sólidas (colarinho, punho, fumaça larga)
  "tracos": [{"pts": [[x,y], ...], "largura": 16, "curva": false, "pontas": "ambas"}]
}
- "tracos": linha central; vira um polígono que engrossa no meio e afina em ponta (pincel).
  largura padrão 16 (guia: 14-17 px). "pontas": "ambas" | "inicio" | "fim" | "nenhuma".
  "curva": true suaviza a linha (Catmull-Rom); use só na aba do chapéu e na fumaça.
- Fundo preto e branco puro: nenhuma cor, degradê ou texto.
"""
import base64
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SIDE = 1254


def catmull(pts, n=10):
    if len(pts) < 3:
        return pts
    p = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append([.5 * ((2 * p[i][j]) + (-p[i - 1][j] + p[i + 1][j]) * t
                              + (2 * p[i - 1][j] - 5 * p[i][j] + 4 * p[i + 1][j] - p[i + 2][j]) * t2
                              + (-p[i - 1][j] + 3 * p[i][j] - 3 * p[i + 1][j] + p[i + 2][j]) * t3) for j in (0, 1)])
    out.append(pts[-1])
    return out


def resample(pts, step=6):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b); n = max(1, int(d / step))
        out += [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n] for k in range(1, n + 1)]
    return out


def stroke_poly(pts, width=16, curva=False, pontas="ambas"):
    pts = resample(catmull(pts) if curva else pts)
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    tot = L[-1] or 1
    left, right = [], []
    for i, p in enumerate(pts):
        s = L[i] / tot
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        ta = min(1, s / .22) if pontas in ("ambas", "inicio") else 1
        tb = min(1, (1 - s) / .22) if pontas in ("ambas", "fim") else 1
        w = width * (.12 + .88 * (min(ta, tb) ** .7)) / 2
        left.append((p[0] + nx * w, p[1] + ny * w)); right.append((p[0] - nx * w, p[1] - ny * w))
    poly = left + right[::-1]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + " Z"


def poly_path(pts, curva=False):
    pts = catmull(pts + [pts[0]]) if curva else pts
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def image_layer(b):
    src = ROOT / b["arquivo"]
    data = src.read_bytes()
    w, h = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
            "stream=width,height", "-of", "csv=p=0", str(src)], capture_output=True, text=True, check=True).stdout.strip().split(",")]
    s = b.get("escala", SIDE / max(w, h)); x, y = b.get("pos", [0, 0])
    href = "data:image/png;base64," + base64.b64encode(data).decode()
    tr = f"translate({x} {y}) scale({s})"
    if b.get("espelhar"):
        tr = f"translate({x + w * s} {y}) scale({-s} {s})"
    clip = ""
    if "recorte" in b:
        cx, cy, cw, ch = b["recorte"]
        cid = f"c{abs(hash(str(b))) % 10**8}"
        clip = f'<clipPath id="{cid}"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}"/></clipPath>'
        return clip + f'<g transform="{tr}" clip-path="url(#{cid})"><image href="{href}" width="{w}" height="{h}"/></g>'
    return f'<g transform="{tr}"><image href="{href}" width="{w}" height="{h}"/></g>'


def build(spec: dict) -> str:
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIDE} {SIDE}" width="{SIDE}" height="{SIDE}">',
           f'<rect width="{SIDE}" height="{SIDE}" fill="#000"/>']
    out += [image_layer(b) for b in spec.get("base", [])]
    out += [f'<path d="{poly_path(f["pts"], f.get("curva", False))}" fill="#000"/>' for f in spec.get("pretos", [])]
    out += [f'<path d="{poly_path(f["pts"], f.get("curva", False))}" fill="#fff"/>' for f in spec.get("formas", [])]
    out += [f'<path d="{stroke_poly(t["pts"], t.get("largura", 16), t.get("curva", False), t.get("pontas", "ambas"))}" fill="#fff"/>'
            for t in spec.get("tracos", [])]
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    src = Path(sys.argv[1]).resolve()
    dst = src.with_suffix(".svg")
    dst.write_text(build(json.loads(src.read_text(encoding="utf-8"))), encoding="utf-8")
    print("svg:", dst.relative_to(ROOT).as_posix())
