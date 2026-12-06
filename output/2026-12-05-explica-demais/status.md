# Status — 2026-12-05-explica-demais

- **Etapa atual:** CONCLUIDO
- **Objetivo:** comentários e compartilhamento
- **Formato:** 9:16 (1080x1920, 30fps), alvo 65-78s, 169 palavras, fundo #000000, sticker #FFFFFF
- **Gancho (0-3s):** "Quem explica demais está pedindo permissão."
- **Palavras-chave:** comentário PERMISSÃO / parte 2 PONTO
- **Alvo do compartilhamento:** "quem não consegue dizer não sem um textão"
- **Tema da parte 2:** como dizer não em uma frase
- **Arquivo de áudio:** `assets/audio/ElevenLabs_2026-12-05T02_20_03_O Sem Coroa_gen_s50_v3.mp3` (76,7s)
- **Render:** `render.mp4`, 77,2s, 1080x1920, 30fps, `src/make_video.py` (motor do projeto, 26 cenas no `cues.json` v2)
- **Alinhamento:** `words.json` por segmentação de energia da voz casada com as 41 frases do roteiro (faster-whisper sem acesso ao modelo no ambiente de render); todas as frases casaram 1 a 1 com os trechos de fala, tempos por sílaba dentro de cada frase.
- **Artefatos gerados:** `nucleo-psicologico.md`, `roteiro.md`, `publicacao.md`, `poses.md`, `words.json`, `cues.json`, `render.mp4`, `preview.jpg`
- **Observação:** 167 palavras deram ~69s na voz do "Círculo pequeno" (~2,33 palavras/s). Com 169, a estimativa é ~72s.
- **Próxima ação:** KOJI revisa o `render.mp4`; se aprovado, publicar com o `publicacao.md` (marcar voz IA), responder PERMISSÃO/PONTO com a parte 2 e registrar `metricas.md` após 48h.
