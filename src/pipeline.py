"""Fase 2 com um comando: voz local -> words.json -> (cues.json) -> render.mp4 -> qa.md.

Uso (na raiz do repositório):
    python src/pipeline.py output/<projeto>                  # gera a voz se faltar, alinha e renderiza
    python src/pipeline.py output/<projeto> --audio "assets/audio/x.mp3"   # usa uma voz pronta (ElevenLabs etc.)
    python src/pipeline.py output/<projeto> --nova-voz       # refaz a voz local mesmo se já existir
    python src/pipeline.py output/<projeto> --stills 0.3,2.2,16.3          # só quadros de checagem
Opções repassadas ao make_video.py: --gpu (codifica na placa NVIDIA), --workers N.

Sem cues.json o pipeline para depois do words.json: o designer-motion escreve o cues.json
(skill sync-audio-cues) e você roda o mesmo comando de novo.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import align_words  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def rel(p: Path) -> str:
    return p.resolve().relative_to(ROOT).as_posix()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto")
    ap.add_argument("--audio")
    ap.add_argument("--nova-voz", action="store_true")
    ap.add_argument("--stills")
    ap.add_argument("--gpu", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    proj = (ROOT / a.projeto).resolve()
    if not (proj / "roteiro.md").exists():
        sys.exit(f"{proj} não tem roteiro.md")

    # 1. voz
    if a.audio:
        audio = (ROOT / a.audio).resolve()
    else:
        audio = ROOT / "assets" / "audio" / f"{proj.name}.wav"
        if a.nova_voz or not audio.exists():
            import tts_local
            print("== 1/3 voz (Qwen3-TTS)")
            tts_local.gerar(proj, audio)
        else:
            print(f"== 1/3 voz: usando {rel(audio)} (--nova-voz para refazer)")
    if not audio.exists():
        sys.exit(f"áudio não encontrado: {audio}")

    # 2. tempos das palavras (refaz se o áudio for mais novo que o words.json)
    wf = proj / "words.json"
    if not wf.exists() or wf.stat().st_mtime < audio.stat().st_mtime:
        print("== 2/3 alinhamento (stable-ts)")
        align_words.main(rel(proj), rel(audio))
    else:
        print("== 2/3 words.json em dia")

    # 3. render + QA
    if not (proj / "cues.json").exists():
        print(f"\nPARADO: falta {rel(proj / 'cues.json')}. Peça ao designer-motion (skill sync-audio-cues),"
              f" depois rode de novo:\n  python src/pipeline.py {rel(proj)}" + (f' --audio "{rel(audio)}"' if a.audio else ""))
        return
    print("== 3/3 render")
    cmd = [sys.executable, str(ROOT / "src" / "make_video.py"), rel(proj), rel(audio), "--workers", str(a.workers)]
    if a.stills:
        cmd += ["--stills", a.stills]
    if a.gpu:
        cmd += ["--gpu"]
    sys.exit(subprocess.run(cmd, cwd=ROOT).returncode)


if __name__ == "__main__":
    main()
