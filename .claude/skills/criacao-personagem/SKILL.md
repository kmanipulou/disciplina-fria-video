---
name: criacao-personagem
description: Extrai a lista de poses do roteiro, decide entre reaproveitar ou criar cada pose do personagem noir do Disciplina Fria, desenha poses novas em SVG com o traço de pincel do guia e exporta PNG transparente, sticker, folha de checagem e animações (pop, glitch, tremor, fade).
---

# Criação de poses do personagem
Base obrigatória: `assets/brand/guia-de-estilo.md` (leia antes de desenhar) e `assets/stick/repertorio.json` (o que já existe).

## 1. Lista de poses (`output/<projeto>/poses.md`)
Se o `roteiro.md` não trouxer a seção `Lista de poses`, extraia uma pose por frase de impacto, CTA ou item da lista:

| id | descrição da pose | emoção | adereços | momento do roteiro | decisão |
|---|---|---|---|---|---|
| p01 | perfil, cigarro na boca, olhar para baixo | frieza | cigarro, fumaça | "O alívio é imediato." | reaproveitar: `impact` |
| p02 | olha o relógio de pulso, braço erguido | pressa, pressão | relógio | "E quando o amanhã chega," | nova: `personagem_relogio-pulso_pressao_v01` |

Mire em 6 a 10 poses por vídeo, escolhidas entre as 26 do repertório (6 originais + 20 novas; veja `usar_para` em `assets/stick/repertorio.json` e a folha `assets/stick/qa/repertorio_folha.jpg`), mais 0 a 2 novas. Pose nova só se nenhuma do repertório servir e o gesto mudar o sentido da cena.

## 2. Decisão: reaproveitar antes de desenhar
Para cada linha, compare com o repertório (descrição, emoção, adereços, enquadramento), nesta ordem:
1. **Usar como está:** a pose existente comunica a emoção. Anote o `id`.
2. **Espelhar:** mesmo gesto voltado para o outro lado → `exportar.py <pose>.png --espelhar`.
3. **Recortar:** plano mais fechado (só chapéu e rosto, mão em close) → `--recorte x,y,w,h` (coordenadas da imagem original).
4. **Trocar ou somar adereço:** a pose como `base` no `desenho.json`, mais `pretos` (apagar) e `tracos` (adereço novo). Exemplo pronto: `assets/stick/svg/personagem_perfil-cigarro_frieza_v01.json`.
5. **Desenhar do zero:** só quando nenhuma das opções acima serve.

## 3. Desenho em SVG (`assets/stick/svg/<nome>.json` → `.svg`)
Não escreva caminhos SVG à mão. Descreva o desenho no JSON e rode `python src/personagem/tracos.py assets/stick/svg/<nome>.json`:
- `tracos`: linha central de cada traço; o script gera o pincel (fino nas pontas, `largura` no meio). Padrão: **16** (guia: 14-17). Detalhes internos (nós dos dedos, mechas de cabelo) usam 6 a 9; o contorno do cigarro, 8.
- `formas`: massas brancas sólidas (colarinho, punho, faixa do chapéu).
- `pretos`: apagam partes de uma `base` (ex.: remover um braço para desenhar outro).
- `curva: true` só na aba do chapéu e na fumaça; o resto é poligonal e angular, com dobras em zigue-zague.
- Canvas 1254x1254, busto encostado embaixo, topo do chapéu a 2-4% da borda, figura ocupando 90-96% da largura.
- **Rosto:** massa preta. De perfil, só a linha quebrada de testa, nariz, lábios e queixo (largura 9-12). Nunca olhos, boca desenhada ou expressão.
- **Mãos:** grandes (1 a 1,3 vezes o rosto), contorno branco, 2 a 4 traços curtos de nós dos dedos e punho branco sólido.
- Para mapear coordenadas de uma pose existente, recorte com grade: `ffmpeg -i assets/stick/<pose>.png -vf "crop=500:500:X:Y,drawgrid=w=50:h=50:c=red@0.6" grade.png` e veja a imagem.

## 4. Exportação e checagem
```
python src/personagem/exportar.py assets/stick/svg/<nome>.svg --nome <nome> [--animar pop,glitch,tremor,fade] \
    --registrar --descricao "..." --emocao "..." --aderecos "..."
```
O comando gera:
- `assets/stick/<nome>.png`: traço branco sobre transparente, 1254x1254;
- `sticker/<nome>_sticker.png`: silhueta preta + traço + contorno branco de recorte;
- `qa/<nome>_qa.png`: sobre preto, sticker sobre cinza, a 200 px e simulado no celular;
- `animados/<nome>_<efeito>.webm` (VP9 com alfa) e `.gif` (transparente), 720 px, 30 fps.

Com `--registrar`, a pose entra em `style.json` (o motor passa a aceitá-la no `cues.json`) e no `repertorio.json`. Se a pose nova fuma, adicione `--fumaca x,y` (ponta do cigarro, fração da imagem final) para a fumaça animada do motor.

## 5. Checklist de qualidade (antes de entregar)
- [ ] Saída do `exportar.py` toda `OK`; se aparecer `REVISAR`, ajuste a `largura` no JSON e exporte de novo
- [ ] Na folha `qa/`: rosto sem detalhes, chapéu reconhecível e gesto legível a 200 px, só preto e branco
- [ ] Sticker com recorte limpo: sem buracos na cabeça e contorno contínuo
- [ ] Mesma família de traço das referências (compare lado a lado com `neutral` e `thinking`)
- [ ] Nome `personagem_<pose>_<emocao>_vNN` (minúsculas, hífen); nova versão = `vNN+1`, nunca sobrescrever
- [ ] `poses.md` atualizado com a decisão e o arquivo final de cada pose
