# Guia de estilo do personagem — Disciplina Fria

Referência: as 6 poses em `assets/stick/` (análise visual + medições em 2026-11-29).
Qualquer pose nova precisa parecer desenhada pela mesma mão. Na dúvida, compare lado a lado com `neutral.png` e `thinking.png`, que são as referências mais "limpas".

## 1. Paleta
- Só **preto `#000000`** (fundo e massas de sombra) e **branco `#FFFFFF`** (traço e áreas de luz).
- Medido: nenhuma cor (saturação máxima 12/255, ruído de compressão). Os cinzas são só antialiasing, 1,3 a 2,3% dos pixels.
- O branco cobre **10 a 14%** da imagem. O personagem é sobretudo preto, desenhado pela luz que bate nas bordas.
- Proibido: degradê, cinza chapado, cor, textura, sombra projetada, brilho.

## 2. Traço
- **Tinta pincelada com afinamento:** cada linha nasce fina, engrossa no meio e termina em ponta afiada. Nunca use espessura constante de caneta técnica.
- **Espessura medida** (tela de 1254 px): mediana de **12 a 17 px** (cerca de **1,0 a 1,4% da largura da imagem**), variando entre 8 e 23 px no mesmo desenho.
  - Ao desenhar em SVG com viewBox 1254, use `stroke-width` 14 como base, com afinamento nas pontas (melhor como formas preenchidas do que como `stroke`).
- **Massas brancas sólidas** (até ~90-110 px) só em: colarinho da camisa, faixa do chapéu, punho da camisa, ponta da gravata e a fumaça.
- **Linhas angulares e quebradas:** dobras em zigue-zague (formato de raio) nas lapelas, mangas e ombros. As curvas ficam reservadas para a aba do chapéu e a fumaça.
- **Contorno aberto:** os contornos têm interrupções onde a "luz estoura". Nada é fechado por completo; o preto do corpo se funde ao fundo.
- **Detalhe interno mínimo:** poucos traços curtos marcam nós dos dedos, dobras do tecido e a nervura da gravata.

## 3. Rosto e cabeça
- **O rosto nunca aparece.** Tudo abaixo da aba do chapéu é massa preta.
- **De perfil ou 3/4** (neutral, thinking, impact, transition): só uma linha fina recorta o perfil (testa, nariz, lábios, queixo), quebrada em zigue-zague, sem olho, boca desenhada nem orelha detalhada.
- **De frente** (calm, pointing): o rosto inteiro fica na sombra. Só aparecem mechas de cabelo espetadas nas têmporas e na nuca, em traço fino de 3 a 6 px.
- **Cabelo:** 3 a 6 mechas pontiagudas saindo por baixo do chapéu, na lateral e na nuca. Nunca há cabelo visível por cima.
- **Pescoço:** curto, marcado só pela borda do colarinho.

## 4. Chapéu (fedora)
- É o elemento de maior leitura da silhueta. Precisa ser reconhecível em 100 px de altura.
- **Aba larga** em forma de **crescente**: curva em S suave, mais grossa no meio e afinando nas pontas. A frente da aba **desce sobre os olhos** e a parte de trás sobe.
- **Largura da aba:** 55 a 65% da largura da imagem, ou seja, cerca de 1,8 a 2,2 vezes a largura da cabeça.
- **Copa** com amassado central (vinco em "V" visto de frente ou em diagonal de perfil), feita de 2 a 4 facetas angulares. Fica um pouco inclinada para o lado da aba que desce.
- **Faixa** sugerida por um **degrau ou corte** no contorno lateral da copa, às vezes com um bloco branco curto. Nunca é uma faixa contínua.
- **Topo do chapéu** a 2-4% da borda superior da imagem (margem mínima).

## 5. Terno, camisa e gravata
- **Lapelas grandes** em cunha (lapela de bico), com bordas em zigue-zague. Elas formam um "V" profundo até o meio do peito.
- **Ombros:** linhas diagonais longas, que saem do colarinho e caem quase até a borda da imagem.
- **Camisa:** só o **colarinho** aparece, como dois triângulos brancos sólidos que emolduram a gravata.
- **Gravata:** estreita e preta, com **contorno branco** e **uma nervura branca central** curta. O nó é pequeno e trapezoidal. Ela desce reta até sair do quadro.
- **Mangas:** dobras em zigue-zague no cotovelo, com a linha da manga do paletó separada do **punho branco** da camisa (faixa sólida no pulso).

