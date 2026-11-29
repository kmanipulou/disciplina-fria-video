---
name: stick-motion-presets
description: Catálogo de poses, animações do boneco, câmeras, transições e elementos de motion graphics que o motor src/engine entende no cues.json v2.
---

# Presets do motor (src/engine)
Tudo branco `#FFFFFF` sobre preto `#000000`. O boneco nunca fica parado (respiração e balanço sempre ativos).
Layout 1080x1920: elementos no topo (y 250-560), legenda em y 640, boneco de y 790 para baixo. Área segura TikTok: x 80-940, y 220-1500.

## Poses (o que a imagem realmente mostra)
| pose | imagem | use para |
|---|---|---|
| `neutral` | perfil, de pé | afirmações, narração neutra |
| `thinking` | mão no queixo | dúvida, mecanismo mental |
| `pointing` | aponta para quem assiste | acusação direta, "você" |
| `calm` | **mãos levantadas** (defensivo) | desculpa, cansaço, "não sou eu" |
| `impact` | fumando, frio (fumaça animada) | conclusão fria, alívio, "eu de amanhã" |
| `transition` | fumando, variação | pausa, virada lenta |

Poses novas (`personagem_<pose>_<emocao>_vNN`) ficam em `assets/stick/repertorio.json` e valem no `cues.json` pelo `id`, assim como as 6 originais.

## anim (boneco)
`respira` (padrão) · `entra` (mola de baixo) · `impacto` (soco de escala + tremor) · `giro` (desliza lateral inclinado) · `recua` (afasta = perde força) · `avanca` (aproxima = pressão) · `firme`

## camera
`push` (padrão) · `pull` · `pan` · `tremida` · `zoom_rosto` (fechamento) · `estavel`. Palavras de ênfase somam *punch* + tremor automaticamente.

## transicao (entrada da cena)
`corte` (padrão) · `whip` (chicote com motion blur + whoosh) · `zoom` (punch-in + thud) · `flash` (clarão branco) · `glitch` (fatias deslocadas + ruído digital)

## elementos
| tipo | parâmetros | SFX automático |
|---|---|---|
| `rotulo` | `texto`, `y`, `tamanho`, `cor` (`branco`) | — |
| `comparativo` | `esq`, `esq_sub`, `dir`, `dir_sub`, `dir_em`/`dir_palavra` | tique |
| `riscar` | `texto`, `y`, `risco_em`/`risco_palavra` | rabisco |
| `duplo` | `pose`, `rotulo`, `lado` (`dir`) — boneco fantasma espelhado | whoosh |
| `relogio` | `x`, `y`, `r`, `velocidade` | tique por segundo |
| `calendario` | `texto`, `cabecalho`, `periodo`, `vezes` (0 = não vira), `rotulo` | folha virando |
| `assinatura` | `rotulo`, `duracao` | caneta |
| `contador` | `de`, `ate`, `prefixo`, `sufixo`, `rotulo`, `duracao` | tiques |
| `grafico` | `de`, `ate`, `rotulo`, `prefixo`, `sufixo`, `duracao` | riser |
| `barra` | `rotulo`, `valor`, `ate` (0-1), `duracao` | riser |
| `degraus` | `n` | tiques |
| `arvore` | `niveis`, `seed`, `duracao` | brilho |
| `seta` | `de` [x,y], `para` [x,y], `rotulo` | whoosh |
| `quadro` | — (cantoneiras na legenda) | — |
| `linhas` | `x`, `y` (linhas de impacto) | whoosh |
| `pulso` | `x`, `y` (anéis) | batimento |
| `lista` | `n`, `total` (3), `titulo` — "01/03", pontos de progresso e nome do mecanismo | thud + tique |
| `cta_comentario` | `palavra_chave`, `rotulo`, `y_icone` (1290) — cartão "COMENTA X" + seta para o botão | whoosh + sino |
| `cta_compartilhar` | `texto` (quem), `rotulo`, `y_icone` (1550) | whoosh + sino |
| `cta_salvar` | `texto`, `rotulo`, `y_icone` (1420) | whoosh + sino |
| `cta_parte2` | `palavra_chave`, `rotulo`, `y_icone` (1290) | whoosh + sino |

Novo elemento: adicione uma função em `ELEMENTOS` (`src/engine/motion.js`) e, se tiver som, uma regra em `auto_sfx` (`src/sfx.py`). Documente aqui.
