// Seu círculo te prefere pequeno (Disciplina Fria): pure function of time. window.seek(t) paints frame t.
// The clock is the VO: every shot and element is keyed to a word of words.json (index w), as the
// project's sync-audio-cues rule asks. HITS are converted to beats of the bed's grid for sfx.mjs.
import * as M from './lib/motion.js';

const { W, H, E, clamp, lerp, prog, spring, SPRING, wobble, font, layout, text, fill, rrect, noise1 } = M;

const WORDS = await fetch('words.json').then((r) => r.json());
const T = (i) => WORDS[i].s;
const TE = (i) => WORDS[i].e;
const GRID_P = 0.714288, GRID_O = 0.00139;           // beats.json (bed only)
const B = (t) => (t - GRID_O) / GRID_P;
const sp = (t, t0, cfg = SPRING.snappy) => spring(t - t0, cfg);

// Brand (assets/brand/style.json): pure black, pure white, #B3B3B3 secondary, Montserrat Bold only.
const C = { bg: '#000000', ink: '#FFFFFF', grey: '#B3B3B3' };
const FAM = 'Display';
const fnt = (s) => font(s, 700, FAM);
const SAFE_X = 80, SAFE_R = 940;                      // style.json safe_area_tiktok

// Character: busto 1028 px wide (guide: ~940 or more), head in the lower half under the captions.
const FIG_W = 1028, FIG_TOP = 900;
const HEAD = { x: W / 2, y: FIG_TOP + 0.27 * FIG_W };
const POSES = {
  pointing: 'assets/stick/pointing.png', calm: 'assets/stick/calm.png', neutral: 'assets/stick/neutral.png',
  thinking: 'assets/stick/thinking.png', impact: 'assets/stick/impact.png', transition: 'assets/stick/transition.png',
  cig: 'assets/stick/personagem_perfil-cigarro_frieza_v01.png',
};
let IMGS = {};

// ------------------------------------------------------------------ primitives
function pose(ctx, name, { s = 1, cx = HEAD.x, cy = HEAD.y, mirror = false, alpha = 1, dy = 0, clip = null } = {}) {
  const img = IMGS[name];
  if (!img || alpha <= 0) return;
  const k = FIG_W / 1254;
  const w = img.width * k, h = img.height * k;
  ctx.save();
  if (clip) { ctx.beginPath(); ctx.arc(clip.x, clip.y, clip.r, 0, M.TAU); ctx.clip(); }
  ctx.globalCompositeOperation = 'lighter';
  ctx.globalAlpha = alpha;
  ctx.translate(cx, cy); ctx.scale(s * (mirror ? -1 : 1), s);
  ctx.drawImage(img, -w / 2, FIG_TOP - HEAD.y + dy, w, h);
  ctx.restore();
}

// A brush ring: tapered, open where the light "bursts" (guia: contorno aberto).
function ring(ctx, x, y, r, { sweep = 1, width = 12, start = -Math.PI * 0.62, alpha = 1, gap = 0 } = {}) {
  if (sweep <= 0 || r <= 0) return;
  const n = 90, total = M.TAU * (1 - gap) * sweep;
  ctx.save(); ctx.strokeStyle = C.ink; ctx.lineCap = 'round'; ctx.globalAlpha = alpha;
  for (let i = 0; i < n; i++) {
    const f0 = i / n, f1 = (i + 1) / n;
    const a0 = start + total * f0, a1 = start + total * f1;
    const taper = Math.sin(Math.PI * Math.min(1, (f0 + f1) / 2)) ** 0.6;
    ctx.lineWidth = width * (0.25 + 0.75 * taper);
    const rr = r * (1 + 0.012 * noise1(f0 * 9, 4));
    ctx.beginPath(); ctx.arc(x, y, rr, a0, a1 + 0.004); ctx.stroke();
  }
  ctx.restore();
}

function boxWord(ctx, str, cx, y, size, { pad = 0.22, scale = 1, rot = 0, alpha = 1 } = {}) {
  const L = layout(ctx, str, fnt(size), 0);
  const w = L.width + size * pad * 2, h = size * 1.18;
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(cx, y - size * 0.36); ctx.rotate(rot); ctx.scale(scale, scale);
  ctx.fillStyle = C.ink; ctx.fillRect(-w / 2, -h / 2, w, h);
  text(ctx, str, 0, size * 0.36, fnt(size), C.bg, 'center');
  ctx.restore();
  return w;
}

