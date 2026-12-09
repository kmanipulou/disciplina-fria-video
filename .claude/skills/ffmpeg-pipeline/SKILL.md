---
name: ffmpeg-pipeline
description: Executa a Fase 2 do Disciplina Fria com um comando (src/pipeline.py): voz local Qwen3-TTS ou arquivo pronto, sincronia stable-ts, stills, render paralelo no navegador, mixagem Pedalboard, volume -14 LUFS (pyloudnorm) e checagem automática qa.md.
---

# Render e empacotamento
Instalação (uma vez, Windows + NVIDIA): `docs/instalacao-windows.md`. Tudo roda local e de graça.

1. **Voz + sincronia:** `python src/pipeline.py output/<projeto>`
   - sem `--audio`: gera `assets/audio/<projeto>.wav` com a voz do canal (`src/tts_local.py`, Qwen3-TTS; voz definida em `assets/voz/voz.json`). Já existe? Reaproveita; `--nova-voz` refaz.
   - com `--audio "assets/audio/<arquivo>"`: usa a voz enviada (ElevenLabs etc.).
   - grava `words.json` (stable-ts, alinhamento forçado do texto do roteiro). Sem `cues.json`, para aqui: escreva o `cues.json` (skill `sync-audio-cues`) e rode de novo.
2. **Checagem rápida:** mesmo comando + `--stills 0.3,2.2,16.3` → `output/<projeto>/stills/`. Olhe os momentos mais cheios antes do render completo.
3. **Render:** mesmo comando + `--gpu` (codifica na placa NVIDIA; sem placa, omita).
   - corta o silêncio inicial (gancho no frame 1); voz tratada com Pedalboard (passa-alta, de-esser, compressão), trilha escura abaixada sob a fala, SFX (`src/sfx.py`);
   - volume levado a -14 LUFS com teto de -2,5 dBFS antes do AAC (pyloudnorm), H.264 1080x1920 30 fps, AAC 192k;
   - gera `preview.jpg` (12 quadros com a área segura do TikTok em vermelho) e `qa.md`.
4. **Confira** `qa.md` (nenhuma linha `FALHA`; `REVISAR` = olhar e decidir) e `preview.jpg` (nada importante fora do retângulo vermelho). `python src/qa.py output/<projeto>` refaz só a checagem.
5. Pode apagar `_build/` e `stills/` depois. Comando antigo continua valendo: `python src/make_video.py output/<projeto> "<audio>" [--realinhar] [--gpu]`.
