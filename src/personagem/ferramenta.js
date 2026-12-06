// Rasteriza e anima poses do personagem no Edge/Chrome do sistema (mesmo navegador do motor de vídeo).
//   node src/personagem/ferramenta.js alfa   <entrada.svg|png> <saida.png> [lado=1254]
//        -> PNG com fundo transparente; luminância vira alfa (traço branco #FFFFFF, preto some)
//   node src/personagem/ferramenta.js animar <pose_alfa.png> <efeito> <pasta_frames> [dur=1.0] [lado=720]
//        efeitos: pop | glitch | tremor | fade  -> frames PNG transparentes f_0000.png...
// Caminhos relativos à raiz do repositório.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright-core');
const ROOT = path.resolve(__dirname, '..', '..');
const MIME = { '.svg': 'image/svg+xml', '.png': 'image/png', '.html': 'text/html' };

function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.resolve(ROOT, '.' + decodeURIComponent(req.url.split('?')[0]));
      if (req.url === '/') { rsp.writeHead(200, { 'Content-Type': 'text/html' }); return rsp.end('<!doctype html><body style="margin:0;background:transparent"></body>'); }
      if (!p.startsWith(ROOT) || !fs.existsSync(p)) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(rsp);
    }).listen(0, '127.0.0.1', () => res(srv));
  });
}
async function launch() {
  // ordem: CHROME (caminho explícito) -> Edge/Chrome do sistema (Windows) -> Chromium da nuvem
  if (process.env.CHROME) return chromium.launch({ executablePath: process.env.CHROME });
  for (const channel of ['msedge', 'chrome']) { try { return await chromium.launch({ channel }); } catch (e) { /* tenta o próximo */ } }
  for (const exe of ['/opt/pw-browsers/chromium', '/usr/bin/chromium', '/usr/bin/chromium-browser']) {
    if (fs.existsSync(exe)) return chromium.launch({ executablePath: exe, args: ['--no-sandbox'] });
  }
  try { return await chromium.launch(); } catch (e) { /* sem navegador do Playwright */ }
  throw new Error('nenhum navegador encontrado (defina CHROME com o caminho do Edge/Chrome/Chromium)');
}
const rel = p => '/' + path.relative(ROOT, path.resolve(p)).split(path.sep).join('/');
const save = (dataUrl, out) => { fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, Buffer.from(dataUrl.split(',')[1], 'base64')); };

// código que roda na página
const PAGE_LIB = `
window.loadImg = src => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = () => j(new Error('não carregou ' + src)); i.src = src; });
window.toAlpha = (img, side) => {
  const c = document.createElement('canvas'); c.width = c.height = side; const g = c.getContext('2d');
  const k = Math.min(side / img.width, side / img.height); const w = img.width * k, h = img.height * k;
  g.fillStyle = '#000'; g.fillRect(0, 0, side, side);
  g.drawImage(img, (side - w) / 2, side - h, w, h);              // encosta embaixo (busto corta na borda)
  const d = g.getImageData(0, 0, side, side), p = d.data;
  for (let i = 0; i < p.length; i += 4) { const l = Math.max(p[i], p[i + 1], p[i + 2]); p[i] = p[i + 1] = p[i + 2] = 255; p[i + 3] = l; }
  g.putImageData(d, 0, 0); return c;
};
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const spring = (t, k = 9, d = 5) => t <= 0 ? 0 : 1 - Math.exp(-d * t) * Math.cos(k * t);
window.frame = (src, ef, t, dur, side) => {
  const c = document.createElement('canvas'); c.width = c.height = side; const g = c.getContext('2d');
  const w = side * .92, h = w * src.height / src.width, x0 = (side - w) / 2, y0 = side - h;
  g.save();
  if (ef === 'pop') {
    const s = spring(t * 2.2, 10, 6); g.translate(side / 2, side); g.scale(s, s); g.translate(-side / 2, -side); g.globalAlpha = clamp(t / .08);
    g.drawImage(src, x0, y0, w, h);
  } else if (ef === 'tremor') {
    const d = Math.exp(-t * 3.5), a = 18 * d;
    g.translate(Math.sin(t * 61) * a + Math.sin(t * 37) * a * .5, Math.sin(t * 53 + 1) * a * .6); g.rotate(Math.sin(t * 47) * .02 * d);
    g.drawImage(src, x0, y0, w, h);
  } else if (ef === 'fade') {
    g.globalAlpha = clamp(t / (dur * .6)); g.translate(0, (1 - clamp(t / (dur * .6))) * 30); g.drawImage(src, x0, y0, w, h);
  } else if (ef === 'glitch') {
    const tmp = document.createElement('canvas'); tmp.width = tmp.height = side; tmp.getContext('2d').drawImage(src, x0, y0, w, h);
    const on = t < dur * .55; const seed = Math.floor(t * 24); let s = (seed * 2654435761) >>> 0 || 1;
    const R = () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return ((s >>> 0) % 1000) / 1000; };
    const bands = 16, bh = side / bands;
    for (let b = 0; b < bands; b++) { const off = on && R() < .45 ? (R() - .5) * side * .18 * (1 - t / dur) : 0; g.drawImage(tmp, 0, b * bh, side, bh, off, b * bh, side, bh); }
  }
  g.restore(); return c.toDataURL('image/png');
};`;

(async () => {
  const [mode, inp, out, a4, a5] = process.argv.slice(2);
  const srv = await serve(), port = srv.address().port, browser = await launch();
  try {
    const page = await browser.newPage();
    page.on('pageerror', e => console.log('[erro na página]', e.message));
    await page.goto(`http://127.0.0.1:${port}/`); await page.addScriptTag({ content: PAGE_LIB });
    if (mode === 'alfa') {
      const side = parseInt(a4 || '1254', 10);
      save(await page.evaluate(async ([src, side]) => toAlpha(await loadImg(src), side).toDataURL('image/png'), [rel(inp), side]), path.resolve(out));
    } else if (mode === 'animar') {
      const ef = out, dir = path.resolve(a4), dur = parseFloat(a5 || '1.0'), side = parseInt(process.argv[8] || '720', 10);
      fs.mkdirSync(dir, { recursive: true });
      await page.evaluate(async src => { window.SRC = await loadImg(src); }, rel(inp));
      const n = Math.round(dur * 30);
      for (let f = 0; f < n; f++) save(await page.evaluate(([ef, t, dur, side]) => frame(SRC, ef, t, dur, side), [ef, f / 30, dur, side]), path.join(dir, `f_${String(f).padStart(4, '0')}.png`));
    } else throw new Error('modo desconhecido: ' + mode);
  } finally { await browser.close(); srv.close(); }
})().catch(e => { console.error(e.message || e); process.exit(1); });