// Upper-left block that rises out of a mask line, glyph by glyph.
function riseText(ctx, str, x, y, size, t, t0, color = C.ink, align = 'left', stagger = 0.018) {
  const f = fnt(size), L = layout(ctx, str, f, 0);
  const ox = align === 'center' ? x - L.width / 2 : x;
  ctx.save(); ctx.beginPath(); ctx.rect(0, y - size * 1.1, W, size * 1.35); ctx.clip();
  L.glyphs.forEach((g, j) => {
    const k = sp(t, t0 + j * stagger, SPRING.snappy);
    if (k <= 0) return;
    M.glyph(ctx, g.ch, ox + g.cx, y + (1 - k) * size * 1.2, f, color);
  });
  ctx.restore();
  return L.width;
}

// ------------------------------------------------------------------ overlays
function listHeader(ctx, t, t0, n, title, sub) {
  const x = SAFE_X, y = 360;
  const k = sp(t, t0, SPRING.bouncy);
  if (k <= 0) return;
  ctx.save();
  ctx.translate(0, (1 - k) * 40);
  const w = riseText(ctx, `0${n}`, x, y, 132, t, t0, C.ink, 'left', 0.05);
  text(ctx, '/03', x + w + 12, y, fnt(44), C.grey);
  for (let i = 0; i < 3; i++) {
    const on = i < n;
    const kk = sp(t, t0 + 0.12 + i * 0.06, SPRING.bouncy);
    ctx.beginPath(); ctx.arc(x + 12 + i * 34, y + 44, 9 * kk, 0, M.TAU);
    if (on) { ctx.fillStyle = C.ink; ctx.fill(); } else { ctx.strokeStyle = C.grey; ctx.lineWidth = 3; ctx.stroke(); }
  }
  riseText(ctx, title, x, y + 124, 60, t, t0 + 0.25);
  if (sub) riseText(ctx, sub, x, y + 186, 46, t, t0 + 0.4, C.grey);
  ctx.restore();
}

function quoteCard(ctx, t, t0, lines, { cx = W / 2, cy = 470, side = -1, rot = -0.03, size = 64, out = 1e9 } = {}) {
  const k = sp(t, t0, SPRING.bouncy);
  if (k <= 0) return;
  const ko = E.inQuad(prog(t, out, out + 0.18));
  const f = fnt(size);
  const ws = lines.map((l) => layout(ctx, l, f, 0).width);
  const w = Math.max(...ws) + size * 1.4, h = lines.length * size * 1.22 + size * 0.9;
  if (ko >= 1) return;
  ctx.save();
  ctx.translate(cx + side * (1 - k) * 700, cy - ko * 60);
  ctx.globalAlpha = 1 - ko;
  ctx.rotate(rot * (1 + 2 * (1 - k)));
  ctx.scale(1 - 0.3 * ko, 1 - 0.3 * ko);
  rrect(ctx, -w / 2, -h / 2, w, h, 26);
  ctx.fillStyle = C.bg; ctx.fill();
  ctx.lineWidth = 7; ctx.strokeStyle = C.ink; ctx.stroke();
  // speech tail toward the character
  ctx.beginPath(); ctx.moveTo(-side * w * 0.18, h / 2 - 3); ctx.lineTo(-side * w * 0.05, h / 2 + 46); ctx.lineTo(-side * w * 0.02, h / 2 - 3);
  ctx.fillStyle = C.bg; ctx.fill(); ctx.stroke();
  lines.forEach((l, i) => text(ctx, l, 0, -h / 2 + size * 0.45 + (i + 1) * size * 1.1, f, C.ink, 'center'));
  ctx.restore();
}

function commentCard(ctx, t, t0, kw, { y = 390, tag = null, tagT = Infinity } = {}) {
  const k = sp(t, t0, SPRING.bouncy);
  if (k <= 0) return;
  const w = 860, h = 250, x = (W - w) / 2;
  ctx.save();
  ctx.translate(0, (1 - k) * 260); ctx.globalAlpha = clamp(k * 1.6);
  rrect(ctx, x, y - h / 2, w, h, 34); ctx.lineWidth = 7; ctx.strokeStyle = C.ink; ctx.stroke();
  // bubble tail
  ctx.beginPath(); ctx.moveTo(x + 110, y + h / 2); ctx.lineTo(x + 90, y + h / 2 + 56); ctx.lineTo(x + 170, y + h / 2); ctx.fillStyle = C.bg; ctx.fill();
  ctx.beginPath(); ctx.moveTo(x + 110, y + h / 2 + 2); ctx.lineTo(x + 90, y + h / 2 + 56); ctx.lineTo(x + 170, y + h / 2 + 2); ctx.stroke();
  text(ctx, 'COMENTA', x + 56, y - 32, fnt(50), C.grey);
  const kk = sp(t, t0 + 0.35, SPRING.bouncy);
  if (kk > 0) {
    const L = layout(ctx, kw, fnt(104), 0);
    boxWord(ctx, kw, x + 56 + (L.width + 46) / 2, y + 92, 104, { scale: 0.6 + 0.4 * kk, rot: -0.025 * kk });
  }
  ctx.restore();
  if (tag) {
    const kt = sp(t, tagT, SPRING.bouncy);
    if (kt > 0) boxWord(ctx, tag, W - 230, y - h / 2 - 20, 48, { scale: kt, rot: 0.06 });
  }
}

