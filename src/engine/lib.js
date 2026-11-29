// ---------- utilitários de animação (easing, keyframes, ruído determinístico, texto) ----------
// Easing/keyframes adaptados de claude-animation-skills (MIT, Artem Novitckii).
const W = 1080, H = 1920;
const WHITE = '#FFFFFF', BLACK = '#000000', GRAY = '#B3B3B3';
const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const inv = (a, b, v) => clamp((v - a) / (b - a));
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const easeIn = t => Math.pow(clamp(t), 3);
const backOut = t => { t = clamp(t); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const elastic = t => { t = clamp(t); return t === 0 ? 0 : t === 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t * 10 - .75) * TAU / 3) + 1; };
// mola amortecida: 0 -> 1 com overshoot
const spring = (t, k = 9, d = 5) => t <= 0 ? 0 : 1 - Math.exp(-d * t) * Math.cos(k * t);

function kf(t, keys, fn = ease) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i], [t1, v1] = keys[i + 1];
    if (t <= t1) { const e = (keys[i + 1][2] || fn)(inv(t0, t1, t)); return lerp(v0, v1, e); }
  }
  return keys[keys.length - 1][1];
}
function rng(seed) { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return ((s >>> 0) % 100000) / 100000; }; }
function shake(t, amp, freq = 1, seed = 0) {
  return [amp * (Math.sin(t * 13.1 * freq + seed) * .6 + Math.sin(t * 7.3 * freq + 1.3 + seed) * .4),
          amp * (Math.sin(t * 11.7 * freq + 2.1 + seed) * .6 + Math.sin(t * 5.9 * freq + .4 + seed) * .4)];
}

const FONT = 'Montserrat';
function setFont(ctx, size) { ctx.font = `700 ${size}px ${FONT}`; }
// tamanho máximo que cabe na largura
function fitSize(ctx, str, maxW, size) {
  setFont(ctx, size); const w = ctx.measureText(str).width;
  return w > maxW ? Math.floor(size * maxW / w) : size;
}
function text(ctx, str, x, y, size, fill = WHITE, align = 'center', alpha = 1) {
  ctx.save(); setFont(ctx, size); ctx.textAlign = align; ctx.textBaseline = 'middle';
  ctx.globalAlpha *= alpha; ctx.fillStyle = fill; ctx.fillText(str, x, y); ctx.restore();
}
function line(ctx, x1, y1, x2, y2, lw = 3, col = WHITE, alpha = 1) {
  ctx.save(); ctx.globalAlpha *= alpha; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
  ctx.lineWidth = lw; ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.stroke(); ctx.restore();
}
// desenha uma polilinha só até a fração p do comprimento (traço "se desenhando")
function partialPath(ctx, pts, p, lw = 3, col = WHITE, alpha = 1) {
  if (p <= 0 || pts.length < 2) return;
  const seg = []; let total = 0;
  for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); total += d; }
  let left = total * clamp(p);
  ctx.save(); ctx.globalAlpha *= alpha; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length && left > 0; i++) {
    const k = Math.min(1, left / seg[i - 1]);
    ctx.lineTo(lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)); left -= seg[i - 1];
  }
  ctx.lineWidth = lw; ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); ctx.restore();
}
