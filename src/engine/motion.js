// ---------- biblioteca de motion graphics (branco sobre preto, traço fino) ----------
// Cada elemento recebe (ctx, e, lt, t): e = parâmetros do cues.json; lt = segundos desde que
// o elemento apareceu (e.t0, resolvido pelo make_video.py). Zona padrão: topo (y 240-560),
// acima da legenda (y ~640) e do chapéu do boneco (y ~760). Área segura TikTok: x 80-940.
// Inspirações: templates dan-koe / minimalistic-graphics / graph de claude-animation-skills (MIT).
const TOP0 = 250, TOP1 = 560;

const ELEMENTOS = {
  // rótulo cinza datilografado
  rotulo(ctx, e, lt) {
    const n = Math.floor(lt / .035); const s = (e.texto || '').slice(0, n);
    const sz = fitSize(ctx, e.texto || '', 820, e.tamanho || 54);
    text(ctx, s, 540, e.y || 330, sz, e.cor === 'branco' ? WHITE : GRAY);
  },

  // duas colunas: ESQ x DIR com divisória; dir aparece em e.dir_em
  comparativo(ctx, e, lt) {
    const div = easeOut(lt / .35);
    line(ctx, 540, 405 - 150 * div, 540, 405 + 150 * div, 3, GRAY);
    const col = (x, tit, sub, k) => {
      if (k <= 0) return;
      const yo = (1 - backOut(clamp(k))) * 30;
      text(ctx, tit, x, 330 + yo, fitSize(ctx, tit, 380, 46), GRAY, 'center', clamp(k * 3));
      text(ctx, sub, x, 440 + yo, fitSize(ctx, sub, 400, 86), WHITE, 'center', clamp(k * 3));
    };
    col(300, e.esq || '', e.esq_sub || '', lt / .3);
    col(780, e.dir || '', e.dir_sub || '', (lt - (e.dir_em ?? .6)) / .3);
  },

  // texto grande riscado por uma linha que se desenha
  riscar(ctx, e, lt) {
    const tr = e.risco_em ?? .6; const k = easeOut((lt - tr) / .25);
    const sz = fitSize(ctx, e.texto, 820, 120); setFont(ctx, sz);
    const w = ctx.measureText(e.texto).width; const y = e.y || 420;
    const pop = .85 + .15 * backOut(lt / .2);
    ctx.save(); ctx.translate(540, y); ctx.scale(pop, pop);
    text(ctx, e.texto, 0, 0, sz, k > 0 ? GRAY : WHITE);
    if (k > 0) partialPath(ctx, [[-w / 2 - 30, 14], [w / 2 + 30, -14]], k, 12, WHITE);
    ctx.restore();
  },

  // relógio de traço fino; ponteiro anda em saltos de 1 s (tique)
  relogio(ctx, e, lt) {
    const x = e.x || 540, y = e.y || 400, r = e.r || 120, k = easeOut(lt / .4);
    ctx.save(); ctx.globalAlpha = clamp(lt / .2);
    ctx.beginPath(); ctx.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + TAU * k); ctx.lineWidth = 4; ctx.strokeStyle = WHITE; ctx.stroke();
    for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; line(ctx, x + Math.cos(a) * r * .82, y + Math.sin(a) * r * .82, x + Math.cos(a) * r * .92, y + Math.sin(a) * r * .92, 3, GRAY, k); }
    const sec = Math.floor(lt) + backOut(clamp((lt % 1) / .12));
    const a = -Math.PI / 2 + sec * TAU / 12 * (e.velocidade || 1);
    line(ctx, x, y, x + Math.cos(a) * r * .72, y + Math.sin(a) * r * .72, 5, WHITE);
    const a2 = -Math.PI / 2 + lt * .25;
    line(ctx, x, y, x + Math.cos(a2) * r * .45, y + Math.sin(a2) * r * .45, 7, WHITE);
    ctx.beginPath(); ctx.arc(x, y, 8, 0, TAU); ctx.fillStyle = WHITE; ctx.fill();
    ctx.restore();
  },

  // árvore que se divide em dois a cada nível; pontas acendem (estilo dan-koe)
  arvore(ctx, e, lt) {
    const depth = e.niveis || 7, dur = e.duracao || 2.2, R = rng(e.seed || 5);
    const lvl = lt / dur * depth;
    const grow = (x, y, ang, len, d) => {
      const k = clamp(lvl - (depth - d)); if (k <= 0) return;
      const x2 = x + Math.cos(ang) * len * k, y2 = y + Math.sin(ang) * len * k;
      line(ctx, x, y, x2, y2, Math.max(1.2, d * .5), WHITE, .85);
      if (d > 1 && k >= 1) {
        const sp = .32 + R() * .18;
        grow(x2, y2, ang - sp, len * .74, d - 1); grow(x2, y2, ang + sp, len * .74, d - 1);
      } else if (d === 1 && k >= 1) {
        ctx.beginPath(); ctx.arc(x2, y2, 3 + 2 * Math.sin(lt * 6 + x2), 0, TAU); ctx.fillStyle = WHITE; ctx.fill();
      }
    };
    grow(540, TOP1, -Math.PI / 2, 95, depth);
  },

  // gráfico que sobe (curva exponencial) com contador na ponta
  grafico(ctx, e, lt) {
    const x0 = 170, x1 = 900, y0 = TOP1, y1 = TOP0 + 20, dur = e.duracao || 2.5;
    const ax = easeOut(lt / .3);
    line(ctx, x0, y0, x0 + (x1 - x0) * ax, y0, 3, GRAY); line(ctx, x0, y0, x0, y0 - (y0 - y1) * ax, 3, GRAY);
    const p = ease(clamp((lt - .2) / dur)); const pts = [];
    for (let i = 0; i <= 60; i++) { const u = i / 60; pts.push([x0 + u * (x1 - x0), y0 - (Math.pow(u, 2.6)) * (y0 - y1)]); }
    partialPath(ctx, pts, p, 6, WHITE);
    if (p > 0) {
      const u = p, tx = x0 + u * (x1 - x0), ty = y0 - Math.pow(u, 2.6) * (y0 - y1);
      ctx.beginPath(); ctx.arc(tx, ty, 10, 0, TAU); ctx.fillStyle = WHITE; ctx.fill();
      const v = Math.round((e.de || 0) + ((e.ate || 100) - (e.de || 0)) * p);
      text(ctx, `${e.prefixo || ''}${v.toLocaleString('pt-BR')}${e.sufixo || ''}`, Math.min(tx, 760), ty - 50, 58, WHITE);
    }
    if (e.rotulo) text(ctx, e.rotulo, x0, y0 + 40, 38, GRAY, 'left', ax);
  },

  // número grande contando
  contador(ctx, e, lt) {
    const dur = e.duracao || 1.4, p = easeOut(lt / dur);
    const v = Math.round((e.de || 0) + ((e.ate || 10) - (e.de || 0)) * p);
    const pop = 1 + .08 * Math.exp(-Math.max(0, lt - dur) * 8) * (lt > dur ? 1 : 0);
    if (e.rotulo) text(ctx, e.rotulo, 540, 300, fitSize(ctx, e.rotulo, 800, 44), GRAY);
    ctx.save(); ctx.translate(540, 440); ctx.scale(pop, pop);
    const num = e.milhar === false ? String(v) : v.toLocaleString('pt-BR');  // milhar:false para anos (1948)
    text(ctx, `${e.prefixo || ''}${num}${e.sufixo || ''}`, 0, 0, 150, WHITE); ctx.restore();
  },

  // degraus que sobem com um ponto pulando (minimalistic-graphics)
  degraus(ctx, e, lt) {
    const n = e.n || 5, sw = 120, sh = 50, x0 = 540 - n * sw / 2, yb = TOP1;
    for (let i = 0; i < n; i++) {
      const k = easeOut((lt - i * .12) / .3); if (k <= 0) continue;
      const x = x0 + i * sw, h = sh * (i + 1) * k;
      ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 3; ctx.strokeRect(x + 6, yb - h, sw - 12, h); ctx.restore();
    }
    const hop = (lt - .5) / .35; if (hop < 0) return;
    const i = Math.min(n - 1, Math.floor(hop)), f = Math.min(1, hop - i);
    const xa = x0 + (i - (f < 1 ? 1 : 0)) * sw + sw / 2, xb = x0 + i * sw + sw / 2;
    const x = i === 0 && hop < 1 ? xb : lerp(xa, xb, f);
    const y = yb - sh * (i + 1) - 18 - Math.sin(f * Math.PI) * 60;
    ctx.beginPath(); ctx.arc(x, y, 14, 0, TAU); ctx.fillStyle = WHITE; ctx.fill();
  },

  // seta que se desenha
  seta(ctx, e, lt) {
    const [ax, ay] = e.de || [200, 420], [bx, by] = e.para || [820, 420], k = easeOut(lt / .35);
    const ex = lerp(ax, bx, k), ey = lerp(ay, by, k);
    line(ctx, ax, ay, ex, ey, 6, WHITE);
    if (k > .05) {
      const a = Math.atan2(by - ay, bx - ax);
      ctx.save(); ctx.translate(ex, ey); ctx.rotate(a); ctx.beginPath(); ctx.moveTo(10, 0); ctx.lineTo(-24, -18); ctx.lineTo(-24, 18); ctx.closePath(); ctx.fillStyle = WHITE; ctx.fill(); ctx.restore();
    }
    if (e.rotulo) text(ctx, e.rotulo, (ax + bx) / 2, Math.min(ay, by) - 50, 44, GRAY, 'center', k);
  },

  // cantoneiras que enquadram a legenda
  quadro(ctx, e, lt) {
    const k = easeOut(lt / .3), x0 = 110, x1 = 970, y0 = 560, y1 = 720, c = 50 * k;
    const g = (x, y, dx, dy) => { line(ctx, x, y, x + dx * c, y, 5); line(ctx, x, y, x, y + dy * c, 5); };
    g(x0, y0, 1, 1); g(x1, y0, -1, 1); g(x0, y1, 1, -1); g(x1, y1, -1, -1);
  },

  // linhas de velocidade radiais (impacto)
  linhas(ctx, e, lt) {
    const R = rng(7), cx = e.x || 540, cy = e.y || 1000, k = lt / .45; if (k > 1) return;
    for (let i = 0; i < 26; i++) {
      const a = R() * TAU, r0 = 380 + R() * 140 + k * 220, len = (90 + R() * 160) * (1 - k);
      line(ctx, cx + Math.cos(a) * r0, cy + Math.sin(a) * r0, cx + Math.cos(a) * (r0 + len), cy + Math.sin(a) * (r0 + len), 4, WHITE, 1 - k);
    }
  },

  // anéis de pulso a partir do boneco
  pulso(ctx, e, lt) {
    const cx = e.x || 540, cy = e.y || 1000;
    for (let i = 0; i < 3; i++) {
      const k = (lt - i * .18) / .9; if (k <= 0 || k >= 1) continue;
      ctx.save(); ctx.globalAlpha = 1 - k; ctx.beginPath(); ctx.arc(cx, cy, 120 + easeOut(k) * 520, 0, TAU);
      ctx.lineWidth = 4; ctx.strokeStyle = WHITE; ctx.stroke(); ctx.restore();
    }
  },

  // folha de calendário que vira repetidamente com o mesmo texto ("AMANHÃ")
  calendario(ctx, e, lt) {
    const x = 540, y = 400, w = 300, h = 260, per = e.periodo || .55, n = e.vezes || 99;
    const flips = Math.min(n, Math.floor(lt / per)); const f = Math.min(n, lt / per) - flips;
    const draw = (sy, alpha) => {
      ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y - h / 2); ctx.scale(1, sy);
      ctx.strokeStyle = WHITE; ctx.lineWidth = 4; ctx.strokeRect(-w / 2, 0, w, h);
      ctx.fillStyle = WHITE; ctx.fillRect(-w / 2, 0, w, 56);
      text(ctx, e.cabecalho || 'DIA', 0, 28, 30, BLACK);
      text(ctx, e.texto || 'AMANHÃ', 0, h * .6, fitSize(ctx, e.texto || 'AMANHÃ', w - 40, 64), WHITE);
      ctx.restore();
    };
    const pop = backOut(clamp(lt / .25));
    ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop); ctx.translate(-x, -y);
    draw(1, 1);
    if (flips < n && f > .55) draw(1 - (f - .55) / .45, 1 - (f - .55) / .45);
    ctx.restore();
    if (e.rotulo) text(ctx, e.rotulo, x + w / 2 + 30, y + h / 2 - 20, 40, GRAY, 'left');
  },

  // assinatura sendo feita numa linha (assinar dívidas)
  assinatura(ctx, e, lt) {
    const y = 470, x0 = 180, x1 = 900, k = easeOut(lt / .3);
    line(ctx, x0, y, x0 + (x1 - x0) * k, y, 3, GRAY);
    // cursiva: laços (r*w > avanço) com altura variando
    const pts = [], L = 560, wv = 46, r = 26;
    for (let i = 0; i <= 240; i++) { const u = i / 240; const amp = 1 - .5 * Math.abs(Math.sin(u * 5.3));
      pts.push([x0 + 60 + u * L + r * Math.sin(u * wv), y - 38 - r * 1.4 * amp * Math.cos(u * wv) - 10 * Math.sin(u * 3)]); }
    partialPath(ctx, pts, (lt - .25) / (e.duracao || 1.0), 5, WHITE);
    text(ctx, 'X', x0 + 10, y - 30, 44, WHITE, 'left', k);
    if (e.rotulo) text(ctx, e.rotulo, (x0 + x1) / 2, y + 46, fitSize(ctx, e.rotulo, 720, 38), GRAY, 'center', k);
  },

  // barra que enche (ex.: dívida acumulando)
  barra(ctx, e, lt) {
    const x0 = 170, x1 = 910, y = e.y || 440, k = easeOut(lt / .3), p = ease(clamp((lt - .2) / (e.duracao || 1.6))) * (e.ate ?? 1);
    ctx.save(); ctx.globalAlpha = k; ctx.strokeStyle = WHITE; ctx.lineWidth = 4; ctx.strokeRect(x0, y - 30, x1 - x0, 60);
    ctx.fillStyle = WHITE; ctx.fillRect(x0 + 8, y - 22, (x1 - x0 - 16) * p, 44); ctx.restore();
    if (e.rotulo) text(ctx, e.rotulo, x0, y - 74, 42, GRAY, 'left', k);
    if (e.valor) text(ctx, e.valor, x1, y - 74, 42, WHITE, 'right', k);
  },

  // ---- interação (CTAs do roteiro) ----
  // seta que quica apontando para a coluna de botões do TikTok (curtir ~1150, comentar ~1290,
  // salvar ~1420, compartilhar ~1550 em 1080x1920; ajuste com y_icone)
  _setaBotao(ctx, y, lt) {
    const b = Math.sin(lt * 9) * 14, a = clamp((lt - .25) / .2);
    ctx.save(); ctx.globalAlpha *= a; ctx.translate(860 + b, y);
    ctx.beginPath(); ctx.moveTo(40, 0); ctx.lineTo(0, -26); ctx.lineTo(0, -10); ctx.lineTo(-46, -10); ctx.lineTo(-46, 10); ctx.lineTo(0, 10); ctx.lineTo(0, 26); ctx.closePath();
    ctx.fillStyle = WHITE; ctx.fill(); ctx.restore();
  },
  _card(ctx, lt, rotulo, chave, icone) {
    const k = backOut(clamp(lt / .3)), pul = 1 + .04 * Math.sin(lt * 6) * clamp(lt - .3);
    ctx.save(); ctx.translate(540, 400); ctx.scale(k * pul, k * pul);
    if (icone) icone(ctx);
    text(ctx, rotulo, 0, -40, fitSize(ctx, rotulo, 760, 46), GRAY);
    if (chave) {
      const sz = fitSize(ctx, chave, 640, 104); setFont(ctx, sz); const w = ctx.measureText(chave).width;
      ctx.fillStyle = WHITE; ctx.fillRect(-w / 2 - 30, 20, w + 60, sz * 1.3); text(ctx, chave, 0, 22 + sz * .65, sz, BLACK);
    }
    ctx.restore();
  },
  _balao(ctx) {   // ícone de comentário (balão) em traço
    ctx.save(); ctx.translate(0, -120); ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.ellipse(0, 0, 50, 38, 0, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-18, 32); ctx.lineTo(-34, 56); ctx.lineTo(4, 37); ctx.stroke();
    for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.arc(i * 18, 0, 5, 0, TAU); ctx.fillStyle = WHITE; ctx.fill(); }
    ctx.restore();
  },
  // "COMENTA <PALAVRA>": cartão + seta para o botão de comentários
  cta_comentario(ctx, e, lt) {
    ELEMENTOS._card(ctx, lt, e.rotulo || 'COMENTA', e.palavra_chave || 'FRIO', ELEMENTOS._balao);
    ELEMENTOS._setaBotao(ctx, e.y_icone || 1290, lt);
  },
  // "COMENTA <PALAVRA> PARA A PARTE 2"
  cta_parte2(ctx, e, lt) {
    ELEMENTOS._card(ctx, lt, e.rotulo || 'COMENTA PARA A PARTE 2', e.palavra_chave || 'PARTE 2', ELEMENTOS._balao);
    ELEMENTOS._setaBotao(ctx, e.y_icone || 1290, lt);
  },
  // compartilhar: seta curva saindo + "MANDA PRA ..."
  cta_compartilhar(ctx, e, lt) {
    ELEMENTOS._card(ctx, lt, e.rotulo || 'MANDA PRA', e.texto || 'QUEM PRECISA OUVIR', c => {
      c.save(); c.translate(0, -125); c.strokeStyle = WHITE; c.lineWidth = 7; c.lineCap = 'round'; c.lineJoin = 'round';
      c.beginPath(); c.moveTo(-44, 30); c.quadraticCurveTo(-40, -18, 22, -18); c.stroke();
      c.beginPath(); c.moveTo(6, -44); c.lineTo(40, -18); c.lineTo(6, 8); c.stroke(); c.restore();
    });
    ELEMENTOS._setaBotao(ctx, e.y_icone || 1550, lt);
  },
  // salvar: marcador (bookmark) que se preenche
  cta_salvar(ctx, e, lt) {
    const f = clamp((lt - .4) / .3);
    ELEMENTOS._card(ctx, lt, e.rotulo || 'SALVA', e.texto || 'PRA OUVIR AMANHÃ', c => {
      c.save(); c.translate(0, -125); c.beginPath(); c.moveTo(-30, -44); c.lineTo(30, -44); c.lineTo(30, 44); c.lineTo(0, 22); c.lineTo(-30, 44); c.closePath();
      c.lineWidth = 6; c.strokeStyle = WHITE; c.lineJoin = 'round'; c.stroke(); c.save(); c.clip(); c.fillStyle = WHITE; c.fillRect(-32, 46 - 92 * f, 64, 92 * f); c.restore(); c.restore();
    });
    ELEMENTOS._setaBotao(ctx, e.y_icone || 1420, lt);
  },
  // marcador da lista numerada: "01 /03" + pontos de progresso + nome do mecanismo
  lista(ctx, e, lt) {
    const n = e.n || 1, tot = e.total || 3, k = easeOut(lt / .35);
    const num = String(n).padStart(2, '0');
    ctx.save(); ctx.globalAlpha *= clamp(lt / .15);
    text(ctx, num, 120 - (1 - k) * 60, 330, 150, WHITE, 'left');
    setFont(ctx, 150); const w = ctx.measureText(num).width;
    text(ctx, '/' + String(tot).padStart(2, '0'), 130 + w, 360, 56, GRAY, 'left');
    for (let i = 0; i < tot; i++) { ctx.beginPath(); ctx.arc(140 + i * 40, 440, 10, 0, TAU); i < n ? (ctx.fillStyle = WHITE, ctx.fill()) : (ctx.lineWidth = 3, ctx.strokeStyle = GRAY, ctx.stroke()); }
    if (e.titulo) text(ctx, e.titulo, 120, 510, fitSize(ctx, e.titulo, 800, 50), WHITE, 'left', clamp((lt - .2) / .3));
    ctx.restore();
  },

  // duplo: o boneco "fantasma" é desenhado pelo main.js; aqui só o rótulo sobre ele
  duplo(ctx, e, lt) {
    if (e.rotulo) text(ctx, e.rotulo, e.lado === 'esq' ? 310 : 730, 790, 38, GRAY, 'center', clamp((lt - .2) / .3));
  },
};

function drawElementos(ctx, cena, t) {
  for (const e of cena.elementos || []) {
    const lt = t - e.t0; if (lt < 0) continue;
    if (e.ate_t != null && t > e.ate_t) continue;
    const fn = ELEMENTOS[e.tipo]; if (fn) { ctx.save(); fn(ctx, e, lt, t); ctx.restore(); }
  }
}
