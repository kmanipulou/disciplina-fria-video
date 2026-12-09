---
name: roteiro-retencao
description: Escreve roteiros de 65-78s (175-210 palavras) do Disciplina Fria com gancho de 3s, lista numerada com loop aberto, três CTAs de interação (comentar palavra-chave, compartilhar, parte 2), marcações para voz IA e para o motor, e o pacote de publicação.
---

# Roteiro de retenção e alcance (Disciplina Fria)
Baseado no vídeo de melhor desempenho do perfil (83s, 94,8 mil curtidas, 3,3 mil comentários, 20,3 mil salvamentos, 14,3 mil compartilhamentos). Ele funciona porque combina **promessa de poder + lista numerada + pedidos de interação justificados + um item final retido para os comentários**.

## Duração
- **175 a 210 palavras** (a voz fala ~2,4-2,7 palavras/s, o que dá 65-78s; na voz local, ajuste fino com `ritmo` em `assets/voz/voz.json`). Precisa passar de 60s para entrar na monetização do TikTok.
- Frases de no máximo 12 palavras. Uma ideia por frase.

## Estrutura obrigatória (tempos aproximados)
| Bloco | Tempo | Função | Como escrever |
|---|---|---|---|
| **1. Gancho** | 0-3s | parar a rolagem | promessa de controle/poder ou ruptura de crença, falando com "você". Sem saudação. Ex.: "Como parar de negociar com a própria preguiça." / "Você não procrastina. Você terceiriza." |
| **2. Aposta** | 3-8s | por que importa | 2-3 áreas concretas onde isso muda a vida (trabalho, corpo, dinheiro, relações). |
| **3. Peso** | 8-12s | conhecimento "proibido" | uma frase que eleva o valor: "Pouca gente aguenta ouvir isso." / "Depois que você vê, não dá pra desver." |
| **4. CTA 1 — comentário** | ~12s | sinal para o algoritmo | `Comenta <PALAVRA> para o algoritmo saber que você quer <benefício>.` Use UMA palavra-chave curta e ligada ao tema (FRIO, CONTROLE, AGORA, DÍVIDA). |
| **5. Lista numerada** | 13-55s | loop aberto | "Primeiro…", "Segundo…", "Terceiro, o mais pesado…". Cada item segue a fórmula abaixo. Anuncie que são 3 logo no início do bloco. |
| **6. CTA 2 — compartilhar/salvar** | entre os itens 2 e 3 (~35s) | alcance | `Manda pra <pessoa específica> que <comportamento reconhecível>.` ou `Salva pra ouvir de novo amanhã, quando a desculpa voltar.` |
| **7. Re-gancho** | ~58s | segurar até o fim | "Agora presta atenção." / "Essa é a parte que ninguém te conta." |
| **8. Tese + CTA 3 — parte 2** | final | comentários + série | tese em 1-2 frases frias, depois `Comenta <PALAVRA2> que eu mostro <aprofundamento> na parte 2.` A última frase deve combinar com o gancho (loop). |

**Fórmula de cada item da lista:** nome do mecanismo (conceito com nome próprio, ex.: "a dívida do eu de amanhã") → cena reconhecível do dia a dia → o mecanismo psíquico em 1 frase → frase de corte com 3 a 6 palavras.
- O item 3 é o mais forte: anuncie ("o mais pesado", "o que ninguém fala").
- Uma virada (pergunta, número, contraste) a cada 6-8s. Nenhum trecho de 8s pode ser só explicação.

## Regras de integridade (não negociáveis)
- **Proibido isca falsa**, como "aperta compartilhar e a 4ª pessoa do WhatsApp está te vigiando". É mentira, contraria a marca (Disciplina Fria = lucidez contra autoengano) e vai contra as diretrizes do TikTok sobre engajamento enganoso, podendo tirar o vídeo do Para Você. Todo CTA deve pedir uma ação honesta, com motivo real.
- **Entregue o que prometeu.** Os 3 itens são explicados no vídeo. A "parte 2" aprofunda, não completa algo cortado, e precisa ser gravada (de preferência como resposta em vídeo aos comentários da palavra-chave).
- Sem promessa de resultado garantido, diagnóstico clínico ou "psicologia sombria" para manipular outras pessoas. O poder aqui é **sobre si mesmo**.
- Tom frio e analítico, sem coaching, frases motivacionais genéricas, emojis ou exclamações.

## Marcações
- **Voz IA:** `[pausa curta]`, `[pausa longa]` (depois de ponto viram silêncio exato; no meio da frase, reticências); **CAIXA ALTA** só na palavra de maior ênfase de cada bloco (no máximo 5 no roteiro).
- **Motor (apenas nas seções, nunca no texto limpo):** `{CTA:comentario:PALAVRA}`, `{CTA:compartilhar}`, `{CTA:salvar}`, `{CTA:parte2:PALAVRA2}`, `{LISTA:1}`, `{LISTA:2}`, `{LISTA:3}`, colocadas no início da frase onde o elemento deve aparecer. O `designer-motion` transforma isso em elementos do `cues.json`.

## Saídas
1. `roteiro.md`: cabeçalho (`Projeto`, `Duração alvo: 65-78s`, `Contagem de palavras: N`, `Palavra-chave 1`, `Palavra-chave 2`); seções `Gancho`, `Aposta`, `Peso`, `CTA comentário`, `Lista (1, 2, 3 + CTA compartilhar)`, `Re-gancho`, `Tese e parte 2`; seção `Lista de poses` (tabela: id, descrição da pose, emoção, adereços, momento do roteiro; consulte `assets/stick/repertorio.json`); bloco **Texto limpo para voz IA** (sem títulos, sem `{...}`).
2. `publicacao.md`:
   - **Texto da capa:** o gancho em até 6 palavras;
   - **2 ganchos alternativos** para teste A/B;
   - **Legenda:** 1 frase que provoca resposta + "Comenta PALAVRA" + 3 a 5 hashtags de nicho (#disciplina #autoconhecimento #psicologia #procrastinacao…). Nada de hashtags sem sentido;
   - **Comentário fixado:** uma pergunta que divide opiniões, ligada à tese;
   - **Parte 2:** tema e primeira frase do vídeo-resposta.

## Checklist antes de entregar
- [ ] 175-210 palavras e gancho com menos de 12 palavras
- [ ] CTA de comentário até 13s, com palavra-chave única
- [ ] Lista "primeiro/segundo/terceiro" anunciada, com o item 3 como o mais forte
- [ ] CTA de compartilhar ou salvar honesto, para uma pessoa específica
- [ ] Re-gancho antes da tese, CTA de parte 2 e última frase que fecha o loop
- [ ] Nenhuma isca falsa, nenhuma promessa não entregue
