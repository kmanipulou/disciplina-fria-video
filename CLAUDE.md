# Disciplina Fria — Regras Globais do Projeto

## Identidade e Formato
- **Perfil:** Disciplina Fria (vídeos de 65-78s, acima de 1 min para monetizar; tom frio, analítico e direto; sem motivação genérica ou autoajuda).
- **Visual obrigatório:** fundo sempre preto puro (`#000000`) e personagem minimalista em estilo *sticker* branco puro (`#FFFFFF`), inspirado na silhueta de alto contraste com chapéu fedora, terno e gravata (sem rosto detalhado, degradês ou cores extras). Regras detalhadas de traço e proporção em `assets/brand/guia-de-estilo.md`.
- **Poses em `assets/stick/`:** as 6 originais `neutral`, `thinking`, `pointing`, `impact`, `calm`, `transition` (nunca alterar) + poses novas `personagem_<pose>_<emocao>_vNN`. Catálogo de todas em `assets/stick/repertorio.json`.

## Estrutura do Repositório
- `CLAUDE.md`: regras globais e mapa do projeto (manter curto para economizar tokens).
- `agents/`: personas e responsabilidades (`gestor-marketing.md`, `psicanalista.md`, `copywriter.md`, `criador-de-personagem.md`, `designer-motion.md`).
- `.claude/skills/`: instruções especializadas carregadas por etapa (`psicanalise-disciplina`, `roteiro-retencao`, `criacao-personagem`, `sync-audio-cues`, `stick-motion-presets`, `ffmpeg-pipeline`).
- `assets/brand/style.json`, `assets/brand/guia-de-estilo.md` e `assets/brand/fonts/`: identidade visual, guia do personagem, proporção de tela, tipografia (`Montserrat-Bold.ttf`) e regras de áudio/motion.
- `assets/stick/`: poses PNG + `repertorio.json`; `svg/` (fontes `.json`/`.svg` das poses novas), `sticker/` (versão com contorno), `qa/` (folhas de checagem), `animados/` (GIF/WebM com transparência).
- `assets/audio/`: arquivos de voz (gerados localmente ou enviados; aceita `.mp4`, `.mp3` ou `.wav`). `assets/voz/`: voz do canal para o Qwen3-TTS (`voz.json` + `referencia.wav`).
- `src/`: `pipeline.py` (Fase 2 com um comando: voz → sincronia → render → QA), `tts_local.py` (voz local Qwen3-TTS), `qa.py` (checagem automática), `make_video.py` (render), `align_words.py` (tempo de cada palavra, stable-ts), `sfx.py` (trilha + SFX em código), `engine/` (motor canvas: boneco, motion graphics, legendas, transições; render via Edge/Chrome), `personagem/` (`tracos.py` desenha poses em SVG, `exportar.py` gera PNG/sticker/QA/animações). `legacy/` = scripts antigos.
- `output/YYYY-MM-DD-slug-tema/`: artefatos de cada vídeo (`status.md`, `nucleo-psicologico.md`, `roteiro.md`, `publicacao.md`, `poses.md`, `words.json`, `cues.json` v2, `render.mp4`, `preview.jpg`, `metricas.md`).

## Fluxo em Três Fases
1. **Fase 1 (Roteiro e Poses):** `gestor-marketing` define briefing/status, consulta `psicanalista`, encaminha para `copywriter` gerar `roteiro.md` (175-210 palavras, lista numerada + CTAs honestos + `Lista de poses`) e `publicacao.md`, e pausa aguardando a voz (gerada no PC dos criadores com `src/pipeline.py`, ou enviada pronta). Enquanto isso, `criador-de-personagem` gera `poses.md`, reaproveitando o repertório e criando só as poses que faltam.
2. **Fase 2 (Áudio e Vídeo):** `python src/pipeline.py output/<projeto>` gera voz + `words.json`; `designer-motion` escreve `cues.json` v2 (poses do `poses.md`), confere stills e roda o mesmo comando com `--gpu` para `render.mp4` + `qa.md`. Instalação: `docs/instalacao-windows.md`.
3. **Fase 3 (Publicação):** criadores publicam com o `publicacao.md`, respondem à palavra-chave com a parte 2 e o `gestor-marketing` registra `metricas.md` após 48h.

## Economia de Tokens
- Delegue regras específicas às *skills* em `.claude/skills/` e aos agentes em `agents/`.
- Leia e escreva arquivos em `output/<projeto>/` em vez de repetir histórico longo no chat.
- Reutilize poses e *presets* existentes antes de criar novos componentes visuais (ordem: usar como está → espelhar → recortar → trocar adereço → desenhar do zero).