// ------------------------------------------------------------------ shots
// w: first word; in: cut | punch | whip. fx(ctx, t, S) draws the shot's own elements.
const SH = [
  { w: 0, pose: 'pointing', in: 'cut', fx: hookRing },
  { w: 6, pose: 'cig', in: 'punch', fx: shrink },
  { w: 9, pose: 'neutral', in: 'whip', fx: tags },
  { w: 25, pose: 'impact', in: 'punch', fx: punishRing },
  { w: 33, pose: 'thinking', in: 'whip', fx: (c, t) => commentCard(c, t, T(33) + 0.1, 'CÍRCULO') },
  { w: 40, pose: 'thinking', mirror: true, in: 'cut', fx: threeArcs },
  { w: 43, pose: 'calm', in: 'whip', fx: item1 },
  { w: 54, pose: 'impact', in: 'punch', mirror: true, fx: price },
  { w: 59, pose: 'neutral', mirror: true, in: 'cut', fx: hide },
  { w: 66, pose: 'thinking', in: 'whip', fx: item2 },
  { w: 78, pose: 'calm', in: 'punch', fx: betrayal },
  { w: 82, pose: 'neutral', in: 'cut', fx: balance },
  { w: 89, pose: 'pointing', in: 'whip', fx: share },
  { w: 98, pose: 'transition', in: 'punch', fx: (c, t) => listHeader(c, t, T(98) + 0.05, 3, 'O ESPELHO', 'O MAIS PESADO') },
  { w: 102, pose: null, in: 'whip', fx: mirrorShot },
  { w: 111, pose: 'calm', in: 'cut', fx: (c, t) => quoteCard(c, t, T(111), ['"VOCÊ MUDOU"'], { cy: 560, size: 84, side: 1, rot: 0.03, out: TE(112) + 0.25 }) },
  { w: 116, pose: 'pointing', in: 'punch', fx: accusation },
  { w: 118, pose: 'transition', in: 'cut', fx: closeAgain },
  { w: 124, pose: 'impact', in: 'punch', push: 1.22, fx: null },
  { w: 127, pose: 'neutral', in: 'whip', fx: rows },
  { w: 140, pose: 'cig', in: 'cut', fx: breakRing },
  { w: 147, pose: 'pointing', in: 'whip', push: 1.14, fx: (c, t) => commentCard(c, t, T(147) + 0.1, 'FILTRO', { tag: 'PARTE 2', tagT: T(160) }) },
  { w: 162, pose: 'cig', in: 'punch', fx: endRing },
];
const START = SH.map((s, i) => (i === 0 ? -1 : T(s.w) - 0.04));
const END_T = 70.5;

// figure-space transform per shot: camera push in log space + punch-in on entry
function cam(i, t) {
  const t0 = Math.max(0, START[i]), t1 = i + 1 < SH.length ? START[i + 1] : END_T;
  const p = prog(t, t0, t1);
  const a = 1, b = SH[i].push || 1.07;
  let z = a * (b / a) ** E.inOutSine(p);
  if (SH[i].in === 'punch' && i > 0) z *= 1 + 0.14 * (1 - sp(t, t0, SPRING.snappy));
  return z;
}

function drawShot(ctx, i, t) {
  const S = SH[i];
  const z = cam(i, t);
  const breath = Math.sin((t - START[i]) * 1.6) * 5;
  ctx.save();
  M.zoomAbout(ctx, z, HEAD.x, HEAD.y - 120);
  if (S.pose) {
    const custom = S.fx && S.fx.figure ? S.fx.figure(t) : null;
    if (!custom) pose(ctx, S.pose, { mirror: S.mirror, dy: breath });
    else pose(ctx, S.pose, { mirror: S.mirror, dy: breath, ...custom });
  }
  if (S.fx && S.fx.inFigure) S.fx.inFigure(ctx, t);
  ctx.restore();
  if (S.fx) S.fx(ctx, t, S);
}

