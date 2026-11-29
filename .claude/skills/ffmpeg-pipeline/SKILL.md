---
name: ffmpeg-pipeline
description: Executa o render final do Disciplina Fria (src/make_video.py): stills de checagem, render paralelo no navegador, mixagem e exportação H.264/AAC com loudnorm.
---

# Render e empacotamento
Pré-requisitos (uma vez): `npm install` na raiz (playwright-core; usa o Edge/Chrome do sistema) e `pip install faster-whisper scipy soundfile`.

1. **Checagem rápida:** `python src/make_video.py output/<projeto> "<audio>" --stills 0.3,2.2,16.3` → `output/<projeto>/stills/`. Olhe os momentos mais cheios antes do render completo.
2. **Render:** `python src/make_video.py output/<projeto> "<audio>" --workers 6` (~30 s para 1 min de vídeo).
   - corta o silêncio inicial (gancho no frame 1), mixa voz + trilha escura abaixada + SFX (`src/sfx.py`),
   - renderiza o canvas em paralelo (`src/engine/render.js`), exporta `render.mp4` (1080x1920, 30 fps, H.264 CRF 17, AAC 192k, `alimiter` + `loudnorm` em -14 LUFS),
   - gera `preview.jpg`: 12 quadros com a área segura do TikTok em vermelho.
3. **Confira** `preview.jpg`: nada importante fora do retângulo vermelho, primeiro quadro nítido.
4. `--realinhar` refaz `words.json` (após trocar a voz). Pode apagar `_build/` e `stills/` depois.