## 6. Mãos
- **Grandes e expressivas**, cerca de 1 a 1,3 vezes o tamanho do rosto, sempre em primeiro plano quando aparecem.
- Dedos **longos e levemente angulosos**, nós dos dedos indicados por traços curtos internos, unhas não desenhadas.
- Desenhadas por contorno branco com interior preto (exceto o punho).
- Gestos do repertório: palmas abertas para a frente (calm), dedo apontado para a câmera em escorço (pointing), mão no queixo (thinking), cigarro entre os dedos indicador e médio (impact, transition).

## 7. Adereços
- **Cigarro:** um tubo reto e curto, desenhado como retângulo de contorno branco (sem brasa colorida), na horizontal, perto da boca e segurado entre os dedos.
- **Fumaça:** uma única fita em **S** que sobe da ponta do cigarro, com 2 a 3 curvas, preenchida de branco, afinando até sumir em ponta. Nunca nuvem nem partículas. No vídeo, o motor anima fios extras por cima (`src/engine/stick.js`).
- Adereço novo (relógio, papel, copo, caneta, celular etc.) deve seguir a mesma regra: silhueta preta, contorno branco afinado, um único detalhe interno e nenhum texto legível.

## 8. Proporções e enquadramento
- **Plano médio fechado (busto):** do topo do chapéu até o meio do peito ou da cintura. As poses cortam na borda inferior (neutral e pointing tocam a borda).
- **Canvas quadrado ~1254x1254** (neutral é 1211x1299). A figura ocupa **90 a 96% da largura**.
- **Cabeça com chapéu ≈ 1/3 da altura visível.** Ombros ≈ 2,2 vezes a largura da cabeça.
- **Ângulo:** 3/4 ou perfil, com leve inclinação. Nunca totalmente de costas.
- **Cabeça** no terço superior, centralizada ou levemente deslocada para o lado oposto ao gesto.

## 9. Leitura em celular (1080x1920)
- No vídeo, o personagem entra com ~940 px de largura (`POSE_BASE_W` em `stick.js`). Nessa escala o traço fica com ~10-13 px, legível. Abaixo de 400 px de largura, as mechas de cabelo e os detalhes internos somem; só a silhueta do chapéu e as lapelas seguram a leitura.
- O gesto precisa ser entendido **só pela silhueta**. Teste: reduza a pose a 200 px e confirme se a ação continua clara.

## 10. Repertório atual (nome do arquivo → o que mostra)
| Arquivo | Pose real | Emoção | Adereços | Observação |
|---|---|---|---|---|
| `neutral.png` | perfil, braços fora do quadro | neutra, fria | — | referência de proporção; traço 16 px |
| `thinking.png` | 3/4, mão no queixo | análise, dúvida | — | referência de mão; traço 16 px |
| `pointing.png` | frente, dedo apontado para a câmera | acusação, confronto | — | traço mais fino (12 px), com cabelo |
| `calm.png` | frente, **duas palmas levantadas** | defensiva, "não fui eu", rendição | — | **nome enganoso**; traço 12 px |
| `impact.png` | perfil, fumando | frieza, alívio | cigarro + fumaça | **nome enganoso** (não é impacto) |
| `transition.png` | 3/4, fumando | pausa, reflexão | cigarro + fumaça | quase igual a `impact` |

**Lote 2026-12-04 (19 stickers dos criadores, catálogo completo em `repertorio.json` e na skill `stick-motion-presets`):**
- **Família busto:** cartas, espelho, chave, corvo, tocando o chapéu e revólver. Traço de 13-14 px, dentro do guia.
- **Família plano médio:** meio corpo em linha fina (4-7 px), com cenário (grade, bengala) e adereços simbólicos (ampulheta, máscara, rei do xadrez, labirinto, fios, luva, pantera). Funciona como plano aberto e fica **fora** da regra de traço 14-17 px, que continua valendo para poses desenhadas pelo `criador-de-personagem`. A pantera é um adereço de sombra (preta, olhos e pelos em linha fina), nunca um segundo personagem.
- `Shadow Companion.jpg` tinha uma mancha branca no canto; a versão usada está limpa em `fontes/shadow-companion_limpo.png`.

Há duas famílias de traço: **fina** (calm e pointing, 12 px, mais cabelo e detalhe nas mãos) e **média** (as demais, 16-17 px). Poses novas devem seguir a **média** (14-17 px). Sugestão de padronização: `personagem_<pose>_<emocao>_vNN` (ex.: `personagem_maos-levantadas_defensivo_v01`), mantendo os nomes atuais como apelidos até que o motor seja atualizado.