// ---- shot fx
function hookRing(ctx, t) {}
hookRing.inFigure = (ctx, t) => {
  const sw = E.outCubic(prog(t, 0, 1.3));
  ring(ctx, HEAD.x, HEAD.y + 90, 500, { sweep: 0.3 + 0.7 * sw, width: 14 });
};

function shrink(ctx, t) {}
shrink.figure = (t) => {
  const k = sp(t, T(8), SPRING.bouncy);
  const s = lerp(1, 0.6, k);
  return { s, cy: HEAD.y + 90, clip: { x: HEAD.x, y: HEAD.y + 90, r: lerp(900, 360, k) } };
};
shrink.inFigure = (ctx, t) => {
  const k = sp(t, T(8), SPRING.bouncy);
  ring(ctx, HEAD.x, HEAD.y + 90, lerp(500, 360, k), { width: lerp(14, 20, k) });
};

function tags(ctx, t) {
  const items = [[12, 'TREINAR'], [14, 'GUARDAR DINHEIRO'], [17, 'ESTUDAR']];
  const dim = E.outCubic(prog(t, T(22), T(22) + 0.4));
  items.forEach(([w, s], i) => {
    const k = sp(t, T(w) - 0.05, SPRING.bouncy);
    if (k <= 0) return;
    const size = 58, L = layout(ctx, s, fnt(size), 0);
    const x = SAFE_X, y = 320 + i * 104;
    ctx.save();
    ctx.translate(x + (1 - k) * -300, y + dim * i * 6);
    ctx.rotate(dim * (i - 1) * 0.06);
    ctx.globalAlpha = lerp(1, 0.45, dim);
    rrect(ctx, 0, -size * 0.95, L.width + 44, size * 1.35, 40);
    ctx.lineWidth = 5; ctx.strokeStyle = C.ink; ctx.stroke();
    text(ctx, s, 22, -size * 0.1 + 6, fnt(size), C.ink);
    ctx.restore();
  });
}

function punishRing(ctx, t) {}
punishRing.inFigure = (ctx, t) => {
  const k = E.outCubic(prog(t, T(27), T(32) + 0.3));
  if (k <= 0) return;
  ring(ctx, HEAD.x - 20, HEAD.y - 40, lerp(520, 330, k), { sweep: k, width: 13, start: -Math.PI / 2 });
};

function threeArcs(ctx, t) {
  const cx = W / 2, cy = 400, r = 120;
  for (let i = 0; i < 3; i++) {
    const t0 = T(41) + i * 0.16;
    const k = E.outCubic(prog(t, t0, t0 + 0.3));
    const a0 = -Math.PI / 2 + i * (M.TAU / 3) + 0.18, span = M.TAU / 3 - 0.36;
    ctx.save(); ctx.lineCap = 'round'; ctx.lineWidth = 16;
    ctx.strokeStyle = 'rgba(179,179,179,0.3)'; ctx.beginPath(); ctx.arc(cx, cy, r, a0, a0 + span); ctx.stroke();
    if (k > 0) {
      const rr = r + 12 * wobble(t - t0, 3, 6);
      ctx.strokeStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, rr, a0, a0 + span * k); ctx.stroke();
    }
    ctx.restore();
  }
  const kn = sp(t, T(41), SPRING.bouncy);
  if (kn > 0) M.glyph(ctx, '3', cx, cy + 44, fnt(130), C.ink, kn, kn);
}

function item1(ctx, t) {
  listHeader(ctx, t, T(43), 1, 'A PIADA DE CONTENÇÃO');
  quoteCard(ctx, t, T(48) - 0.05, ['"OLHA O FITNESS."'], { cy: 640, side: -1, rot: -0.04, size: 70, out: T(51) - 0.1 });
  quoteCard(ctx, t, T(51) - 0.05, ['"VIROU COACH', 'AGORA?"'], { cy: 660, side: 1, rot: 0.035, size: 70, out: TE(53) + 0.35 });
}

