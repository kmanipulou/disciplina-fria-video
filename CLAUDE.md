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
- `assets/stick/`: poses PNG + `repertorio.json`; `fontes/` (lotes de stickers dos criadores), `svg/` (fontes `.json`/`.svg` das poses novas), `sticker/` (versão com contorno), `qa/` (folhas de checagem), `animados/` (GIF/WebM com transparência).
- `assets/audio/`: vozes de cada vídeo, nomeadas `<projeto>.<ext>` (aceita `.mp4`, `.mp3` ou `.wav`). Os criadores mandam a voz pelo chat; o Claude copia para cá com `src/chat_io.py`.
- `src/`: `make_video.py` (Fase 2 inteira), `chat_io.py` (recebe a voz do chat e entrega o vídeo no chat), `align_words.py` (tempo de cada palavra), `sfx.py` (trilha + SFX em código), `engine/` (motor canvas: boneco, motion graphics, legendas, transições; render via Edge/Chrome no Windows ou Chromium na nuvem), `personagem/` (`tracos.py` desenha poses em SVG, `exportar.py` gera PNG/sticker/QA/animações, `importar_lote.py` importa stickers prontos). `legacy/` = scripts antigos.
- `output/YYYY-MM-DD-slug-tema/`: artefatos de cada vídeo (`status.md`, `nucleo-psicologico.md`, `roteiro.md`, `publicacao.md`, `poses.md`, `words.json`, `cues.json` v2, `render.mp4`, `preview.jpg`, `metricas.md`).

## Operação pelo Chat (padrão)
- **Fonte única:** este repositório no GitHub. A pasta local `C:\disciplina-fria-video` deixa de ser usada para produzir; para ter uma cópia local, basta fazer `git pull`.
- **Entradas:** os criadores mandam briefing, ajustes e o arquivo de voz da ElevenLabs no chat do projeto. O upload chega em `/mnt/project-files/uploads/hearth/<id>` (sem extensão) e vira `assets/audio/<projeto>.<ext>` com `python src/chat_io.py receber-voz output/<projeto> <upload>`.
- **Saídas:** todo artefato fica em `output/<projeto>/` e é commitado. O `render.mp4` final também é copiado com `python src/chat_io.py entregar output/<projeto>` e **anexado na resposta do chat**, junto do texto do `publicacao.md`.
- **Git:** commitar no branch de trabalho da sessão e abrir PR para a `main` (só um `render.mp4` por projeto; versões antigas e `_build/`/`stills/` não vão para o git). Arquivos acima de 50 MB pedem Git LFS antes do commit.
- **Ambiente na nuvem:** usar o ambiente `disciplina-fria-video` (libera o Hugging Face para o modelo do `faster-whisper` e instala as dependências).

## Fluxo em Três Fases
1. **Fase 1 (Roteiro e Poses):** `gestor-marketing` define briefing/status, consulta `psicanalista`, encaminha para `copywriter` gerar `roteiro.md` (175-210 palavras, lista numerada + CTAs honestos + `Lista de poses`) e `publicacao.md`, e pausa aguardando a voz: manda no chat o "Texto limpo para voz IA" para os criadores gerarem na ElevenLabs. Enquanto isso, `criador-de-personagem` gera `poses.md`, reaproveitando o repertório e criando só as poses que faltam.
2. **Fase 2 (Áudio e Vídeo):** quando os criadores mandarem o arquivo de voz no chat (copiado para `assets/audio/` com `chat_io.py receber-voz`), `designer-motion` gera `words.json` + `cues.json` v2 (poses do `poses.md`), confere stills, roda `python src/make_video.py output/<projeto> "assets/audio/<projeto>.<ext>"`, commita e entrega o `render.mp4` no chat (`chat_io.py entregar`).
3. **Fase 3 (Publicação):** criadores publicam com o `publicacao.md`, respondem à palavra-chave com a parte 2 e o `gestor-marketing` registra `metricas.md` após 48h.

## Economia de Tokens
- Delegue regras específicas às *skills* em `.claude/skills/` e aos agentes em `agents/`.
- Leia e escreva arquivos em `output/<projeto>/` em vez de repetir histórico longo no chat (no chat, só o resultado e os anexos).
- Reutilize poses e *presets* existentes antes de criar novos componentes visuais (ordem: usar como está → espelhar → recortar → trocar adereço → desenhar do zero).
