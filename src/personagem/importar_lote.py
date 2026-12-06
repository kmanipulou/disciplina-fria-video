"""Importa um lote de stickers prontos (PNG/JPG branco sobre preto) para o repertório.

    python src/personagem/importar_lote.py assets/stick/fontes/lote-AAAA-MM-DD.json [--so nome1,nome2]

Cada item do lote: fonte (relativa a assets/stick/), nome (personagem_<pose>_<emocao>_vNN), familia
(busto | plano-medio), enquadramento, descricao, emocao, aderecos ("a,b") e, opcionais, fade_lados,
apagar ["x,y,w,h"], recorte, espelhar, engrossar, fumaca "x,y". Roda exportar.py --registrar em cada um.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lote"); ap.add_argument("--so")
    a = ap.parse_args()
    lote = json.loads((ROOT / a.lote).read_text(encoding="utf-8"))
    so = set(a.so.split(",")) if a.so else None
    for p in lote["poses"]:
        if so and p["nome"] not in so:
            continue
        cmd = [sys.executable, str(ROOT / "src/personagem/exportar.py"), f"assets/stick/{p['fonte']}", "--nome", p["nome"],
               "--registrar", "--descricao", p.get("descricao", ""), "--emocao", p.get("emocao", ""),
               "--aderecos", p.get("aderecos", ""), "--familia", p.get("familia", ""),
               "--enquadramento", p.get("enquadramento", "")]
        for k in ("fade_lados", "recorte", "engrossar", "fumaca"):
            if p.get(k):
                cmd += ["--" + k.replace("_", "-"), str(p[k])]
        for r in p.get("apagar", []):
            cmd += ["--apagar", r]
        if p.get("espelhar"):
            cmd.append("--espelhar")
        subprocess.run(cmd, check=True, cwd=ROOT)


if __name__ == "__main__":
    main()
