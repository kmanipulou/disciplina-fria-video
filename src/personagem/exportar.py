"""Exporta uma pose do personagem: PNG transparente (traço branco), versão sticker, checagem de
qualidade e, se pedido, animações GIF/WebM com transparência.

Uso (na raiz do repositório):
    python src/personagem/exportar.py <entrada.svg|png> --nome personagem_<pose>_<emocao>_vNN
        [--espelhar] [--recorte x,y,w,h] [--animar pop,glitch,tremor,fade] [--dur 1.0]
        [--registrar --descricao "..." --emocao "..." --aderecos "cigarro,fumaca" --fumaca 0.15,0.43]

Saídas em assets/stick/:
    <nome>.png            traço branco #FFFFFF sobre fundo transparente (1254x1254, figura encostada embaixo)
    sticker/<nome>_sticker.png   silhueta preta + traço branco + contorno branco de recorte
    qa/<nome>_qa.png      folha de checagem (preto, sticker, 200 px, simulação 1080x1920)
    animados/<nome>_<efeito>.webm|.gif   (com --animar)
--registrar adiciona a pose em assets/brand/style.json (motor de vídeo) e em assets/stick/repertorio.json.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent.parent
STICK = ROOT / "assets/stick"
SIDE = 1254
TOOL = ["node", str(ROOT / "src/personagem/ferramenta.js")]
NOME_RE = re.compile(r"^personagem_[a-z0-9-]+_[a-z0-9-]+_v\d{2}$")


def read_rgba(p: Path) -> np.ndarray:
    w, h = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
            "stream=width,height", "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip().split(",")]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4).copy()


def write_rgba(a: np.ndarray, p: Path):
    p.parent.mkdir(parents=True, exist_ok=True)
    h, w = a.shape[:2]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-i", "-",
                    "-frames:v", "1", str(p)], input=np.ascontiguousarray(a, np.uint8).tobytes(), check=True)


def disk(r: int) -> np.ndarray:
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def refit(alpha: np.ndarray) -> np.ndarray:
    """recoloca a figura num quadrado SIDE, encostada embaixo e centralizada"""
    ys, xs = np.where(alpha > 8)
    if not len(ys):
        sys.exit("a imagem ficou vazia (traço precisa ser branco sobre preto)")
    a = alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    side = max(a.shape)
    pad = np.zeros((side, side), np.float32)
    y0, x0 = side - a.shape[0], (side - a.shape[1]) // 2
    pad[y0:, x0:x0 + a.shape[1]] = a
    out = nd.zoom(pad, SIDE / side, order=1)[:SIDE, :SIDE]
    full = np.zeros((SIDE, SIDE), np.float32); full[:out.shape[0], :out.shape[1]] = out
    # margem de 2,5% em cima/lados, como nas referências
    m = int(SIDE * .025); inner = nd.zoom(full, (SIDE - 2 * m) / SIDE, order=1)
    res = np.zeros((SIDE, SIDE), np.float32); s = inner.shape[0]
    res[SIDE - s:, m:m + s] = inner
    return np.clip(res, 0, 255)


def sticker(alpha: np.ndarray) -> np.ndarray:
    m = alpha > 128
    # raio grande: as referências têm contorno aberto (nuca, cabeça na sombra) com vãos de até ~150 px
    close_r, out_r = int(SIDE * .065), int(SIDE * .016)
    # busto: tudo abaixo do primeiro traço de cada coluna é "corpo", limitado à vizinhança dos traços
    # (as referências têm contorno aberto: nuca sem linha, cabeça na sombra, busto que não toca a borda)
    has = m.any(0)
    top = np.where(has, m.argmax(0), SIDE)
    below = np.arange(SIDE)[:, None] >= top[None, :]
    near = nd.binary_dilation(m, disk(close_r))
    sil = nd.binary_fill_holes(below & near)
    sil = nd.binary_opening(sil, disk(out_r)) | m      # tira pontas finas do recorte
    sil = nd.binary_fill_holes(nd.binary_closing(np.pad(sil, out_r * 2), disk(out_r)))[out_r * 2:-out_r * 2, out_r * 2:-out_r * 2]
    ring = nd.binary_dilation(sil, disk(out_r)) & ~sil
    out = np.zeros((SIDE, SIDE, 4), np.uint8)
    out[sil] = (0, 0, 0, 255)
    out[ring] = (255, 255, 255, 255)
    a = alpha / 255.0
    for c in range(3):
        out[..., c] = np.where(sil, (a * 255).astype(np.uint8), out[..., c])
    return out


def stroke_stats(alpha: np.ndarray) -> dict:
    m = alpha > 128
    edt = nd.distance_transform_edt(m)
    ridge = m & (edt == nd.maximum_filter(edt, size=3)) & (edt > 1)
    wd = 2 * edt[ridge]
    ys, xs = np.where(m)
    return {"traco_mediana_px": float(np.median(wd)), "traco_pct_largura": float(np.median(wd) / SIDE * 100),
            "branco_pct": float(m.mean() * 100), "ocupacao_largura": float((xs.max() - xs.min()) / SIDE),
            "margem_topo": float(ys.min() / SIDE)}


def color_check(src: Path) -> list[str]:
    if src.suffix.lower() == ".svg":
        txt = src.read_text(encoding="utf-8").lower()
        cores = set(re.findall(r"#[0-9a-f]{3,6}\b|rgb\([^)]*\)", txt))
        ok = {"#000", "#000000", "#fff", "#ffffff"}
        ruins = [c for c in cores if c not in ok]
        ruins += [w for w in ("gradient", "filter", "opacity=\"0.", "<text") if w in txt]
        return ruins
    a = read_rgba(src)[..., :3].astype(int)
    return ["cor detectada"] if (a.max(2) - a.min(2)).max() > 24 else []


def qa_sheet(alpha: np.ndarray, stk: np.ndarray, out: Path, tmp: Path):
    write_rgba(np.dstack([np.full_like(alpha, 255, np.uint8)] * 3 + [alpha.astype(np.uint8)]), tmp / "a.png")
    write_rgba(stk, tmp / "s.png")
    f = ("color=black:s=600x600[bk];color=0x6b6b6b:s=600x600[gr];color=black:s=600x600[bk2];color=black:s=338x600[ph];"
         "[0]scale=600:600[a];[1]scale=600:600[s];[0]scale=200:200[sm];[0]scale=300:300[pa];"
         "[bk][a]overlay[c1];[gr][s]overlay[c2];[bk2][sm]overlay=200:200[c3];[ph][pa]overlay=19:300[c4];"
         "[c1][c2][c3][c4]hstack=4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "a.png"), "-i", str(tmp / "s.png"),
                    "-filter_complex", f, "-frames:v", "1", str(out)], check=True)


def animate(png: Path, nome: str, efeitos: list[str], dur: float, tmp: Path):
    outdir = STICK / "animados"; outdir.mkdir(exist_ok=True)
    for ef in efeitos:
        fr = tmp / f"fr_{ef}"
        subprocess.run(TOOL + ["animar", str(png), ef, str(fr), str(dur), "720"], check=True, cwd=ROOT)
        pat = str(fr / "f_%04d.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", pat, "-c:v", "libvpx-vp9",
                        "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "30", "-auto-alt-ref", "0",
                        str(outdir / f"{nome}_{ef}.webm")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", pat, "-filter_complex",
                        "[0]fps=20,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=reserve_transparent=1:max_colors=8[p];"
                        "[b][p]paletteuse=alpha_threshold=128", str(outdir / f"{nome}_{ef}.gif")], check=True)
        print(f"  animação {ef}: animados/{nome}_{ef}.webm + .gif")


def register(nome: str, a: argparse.Namespace, stats: dict):
    sp = ROOT / "assets/brand/style.json"
    st = json.loads(sp.read_text(encoding="utf-8"))
    if nome not in st["stick"]["poses"]:
        st["stick"]["poses"].append(nome)
        sp.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
    rp = STICK / "repertorio.json"
    rep = json.loads(rp.read_text(encoding="utf-8")) if rp.exists() else {"poses": []}
    rep["poses"] = [p for p in rep["poses"] if p["id"] != nome]
    item = {"id": nome, "arquivo": f"{nome}.png", "descricao": a.descricao or "", "emocao": a.emocao or "",
            "aderecos": [x for x in (a.aderecos or "").split(",") if x], "origem": a.entrada,
            "traco_px": round(stats["traco_mediana_px"], 1)}
    for k in ("enquadramento", "familia"):
        if getattr(a, k, None):
            item[k] = getattr(a, k)
    if a.fumaca:
        item["fumaca"] = [float(v) for v in a.fumaca.split(",")]
    rep["poses"].append(item)
    rp.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print("  registrada em style.json e repertorio.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("--nome", required=True)
    ap.add_argument("--espelhar", action="store_true"); ap.add_argument("--recorte")
    ap.add_argument("--animar"); ap.add_argument("--dur", type=float, default=1.0)
    ap.add_argument("--registrar", action="store_true")
    ap.add_argument("--nivel-preto", type=float, default=16, help="luminância que vira transparente (limpa ruído de JPG)")
    ap.add_argument("--apagar", action="append", default=[], help="x,y,w,h em px do quadro 1254 a zerar (artefatos)")
    ap.add_argument("--fade-lados", type=float, default=0, help="%% da largura com fade nas laterais (grade/cenário cortado)")
    ap.add_argument("--engrossar", type=int, default=0, help="px de dilatação do traço (arte de linha fina)")
    ap.add_argument("--descricao"); ap.add_argument("--emocao"); ap.add_argument("--aderecos"); ap.add_argument("--fumaca")
    ap.add_argument("--enquadramento"); ap.add_argument("--familia")
    a = ap.parse_args()
    if not NOME_RE.match(a.nome):
        sys.exit("nome fora do padrão personagem_<pose>_<emocao>_vNN (minúsculas, hífen entre palavras)")
    src = (ROOT / a.entrada).resolve()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        subprocess.run(TOOL + ["alfa", str(src), str(tmp / "alfa.png"), str(SIDE)], check=True, cwd=ROOT)
        alpha = read_rgba(tmp / "alfa.png")[..., 3].astype(np.float32)
        k = a.nivel_preto
        alpha = np.clip((alpha - k) * 255 / (255 - k), 0, 255)
        for r in a.apagar:
            x, y, w, h = [int(v) for v in r.split(",")]
            alpha[y:y + h, x:x + w] = 0
        if a.fade_lados:
            ys, xs = np.where(alpha > 8); x0, x1 = xs.min(), xs.max(); f = (x1 - x0) * a.fade_lados / 100
            col = np.clip(np.minimum(np.arange(SIDE) - x0, x1 - np.arange(SIDE)) / f, 0, 1)
            alpha *= (col * col * (3 - 2 * col))[None, :]
        if a.engrossar:
            alpha = nd.grey_dilation(alpha, footprint=disk(a.engrossar))
        if a.recorte:
            x, y, w, h = [int(v) for v in a.recorte.split(",")]
            alpha = alpha[y:y + h, x:x + w]
        if a.espelhar:
            alpha = alpha[:, ::-1]
        alpha = refit(alpha)
        png = STICK / f"{a.nome}.png"
        write_rgba(np.dstack([np.full(alpha.shape, 255, np.uint8)] * 3 + [alpha.astype(np.uint8)]), png)
        stk = sticker(alpha)
        write_rgba(stk, STICK / "sticker" / f"{a.nome}_sticker.png")
        (STICK / "qa").mkdir(exist_ok=True)
        qa_sheet(alpha, stk, STICK / "qa" / f"{a.nome}_qa.png", tmp)
        s = stroke_stats(alpha); cores = color_check(src)
        ok = lambda c: "OK " if c else "REVISAR"  # noqa: E731
        print(f"{a.nome}")
        print(f"  [{ok(1.0 <= s['traco_pct_largura'] <= 1.45)}] traço mediano {s['traco_mediana_px']:.0f}px "
              f"({s['traco_pct_largura']:.2f}% da largura; referência 1,0-1,4%)")
        print(f"  [{ok(7 <= s['branco_pct'] <= 18)}] branco {s['branco_pct']:.1f}% (referência 10-14%)")
        print(f"  [{ok(s['ocupacao_largura'] >= .8)}] figura ocupa {s['ocupacao_largura'] * 100:.0f}% da largura (referência 90-96%)")
        print(f"  [{ok(not cores)}] paleta só preto/branco{'' if not cores else ': ' + ', '.join(cores)}")
        print(f"  [{ok(True)}] nome padronizado; arquivos em assets/stick/ (png, sticker/, qa/)")
        print("  -> confira a folha qa/ a olho: rosto sem detalhes, chapéu legível em 200 px, recorte limpo")
        if a.animar:
            animate(png, a.nome, a.animar.split(","), a.dur, tmp)
        if a.registrar:
            register(a.nome, a, s)


if __name__ == "__main__":
    main()