function price(ctx, t) {
  const k = sp(t, T(58) - 0.05, SPRING.bouncy);
  if (k <= 0) return;
  // a price tag on a string, swinging in from the top
  const sw = 0.25 * wobble(t - T(58), 1.4, 2.2);
  ctx.save(); ctx.translate(W * 0.72, 220 - (1 - k) * 400); ctx.rotate(sw);
  ctx.strokeStyle = C.ink; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 120); ctx.stroke();
  ctx.translate(0, 120);
  ctx.beginPath(); ctx.moveTo(-105, 40); ctx.lineTo(0, 0); ctx.lineTo(105, 40); ctx.lineTo(105, 230); ctx.lineTo(-105, 230); ctx.closePath();
  ctx.fillStyle = C.ink; ctx.fill();
  ctx.beginPath(); ctx.arc(0, 40, 12, 0, M.TAU); ctx.fillStyle = C.bg; ctx.fill();
  text(ctx, 'PREÇO', 0, 152, fnt(48), C.bg, 'center');
  ctx.restore();
}

function hide(ctx, t) {
  const k = E.inOutCubic(prog(t, T(62) - 0.1, T(62) + 0.5));
  if (k <= 0) return;
  // a black panel slides over him: he hides what he does
  ctx.save(); ctx.fillStyle = C.bg;
  const x = lerp(-W, -W * 0.45, k);
  ctx.fillRect(x, 700, W, H);
  ctx.strokeStyle = C.ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x + W, 720); ctx.lineTo(x + W, H); ctx.stroke();
  ctx.restore();
}

function item2(ctx, t) {
  listHeader(ctx, t, T(66), 2, 'A CULPA DE', 'PERTENCIMENTO');
  quoteCard(ctx, t, T(71) - 0.05, ['"VOCÊ NÃO SAI MAIS', 'COM A GENTE."'], { cy: 680, side: -1, rot: -0.03, size: 62, out: TE(77) + 0.3 });
}
item2.figure = () => ({ dy: 40 });

function betrayal(ctx, t) {
  const y = 470;
  const k1 = sp(t, T(79) - 0.05, SPRING.bouncy);
  const ks = E.outCubic(prog(t, T(80), T(80) + 0.25));
  const k2 = sp(t, T(81) - 0.03, SPRING.bouncy);
  if (k1 > 0) {
    ctx.save(); ctx.globalAlpha = lerp(1, 0.4, ks);
    ctx.translate(0, -k2 * 0);
    text(ctx, 'NÃO', W / 2 - (k2 > 0 ? 160 * E.outCubic(clamp(k2)) : 0), y, fnt(110 * (0.7 + 0.3 * k1)), C.ink, 'center');
    if (ks > 0) {
      const w = 250, x0 = W / 2 - 125 - (k2 > 0 ? 160 * E.outCubic(clamp(k2)) : 0);
      ctx.strokeStyle = C.ink; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(x0, y - 36); ctx.lineTo(x0 + w * ks, y - 36 - 8 * ks); ctx.stroke();
    }
    ctx.restore();
  }
  if (k2 > 0) boxWord(ctx, 'TRAIÇÃO', W / 2 + 150, y + 130, 86, { scale: k2, rot: -0.04 });
}

function balance(ctx, t) {
  // a beam: PROGRESSO goes down (traded away) as LUGAR NA MESA goes up
  const k = sp(t, T(82), SPRING.snappy);
  if (k <= 0) return;
  const tip = sp(t, T(85), SPRING.wobbly) * 0.16;
  const cx = W / 2, cy = 420, L = 340;
  ctx.save(); ctx.translate(cx, cy); ctx.globalAlpha = clamp(k * 1.5);
  ctx.strokeStyle = C.ink; ctx.lineWidth = 8; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-24, 70); ctx.lineTo(24, 70); ctx.closePath(); ctx.stroke();
  ctx.rotate(-tip);
  ctx.beginPath(); ctx.moveTo(-L * k, 0); ctx.lineTo(L * k, 0); ctx.stroke();
  const kl = sp(t, T(84) - 0.05, SPRING.bouncy), kr = sp(t, T(86) - 0.05, SPRING.bouncy);
  ctx.save(); ctx.translate(-L, 0); ctx.rotate(tip);
  if (kl > 0) { ctx.globalAlpha = lerp(1, 0.5, prog(t, T(86), T(87))); text(ctx, 'PROGRESSO', 40, -30, fnt(56 * kl), C.ink, 'center'); }
  ctx.restore();
  ctx.save(); ctx.translate(L, 0); ctx.rotate(tip);
  if (kr > 0) boxWord(ctx, 'LUGAR NA MESA', -110, -18, 52, { scale: kr });
  ctx.restore();
  ctx.restore();
}

