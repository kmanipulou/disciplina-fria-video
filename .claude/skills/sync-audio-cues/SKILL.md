---
name: sync-audio-cues
description: Gera words.json (tempo de cada palavra) e o cues.json versão 2 do Disciplina Fria, ancorando cada cena e elemento a índices de palavras da voz.
---

# Sincronia palavra a palavra (cues.json v2)

## 1. Tempos das palavras
`python src/pipeline.py output/<projeto>` (ou `python src/align_words.py output/<projeto> "assets/audio/<arquivo>"`) grava
`output/<projeto>/words.json`: alinhamento forçado do texto do roteiro com o áudio (stable-ts + Whisper `large-v3-turbo` na GPU,
`small` na CPU). Confira a linha `casadas N/M`: abaixo de ~95%, a voz não segue o roteiro (frase pulada ou trocada).
Nunca estime tempos por energia do áudio: se o Whisper não rodar, peça ao KOJI para rodar o pipeline no PC dele.
Liste os índices para escrever os cues:
`python -c "import json;[print(i,w['w']) for i,w in enumerate(json.load(open('output/<projeto>/words.json',encoding='utf-8')))]"`

## 2. cues.json (versão 2)
```json
{"versao": 2, "enfase": [4, 98], "trilha_ganho": 0.16,
 "cenas": [
   {"palavra": 0, "pose": "neutral", "anim": "entra", "camera": "push", "transicao": "corte"},
   {"palavra": 59, "pose": "impact", "anim": "respira", "camera": "estavel", "transicao": "whip",
    "elementos": [{"tipo": "comparativo", "palavra": 59, "esq": "ALÍVIO", "esq_sub": "AGORA",
                   "dir": "CONTA", "dir_sub": "DEPOIS", "dir_palavra": 64}]}
 ]}
```
- **Cena** começa na palavra `palavra` (índice em words.json) e vai até a próxima cena. A 1ª cena começa em 0.
- **Elemento** aparece em `palavra` (absoluto) ou `em` (segundos após o início da cena). Qualquer campo `X_palavra` vira `X_em` relativo ao elemento (ex.: `dir_palavra`, `risco_palavra`); `ate_palavra` esconde o elemento.
- **`enfase`**: índices extras de palavras de impacto (além das em CAIXA ALTA no roteiro): legenda em caixa branca, *punch* de câmera e *boom* grave. Use 3 a 5 por vídeo.
- **`legenda: false`** na cena esconde a legenda automática (use quando o elemento já mostra o texto, ex.: `riscar`).
- Opcional: `lado` (`centro`/`esq`/`dir`), `espelhar`, `escala`, `sfx: [{"tipo": "heartbeat", "em": 0.2, "ganho": 0.5}]`.

## Marcações do roteiro → elementos
O `roteiro.md` traz `{CTA:...}` e `{LISTA:n}` no início da frase. Ancore o elemento na 1ª palavra dessa frase, numa cena própria (legenda ligada):
- `{CTA:comentario:FRIO}` → `{"tipo": "cta_comentario", "palavra": i, "palavra_chave": "FRIO"}` (pose `pointing`, transição `zoom` ou `flash`)
- `{CTA:compartilhar}` → `cta_compartilhar` com `texto` = a pessoa citada no roteiro ("QUEM DIZ AMANHÃ EU COMEÇO")
- `{CTA:salvar}` → `cta_salvar`; `{CTA:parte2:DÍVIDA}` → `cta_parte2` com `palavra_chave`
- `{LISTA:n}` → `{"tipo": "lista", "palavra": i, "n": n, "total": 3, "titulo": "<nome do mecanismo>"}`, com `transicao: "zoom"` e `anim: "impacto"` na cena

## Ritmo para retenção
- Nova cena a cada 1,5 a 3 s; nunca mais de 4 s sem troca de pose, câmera ou elemento.
- Gancho (0-3 s): cena 1 com `entra` + `push`; 2ª cena com `impacto` + `transicao: zoom` na palavra-chave.
- Alterne transições (`whip` na maioria, `zoom`/`flash`/`glitch` só nos pontos de virada).
- Os valores de `pose`, `anim`, `camera`, `transicao` e `elementos` estão na skill `stick-motion-presets`.
