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

| `personagem_perfil-cigarro_frieza_v01` | perfil, cigarro na boca (fumaça animada) | desdém, superioridade fria |
| `personagem_revolver_ameaca_v01` | revólver erguido | risco, consequência séria |
| `personagem_engrenagem-bengala_calculo_v01` | engrenagem na mão, bengala, grade | plano calculado, sistema |
| `personagem_cortando-fios_ruptura_v01` | belisca fios de marionete, um arrebenta | romper manipulação ou vício |
| `personagem_mao-queixo-perfil_reflexao_v01` | perfil, mão no queixo | reflexão, "repara nisso" |
| `personagem_ampulheta_urgencia_v01` | ampulheta no peito | tempo passando, adiamento |
| `personagem_bracos-cruzados-pantera_vigilancia_v01` | braços cruzados, pantera discreta | limite, firmeza |
| `personagem_cartas_estrategia_v01` | cartas em leque | esconder o jogo, estratégia |
| `personagem_espelho_autoengano_v01` | espelho de mão | autoengano |
| `personagem_chave_solucao_v01` | chave antiga erguida | a solução, parte 2 |
| `personagem_rei-xadrez_controle_v01` | rei do xadrez nos dedos | controle, quem move as peças |
| `personagem_mascara_disfarce_v01` | máscara branca na mão | fingir, máscara social |
| `personagem_labirinto_mecanismo_v01` | disco-labirinto | mecanismo psicológico, armadilha |
| `personagem_maos-bolso_silencio_v01` | mãos no bolso, cabeça baixa | silêncio, não reagir |
| `personagem_corvo_presagio_v01` | corvo no ombro | aviso, mau presságio |
| `personagem_tirando-luva_preparo_v01` | tira a luva, bengala, grade | começar o trabalho |
| `personagem_pantera-ombro_dominio_v01` | braços cruzados, pantera no ombro | domínio dos impulsos |
| `personagem_pantera-sombra_instinto_v01` | pantera grande atrás | impulso, vício, lado sombra |
| `personagem_bengala_autoridade_v01` | mão na bengala, grade | autoridade calma |
| `personagem_tocando-chapeu_despedida_v01` | toca a aba do chapéu | encerramento, CTA final |

Fonte da verdade: `assets/stick/repertorio.json` (descrição, emoção, adereços e `usar_para` de cada pose) e a folha visual `assets/stick/qa/repertorio_folha.jpg`. Abra a folha antes de escolher poses: o nome pode enganar. Toda pose usada no `cues.json` precisa estar em `assets/brand/style.json` → `stick.poses` (é o que o motor carrega). As poses "plano-medio" (figura menor, traço fino) contrastam com as de busto; evite alternar as duas famílias em cortes seguidos.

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
| `contador` | `de`, `ate`, `prefixo`, `sufixo`, `rotulo`, `duracao`, `milhar` (`false` para anos: 1948, não 1.948) | tiques |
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