function share(ctx, t) {
  const k = sp(t, T(89), SPRING.bouncy);
  if (k <= 0) return;
  ctx.save(); ctx.translate(0, (1 - k) * -200); ctx.globalAlpha = clamp(k * 1.5);
  // share arrow, drawn (no glyph)
  const ax = W / 2, ay = 300;
  ctx.strokeStyle = C.ink; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(ax - 50, ay + 30); ctx.quadraticCurveTo(ax - 40, ay - 20, ax + 30, ay - 20); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(ax + 10, ay - 46); ctx.lineTo(ax + 40, ay - 20); ctx.lineTo(ax + 10, ay + 6); ctx.stroke();
  riseText(ctx, 'MANDA PRA AQUELE AMIGO', W / 2, 420, 58, t, T(89), C.ink, 'center', 0.012);
  ctx.restore();
  const k2 = sp(t, T(94) - 0.05, SPRING.bouncy);
  if (k2 > 0) boxWord(ctx, 'QUE VIROU PIADA', W / 2, 560, 72, { scale: k2, rot: -0.02 });
}

function mirrorShot(ctx, t) {}
mirrorShot.inFigure = (ctx, t) => {
  // the mirror: a grey copy (who stayed still) faces him
  const k = sp(t, T(102), SPRING.gentle);
  const sep = lerp(0, 270, k);
  pose(ctx, 'neutral', { s: 0.86, cx: HEAD.x - sep, cy: HEAD.y + 60 });
  pose(ctx, 'neutral', { s: 0.86, cx: HEAD.x + sep, cy: HEAD.y + 60, mirror: true, alpha: lerp(1, 0.32, k) });
  const kl = E.outCubic(prog(t, T(104), T(104) + 0.4));
  if (kl > 0) {
    ctx.save(); ctx.strokeStyle = C.ink; ctx.lineWidth = 6; ctx.setLineDash([22, 18]);
    ctx.beginPath(); ctx.moveTo(HEAD.x, HEAD.y - 360); ctx.lineTo(HEAD.x, lerp(HEAD.y - 360, H, kl)); ctx.stroke(); ctx.restore();
  }
};
function mirrorLabels(ctx, t) {
  const k = sp(t, T(109) - 0.05, SPRING.bouncy);
  if (k > 0) {
    ctx.save(); ctx.globalAlpha = clamp(k);
    text(ctx, 'PARADO', W * 0.75, 860 + (1 - k) * 30, fnt(60), C.grey, 'center'); ctx.restore();
  }
}
const _ms = mirrorShot; // labels drawn in screen space
function mirrorShotFx(ctx, t) { mirrorLabels(ctx, t); }
SH[14].fx = Object.assign(mirrorShotFx, { inFigure: _ms.inFigure });

function accusation(ctx, t) {}
accusation.inFigure = (ctx, t) => { M.shake(ctx, B(t), B(T(117)), 22, 5, 0.35); };

function closeAgain(ctx, t) {}
closeAgain.inFigure = (ctx, t) => {
  const k = E.inOutCubic(prog(t, T(118), T(123) + 0.3));
  ring(ctx, HEAD.x, HEAD.y + 90, lerp(620, 400, k), { sweep: 0.15 + 0.85 * k, width: 14, start: Math.PI * 0.2 });
};

function rows(ctx, t) {
  const r = [[127, 'TORCE', 131, 'COMEMORA', false], [134, 'PARADO', 139, 'COBRA', true]];
  r.forEach(([wa, a, wb, b, box], i) => {
    const y = 330 + i * 160;
    const ka = sp(t, T(wa + 1) - 0.05, SPRING.bouncy);
    if (ka <= 0) return;
    text(ctx, 'QUEM', SAFE_X, y - 66, fnt(36), C.grey);
    ctx.save(); ctx.translate((1 - ka) * -200, 0); text(ctx, a, SAFE_X, y, fnt(70), C.ink); ctx.restore();
    const kl = E.outCubic(prog(t, T(wb) - 0.3, T(wb)));
    const x0 = SAFE_X + Math.max(layout(ctx, 'TORCE', fnt(70), 0).width, layout(ctx, 'PARADO', fnt(70), 0).width) + 30, x1 = x0 + 110;
    if (kl > 0) {
      ctx.save(); ctx.strokeStyle = C.ink; ctx.lineWidth = 7; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x0, y - 22); ctx.lineTo(lerp(x0, x1, kl), y - 22); ctx.stroke();
      if (kl > 0.95) { ctx.beginPath(); ctx.moveTo(x1 - 20, y - 42); ctx.lineTo(x1, y - 22); ctx.lineTo(x1 - 20, y - 2); ctx.stroke(); }
      ctx.restore();
    }
    const kb = sp(t, T(wb) - 0.05, SPRING.bouncy);
    if (kb > 0) {
      if (box) boxWord(ctx, b, x1 + 40 + layout(ctx, b, fnt(66), 0).width / 2 + 14, y + 22, 66, { scale: kb });
      else { ctx.save(); ctx.globalAlpha = clamp(kb); text(ctx, b, x1 + 40, y, fnt(66 * (0.8 + 0.2 * kb)), C.ink); ctx.restore(); }
    }
  });
}

