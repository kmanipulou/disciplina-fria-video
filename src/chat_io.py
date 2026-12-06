"""Entrada e saída pelo chat do projeto (Claude na nuvem).

Uso (na raiz do repositório):
    python src/chat_io.py receber-voz output/<projeto> /mnt/project-files/uploads/hearth/<id>
        Copia a voz enviada no chat (o upload chega sem extensão) para
        assets/audio/<projeto>.<ext>, detectando o formato com o ffprobe,
        e imprime o caminho para usar no make_video.py e no status.md.

    python src/chat_io.py entregar output/<projeto>
        Copia render.mp4 e preview.jpg para /mnt/project-files/<projeto>/,
        de onde o arquivo é anexado na resposta do chat.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT_FILES = Path("/mnt/project-files")
EXT = {"mp3": ".mp3", "wav": ".wav", "mov": ".mp4", "mp4": ".mp4", "m4a": ".m4a",
       "ogg": ".ogg", "flac": ".flac", "webm": ".webm"}


def probe(arquivo: Path) -> tuple[str, float]:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=format_name,duration",
                          "-of", "json", str(arquivo)], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"{arquivo} não é um arquivo de áudio/vídeo legível pelo ffprobe")
    fmt = json.loads(out.stdout)["format"]
    nomes = fmt["format_name"].split(",")
    ext = next((EXT[n] for n in nomes if n in EXT), "." + nomes[0])
    return ext, float(fmt.get("duration", 0))


def receber_voz(projeto: str, upload: str) -> None:
    src = Path(upload)
    if not src.is_file():
        sys.exit(f"upload não encontrado: {src}")
    ext, dur = probe(src)
    if src.suffix.lower() in EXT.values():
        ext = src.suffix.lower()
    destino = ROOT / "assets/audio" / f"{Path(projeto).name}{ext}"
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, destino)
    print(f"voz: {destino.relative_to(ROOT).as_posix()} ({dur:.1f}s)")


def entregar(projeto: str) -> None:
    proj = (ROOT / projeto).resolve()
    if not (proj / "render.mp4").is_file():
        sys.exit(f"render.mp4 não existe em {proj}")
    destino = PROJECT_FILES / proj.name
    destino.mkdir(parents=True, exist_ok=True)
    for nome in ("render.mp4", "preview.jpg"):
        if (proj / nome).is_file():
            shutil.copyfile(proj / nome, destino / nome)
            print(f"entregue: {destino / nome}")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "receber-voz":
        receber_voz(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "entregar":
        entregar(sys.argv[2])
    else:
        sys.exit(__doc__)
