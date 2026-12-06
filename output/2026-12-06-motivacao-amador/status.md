# Status — 2026-12-06-motivacao-amador

- **Etapa atual:** FASE 2 CONCLUÍDA, aguardando revisão de KOJI
- **Objetivo:** comentários e compartilhamento
- **Formato:** 9:16 (1080x1920, 30fps), 175 palavras, fundo #000000, sticker #FFFFFF
- **Gancho (0-3s):** "Motivação é para amador."
- **Palavras-chave:** comentário PADRÃO / parte 2 MÍNIMO
- **Alvo do compartilhamento:** "quem recomeça a vida toda segunda-feira"
- **Tema da parte 2:** como montar um padrão mínimo que roda sem vontade
- **Arquivo de áudio:** `assets/audio/2026-12-06-motivacao-amador.mp3` (original: `ElevenLabs_2026-12-06T02_02_30_O Sem Coroa_gen_s50_v3.mp3`, 69,5s)
- **Render:** `render.mp4`, 70,0s, 1080x1920, 30fps, `src/make_video.py` (28 cenas no `cues.json` v2)
- **Poses:** 28 cenas, 13 com o lote novo de stickers (2026-12-04), resto do repertório original; nenhuma pose nova desenhada
- **Alinhamento:** `words.json` por segmentação de energia da voz casada com as 39 frases do roteiro (faster-whisper sem acesso ao modelo no ambiente de render); as 39 frases casaram 1 a 1 com os trechos de fala, tempos por sílaba dentro de cada frase.
- **Artefatos gerados:** `nucleo-psicologico.md`, `roteiro.md`, `publicacao.md`, `poses.md`, `words.json`, `cues.json`, `render.mp4`, `preview.jpg`
- **Próxima ação:** KOJI revisa o `render.mp4`; se aprovado, publicar com o `publicacao.md` (marcar voz IA), responder PADRÃO/MÍNIMO com a parte 2 e registrar `metricas.md` após 48h.