function breakRing(ctx, t) {}
breakRing.inFigure = (ctx, t) => {
  const kb = sp(t, T(146), SPRING.gentle);
  const kin = E.outCubic(prog(t, T(140), T(140) + 0.6));
  const fade = 1 - E.inQuad(prog(t, T(146) + 0.35, T(146) + 0.9));
  // the ring breaks on "você": the two halves fall away and he stays, uncaged
  ring(ctx, HEAD.x - 300 * kb, HEAD.y + 20 + 140 * kb, 420, { sweep: kin, width: 15, start: Math.PI * 0.5 - 0.5 * kb, gap: 0.5, alpha: fade });
  ring(ctx, HEAD.x + 300 * kb, HEAD.y + 20 + 140 * kb, 420, { sweep: kin, width: 15, start: Math.PI * 1.5 + 0.5 * kb, gap: 0.5, alpha: fade });
};

function endRing(ctx, t) {}
endRing.figure = (t) => {
  const k = sp(t, T(170), SPRING.bouncy);
  return { s: lerp(1, 0.6, k), cy: HEAD.y + 90, clip: { x: HEAD.x, y: HEAD.y + 90, r: lerp(900, 360, k) } };
};
endRing.inFigure = (ctx, t) => {
  const kin = E.outCubic(prog(t, T(162), T(167)));
  const k = sp(t, T(170), SPRING.bouncy);
  ring(ctx, HEAD.x, HEAD.y + 90, lerp(500, 360, k), { sweep: 0.1 + 0.9 * kin, width: lerp(14, 20, k) });
};

