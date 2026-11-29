// ---------- compositor: cenas, câmera, transições, legendas palavra a palavra ----------
// Whip com motion blur e legendas em blocos curtos adaptados de claude-animation-skills (MIT).
const canvas = document.getElementById('c'); canvas.width = W; canvas.height = H;
const out = canvas.getContext('2d');
const buf = document.createElement('canvas'); buf.width = W; buf.height = H; const bctx = buf.getContext('2d');
let TL, CENAS, WORDS, CHUNKS, FPS;

// ---- legendas: blocos de 1-3 palavras (máx. ~14 caracteres), quebra na pontuação ----
function buildChunks(words) {
  const ch = []; let cur = null;
  words.forEach((w, i) => {
    const prev = words[i - 1];
    const brk = !cur || w.enf || (prev && prev.enf) || cur.words.length >= 3 || (cur.text + ' ' + w.w).length > 14 || /[.,?!:;]["”]?$/.test(prev ? prev.w : '');
    if (brk) { cur = { words: [w], text: w.w, s: w.s, e: w.e }; ch.push(cur); } else { cur.words.push(w); cur.text += ' ' + w.w; cur.e = w.e; }
  });
  ch.forEach((c, i) => { const n = ch[i + 1]; c.e = n && n.s - c.e < .6 ? n.s : c.e + .3; });
  return ch;
}
const capText = s => s.toUpperCase().replace(/["“”]/g, '').replace(/[.,;:!?]+$/g, '').replace(/[.,;:]/g, '');

function drawCaption(ctx, t) {
  const c = CHUNKS.find(c => t >= c.s && t < c.e); if (!c) return;
  const cena = cenaAt(t); if (cena && cena.legenda === false) return;
  const enf = c.words.some(w => w.enf);
  const k = clamp((t - c.s) / .14); const sc = (enf ? .6 : .8) + (enf ? .4 : .2) * backOut(k);
  const y = 640;
  const parts = c.words.map(w => capText(w.w)).filter(Boolean);
  const full = parts.join(' ');
  let size = fitSize(ctx, full, enf ? 760 : 820, enf ? 120 : 100);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.translate(540, y); ctx.scale(sc, sc);
  if (enf) {   // palavra de ênfase: caixa branca, texto preto, leve inclinação
    setFont(ctx, size); const w = ctx.measureText(full).width;
    ctx.rotate(-.035); ctx.fillStyle = WHITE; ctx.fillRect(-w / 2 - 34, -size * .72, w + 68, size * 1.44);
    text(ctx, full, 0, 4, size, BLACK);
  } else {      // karaokê: palavra já falada em branco, próximas apagadas
    setFont(ctx, size); const space = ctx.measureText(' ').width;
    const ws = parts.map(p => ctx.measureText(p).width); const total = ws.reduce((a, b) => a + b, 0) + space * (ws.length - 1);
    let x = -total / 2;
    parts.forEach((p, i) => {
      const spoken = t >= c.words[i].s - .03;
      text(ctx, p, x, 0, size, WHITE, 'left', spoken ? 1 : .35); x += ws[i] + space;
    });
  }
  ctx.restore();
}

function cenaIndex(t) { let i = CENAS.findIndex(c => t >= c.start && t < c.end); return i < 0 ? CENAS.length - 1 : i; }
function cenaAt(t) { return CENAS[cenaIndex(t)]; }

// ---- câmera: deriva de mão + modo da cena + "punch" nas palavras de ênfase ----
function camera(cena, t) {
  const lt = t - cena.start, dur = cena.end - cena.start, p = clamp(lt / Math.max(.3, dur));
  const hh = shake(t * .3, 3, 1, 2);
  let z = 1, x = hh[0], y = hh[1], r = 0;
  switch (cena.camera || 'push') {
    case 'push': z = 1 + .06 * ease(p); break;
    case 'pull': z = 1.07 - .06 * ease(p); break;
    case 'pan': z = 1.05; x += lerp(-36, 36, ease(p)); break;
    case 'tremida': { const s = shake(t, 9, 1.4, 5); x += s[0]; y += s[1]; z = 1.03; break; }
    case 'zoom_rosto': z = 1 + .22 * ease(p); y -= 120 * ease(p); break;
    case 'estavel': default: break;
  }
  for (const w of WORDS) {
    if (!w.enf) continue; const d = t - w.s;
    if (d >= 0 && d < .8) { const k = Math.exp(-d * 6); z += .08 * k; const s = shake(d, 14 * k, 3, 9); x += s[0]; y += s[1]; r += .012 * k * Math.sin(d * 25); }
  }
  return { z, x, y, r };
}

function renderCena(ctx, i, t) {
  const cena = CENAS[i], lt = t - cena.start;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.fillStyle = BLACK; ctx.fillRect(0, 0, W, H);
  const cam = camera(cena, t);
  ctx.save();
  ctx.translate(540 + cam.x, 900 + cam.y); ctx.rotate(cam.r); ctx.scale(cam.z, cam.z); ctx.translate(-540, -900);
  // duplo: fantasma espelhado do outro lado
  const duplo = (cena.elementos || []).find(e => e.tipo === 'duplo' && t >= e.t0);
  let lado = cena.lado || 'centro';
  if (duplo) {
    const dl = duplo.lado || 'dir'; lado = dl === 'dir' ? 'esq' : 'dir';
    const k = spring((t - duplo.t0) * 1.5);
    const st = stickState({ ...cena, anim: 'firme' }, lt, t + 1.7);
    drawStick(ctx, duplo.pose || cena.pose, st, { lado: dl, espelhar: !cena.espelhar, alpha: .3 * clamp(k), dx: (1 - k) * (dl === 'dir' ? 200 : -200), t, semFumaca: true });
  }
  if (cena.pose) drawStick(ctx, cena.pose, stickState(cena, lt, t), { lado, espelhar: cena.espelhar, escala: cena.escala, t });
  drawElementos(ctx, cena, t);
  ctx.restore();
}

function blit(src, dx, blur) {
  const n = blur > 2 ? 9 : 1;
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0);
  for (let k = 0; k < n; k++) { const off = n > 1 ? (k / (n - 1) - .5) * blur : 0; out.globalAlpha = 1 / (k + 1); const x = dx + off; out.drawImage(src, x, 0); if (x > 0) out.drawImage(src, x - W, 0); if (x < 0) out.drawImage(src, x + W, 0); }
  out.restore();
}

function renderFrame(f) {
  const t = f / FPS; const i = cenaIndex(t); const cena = CENAS[i], lt = t - cena.start;
  const next = CENAS[i + 1];
  const WT = .18;
  out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = 1; out.fillStyle = BLACK; out.fillRect(0, 0, W, H);
  let dx = 0, blur = 0;
  if (next && (next.transicao || 'corte') === 'whip' && t > cena.end - WT) { const p = easeIn((t - (cena.end - WT)) / WT); dx = -p * 420; blur = p * 260; }
  const tr = cena.transicao || 'corte';
  if (i > 0 && tr === 'whip' && lt < WT) { const p = 1 - easeOut(lt / WT); dx = p * 420; blur = p * 260; }
  renderCena(bctx, i, t);
  if (tr === 'glitch' && lt < .24) {        // fatias horizontais deslocadas
    const R = rng(Math.floor(lt * 60) + 3); const bands = 14;
    for (let b = 0; b < bands; b++) { const y0 = b * H / bands; const off = (R() - .5) * 160 * (1 - lt / .24); out.drawImage(buf, 0, y0, W, H / bands, off, y0, W, H / bands); }
  } else if (tr === 'zoom' && lt < .25) {   // punch-in: entra ampliado
    const z = lerp(1.3, 1, easeOut(lt / .25)); out.save(); out.translate(540, 900); out.scale(z, z); out.translate(-540, -900); out.drawImage(buf, 0, 0); out.restore();
  } else blit(buf, dx, blur);
  if (tr === 'flash' && lt < .2) { out.save(); out.globalAlpha = .85 * (1 - lt / .2); out.fillStyle = WHITE; out.fillRect(0, 0, W, H); out.restore(); }
  drawCaption(out, t);
}

window.grab = (q = .95) => canvas.toDataURL('image/jpeg', q);
window.renderFrame = renderFrame;
(async () => {
  const qs = new URLSearchParams(location.search);
  TL = await (await fetch('/' + qs.get('tl'))).json();
  FPS = TL.fps; WORDS = TL.words; CENAS = TL.cenas; CHUNKS = buildChunks(WORDS);
  Object.assign(SMOKE_AT, TL.fumaca || {});   // poses novas que fumam (assets/stick/repertorio.json)
  await document.fonts.load(`700 40px ${FONT}`);
  await loadPoses('/' + TL.pose_dir, TL.poses);
  window.TOTAL_FRAMES = Math.round(TL.dur * FPS);
  window.READY = true;
})().catch(e => { window.READY_ERR = String(e); console.error(e); });
