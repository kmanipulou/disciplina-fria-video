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
| `personagem_perfil-cigarro_frieza_v01` | perfil, cigarro (fumaça animada) | frieza calculada |

### Lote de stickers 2026-12-04 (use o `id` completo no `cues.json`)
**Família busto** (traço grosso, igual às originais; troca direta com elas):
| id | imagem | use para |
|---|---|---|
| `personagem_cartas_estrategia_v01` | cartas em leque diante do rosto | esconder o jogo, estratégia, "eles não mostram" |
| `personagem_espelho_autoengano_v01` | espelho de mão com silhueta | autoengano, autoimagem, "quem você vê" |
| `personagem_chave_solucao_v01` | chave antiga erguida | a virada, a solução, item 3 da lista, CTA parte 2 |
| `personagem_corvo_presagio_v01` | corvo no ombro | aviso, consequência que chega, "isso vai voltar" |
| `personagem_tocando-chapeu_despedida_v01` | mão na aba do chapéu | fechamento, última frase, CTA final |
| `personagem_revolver_ameaca_v01` | revólver erguido | ameaça, risco mortal à meta; **use no máximo 1x por vídeo** (arma pode reduzir a distribuição no TikTok) |

**Família plano médio** (linha fina, meio corpo, figura menor e com cenário; vale como "plano aberto". Para fechar, use `camera: zoom_rosto`):
| id | imagem | use para |
|---|---|---|
| `personagem_mao-queixo-perfil_reflexao_v01` | perfil, mão no queixo | análise; alternativa a `thinking` |
| `personagem_maos-bolso_silencio_v01` | mãos nos bolsos, cabeça baixa (figura estreita) | silêncio, peso, pausa antes do re-gancho |
| `personagem_bracos-cruzados-pantera_vigilancia_v01` | braços cruzados, pantera discreta | postura fechada, limite, desconfiança |
| `personagem_pantera-ombro_dominio_v01` | braços cruzados, pantera visível no ombro | domínio de si, o instinto sob controle |
| `personagem_pantera-sombra_instinto_v01` | pantera grande envolvendo a figura | impulso, o lado que te domina, vício |
| `personagem_ampulheta_urgencia_v01` | segura ampulheta | tempo perdido, prazo, "amanhã" |
| `personagem_rei-xadrez_controle_v01` | rei do xadrez entre os dedos | controle, quem decide, xeque |
| `personagem_mascara_disfarce_v01` | máscara branca afastada do rosto | máscara social, fingir, personagem |
| `personagem_labirinto_mecanismo_v01` | disco-labirinto com engrenagens | "o mecanismo", explicar como a mente funciona |
| `personagem_engrenagem-bengala_calculo_v01` | engrenagem-labirinto + bengala, grade | plano frio, cálculo, sistema |
| `personagem_cortando-fios_ruptura_v01` | corta fios de marionete | romper manipulação, libertação, "corta isso" |
| `personagem_tirando-luva_preparo_v01` | tira a luva, grade ao fundo | "agora é sério", hora de agir |
| `personagem_bengala_autoridade_v01` | encostado na grade, mão na bengala | autoridade, calma de quem já venceu |

Regras de uso:
- **Busto ↔ plano médio é troca de plano.** Use para dar ritmo (abrir no plano médio e cortar para busto no impacto), não alterne a cada cena. Em `duplo`, prefira poses da mesma família.
- **Adereço = conceito.** Escolha a pose pelo objeto que materializa a frase (ampulheta = tempo, máscara = fingir). Um adereço por ideia; não repita o mesmo adereço em mais de 2 cenas.
- As poses com grade (`engrenagem-bengala`, `tirando-luva`, `bengala`) têm as laterais em fade; não use `lado: esq/dir` nelas (a grade fica cortada).
- Nenhuma pose nova fuma; a fumaça animada continua só em `impact`, `transition` e `perfil-cigarro`.
- Lista completa e detalhes: `assets/stick/repertorio.json` (campos `familia` e `enquadramento`). Novas poses (`personagem_<pose>_<emocao>_vNN`) valem no `cues.json` pelo `id`, assim como as originais.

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