// ------------------------------------------------------------------ captions (style.json: upper, ≤3 words, y 640)
const NO_CAP = [[33, 34], [48, 53], [71, 77], [79, 81], [89, 97], [111, 112], [147, 148]];
const GROUPS = (() => {
  const g = []; let cur = [];
  const flush = () => { if (cur.length) g.push(cur); cur = []; };
  WORDS.forEach((w, i) => {
    const hidden = NO_CAP.some(([a, b]) => i >= a && i <= b);
    if (hidden) { flush(); return; }
    const chars = cur.reduce((n, j) => n + WORDS[j].w.length + 1, 0) + w.w.length;
    if (cur.length >= 3 || chars > 16) flush();
    cur.push(i);
    if (/[.,:?!"]$/.test(w.w)) flush();
  });
  flush();
  return g;
})();
const clean = (s) => s.replace(/["“”]/g, '').replace(/[.,:]$/, '').toUpperCase();

function captions(ctx, t) {
  for (let gi = 0; gi < GROUPS.length; gi++) {
    const g = GROUPS[gi];
    const t0 = T(g[0]) - 0.06;
    const nextStart = gi + 1 < GROUPS.length ? T(GROUPS[gi + 1][0]) - 0.06 : END_T;
    const t1 = Math.min(nextStart, TE(g[g.length - 1]) + 0.55);
    if (t < t0 || t >= t1) continue;
    const size = 78;
    const f = fnt(size);
    const strs = g.map((i) => clean(WORDS[i].w));
    const gap = size * 0.3;
    const widths = strs.map((s, k) => layout(ctx, s, f, 0).width + (WORDS[g[k]].enf ? size * 0.44 : 0));
    let total = widths.reduce((a, b) => a + b, 0) + gap * (strs.length - 1);
    const sc = Math.min(1, (SAFE_R - SAFE_X) / total);
    const y = 640;
    let x = W / 2 - (total * sc) / 2;
    ctx.save();
    g.forEach((i, k) => {
      const w = widths[k] * sc;
      const said = t >= T(i) - 0.04;
      const kp = sp(t, T(i) - 0.04, SPRING.bouncy);
      const cx = x + w / 2;
      if (WORDS[i].enf) {
        if (said) boxWord(ctx, strs[k], cx, y + size * 0.36 - 4, size * sc, { scale: 0.7 + 0.3 * kp, rot: -0.02 });
        else text(ctx, strs[k], cx, y, fnt(size * sc), 'rgba(179,179,179,0.35)', 'center');
      } else {
        const s = said ? 0.88 + 0.12 * kp : 1;
        ctx.save(); ctx.translate(cx, y); ctx.scale(s, s);
        text(ctx, strs[k], 0, 0, fnt(size * sc), said ? C.ink : 'rgba(179,179,179,0.35)', 'center');
        ctx.restore();
      }
      x += w + gap * sc;
    });
    ctx.restore();
  }
}

// ------------------------------------------------------------------ hits (sound on the picture's frames)
const HITS = [];
const hit = (t, label, sfx, opts) => HITS.push([B(t), label, sfx, opts]);
SH.forEach((s, i) => {
  if (i === 0) return;
  const t = START[i];
  if (s.in === 'whip') hit(t, `whip ${s.w}`, 'whoosh', { len: 0.4, from: 500, to: 2600, gain: 0.7 });
  else if (s.in === 'punch') hit(t, `punch ${s.w}`, 'thud', { gain: 0.6 });
  else hit(t, `cut ${s.w}`, 'click', { gain: 0.6 });
});
hit(0, 'cold open', 'sub', { len: 1.2, gain: 0.6 });
hit(T(8), 'PEQUENO', 'impact');
hit(T(117), 'ACUSAÇÃO', 'impact');
hit(T(170), 'PEQUENO end', 'impact');
[12, 14, 17].forEach((w) => hit(T(w), `tag ${w}`, 'pop', { pitch: 'D5', gain: 0.6 }));
hit(T(33) + 0.45, 'CÍRCULO box', 'click');
[0, 1, 2].forEach((i) => hit(T(41) + i * 0.16, `arc ${i}`, 'tick', { gain: 0.8 }));
hit(T(48) - 0.05, 'quote 1', 'pop', { pitch: 'A4' });
hit(T(51) - 0.05, 'quote 2', 'pop', { pitch: 'C5' });
hit(T(58) - 0.05, 'price tag', 'tok', { pitch: 'D4' });
hit(T(62) - 0.1, 'hide panel', 'whoosh', { len: 0.6, from: 1800, to: 300, gain: 0.5 });
hit(T(71) - 0.05, 'quote 3', 'pop', { pitch: 'A4' });
hit(T(80), 'strike', 'click');
hit(T(81) - 0.03, 'TRAIÇÃO', 'thud', { gain: 0.5 });
hit(T(85), 'beam tips', 'tok', { pitch: 'A3' });
hit(T(94) - 0.05, 'share box', 'click');
hit(T(98), 'item 3 weight', 'sub', { len: 1.0 });
hit(T(111), 'quote mudou', 'pop', { pitch: 'C5' });
hit(T(124) - 0.04, 're-hook swell', 'swell', { gain: 0.5 });
hit(T(131) - 0.05, 'comemora', 'tick');
hit(T(139) - 0.05, 'COBRA', 'click');
hit(T(146), 'ring breaks', 'thud', { gain: 0.6 });
hit(T(147) + 0.45, 'FILTRO box', 'click');
hit(T(160), 'PARTE 2', 'pop', { pitch: 'D5' });
HITS.sort((a, b) => a[0] - b[0]);

// ------------------------------------------------------------------ film
const WHIP_PRE = 0.22, WHIP_POST = 0.1;
M.film({
  fonts: [fnt(74)],
  images: POSES,
  hits: HITS,
  samples: 10,
  init(ctx, IMG) { IMGS = IMG; },
  draw(ctx, u, t) {
    fill(ctx, C.bg);
    let i = 0;
    for (let j = 0; j < SH.length; j++) if (t >= START[j]) i = j;
    // a whip into the next shot starts before its cut: both shots on screen
    const nxt = i + 1 < SH.length && SH[i + 1].in === 'whip' && t >= START[i + 1] - WHIP_PRE ? i + 1 : -1;
    const cur = SH[i].in === 'whip' && i > 0 && t < START[i] + WHIP_POST ? i : -1;
    const w = nxt >= 0 ? nxt : cur;
    if (w >= 0) {
      const p = E.inOutCubic(prog(t, START[w] - WHIP_PRE, START[w] + WHIP_POST));
      ctx.save(); ctx.translate(-p * W, 0); drawShot(ctx, w - 1, t); ctx.restore();
      ctx.save(); ctx.translate((1 - p) * W, 0); drawShot(ctx, w, t); ctx.restore();
    } else drawShot(ctx, i, t);
    captions(ctx, t);
  },
});
