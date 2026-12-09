// Renderiza o timeline.json no navegador sem janela (Edge/Chrome do sistema via playwright-core).
//   node src/engine/render.js video  <timeline.json> <saida.mp4> [workers]
//   node src/engine/render.js stills <timeline.json> <pasta> 1.5,4.2,9.0
// Caminhos relativos à raiz do repositório. Adaptado de claude-animation-skills (MIT).
const http = require('http'), fs = require('fs'), path = require('path');
const { spawn } = require('child_process');
const { chromium } = require('playwright-core');
const ROOT = path.resolve(__dirname, '..', '..');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.ttf': 'font/ttf' };

function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(rsp);
    }).listen(0, '127.0.0.1', () => res(srv));
  });
}
async function launch() {
  for (const channel of ['msedge', 'chrome']) { try { return await chromium.launch({ channel }); } catch (e) { /* tenta o próximo */ } }
  if (process.env.CHROME) return chromium.launch({ executablePath: process.env.CHROME });
  throw new Error('nenhum Edge/Chrome encontrado (defina CHROME com o caminho do executável)');
}
async function openPage(browser, port, tl) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', e => console.log('[erro na página]', e.message));
  await page.goto(`http://127.0.0.1:${port}/src/engine/index.html?tl=${encodeURIComponent(tl)}`);
  await page.waitForFunction(() => window.READY || window.READY_ERR, null, { timeout: 60000 });
  const err = await page.evaluate(() => window.READY_ERR); if (err) throw new Error(err);
  return page;
}
// VIDEO_ENCODER=h264_nvenc (make_video.py --gpu) codifica na placa NVIDIA; padrão: libx264 no processador
const ENC = process.env.VIDEO_ENCODER === 'h264_nvenc'
  ? ['-c:v', 'h264_nvenc', '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0']
  : ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17'];
const frameJpg = (page, f) => page.evaluate(f => { renderFrame(f); return grab(.95); }, f).then(d => Buffer.from(d.split(',')[1], 'base64'));

async function renderRange(browser, port, tl, f0, f1, outF) {
  const page = await openPage(browser, port, tl);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    ...ENC, '-pix_fmt', 'yuv420p', '-r', '30', outF], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = f0; f < f1; f++) {
    const b = await frameJpg(page, f);
    if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
  await page.close(); if (code !== 0) throw new Error('ffmpeg falhou em ' + outF);
}

(async () => {
  const [mode, tl, outArg, extra] = process.argv.slice(2);
  const srv = await serve(); const port = srv.address().port; const browser = await launch();
  try {
    if (mode === 'stills') {
      fs.mkdirSync(path.join(ROOT, outArg), { recursive: true });
      const page = await openPage(browser, port, tl);
      for (const t of extra.split(',').map(Number)) fs.writeFileSync(path.join(ROOT, outArg, `s_${t.toFixed(2)}.jpg`), await frameJpg(page, Math.round(t * 30)));
    } else {
      const page = await openPage(browser, port, tl); const total = await page.evaluate(() => window.TOTAL_FRAMES); await page.close();
      const n = Math.max(1, parseInt(extra || '4', 10)); const outF = path.join(ROOT, outArg); const dir = path.dirname(outF);
      const per = Math.ceil(total / n), parts = [], t0 = Date.now();
      await Promise.all(Array.from({ length: n }, (_, k) => {
        const f0 = k * per, f1 = Math.min(total, f0 + per); if (f0 >= f1) return null;
        const pf = path.join(dir, `_part${k}.mp4`); parts[k] = pf; return renderRange(browser, port, tl, f0, f1, pf);
      }));
      const list = path.join(dir, '_parts.txt');
      fs.writeFileSync(list, parts.filter(Boolean).map(p => `file '${p.replace(/\\/g, '/')}'`).join('\n'));
      await new Promise((res, rej) => spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', outF], { stdio: 'inherit' }).on('close', c => c ? rej(new Error('concat falhou')) : res()));
      parts.filter(Boolean).forEach(p => fs.unlinkSync(p)); fs.unlinkSync(list);
      console.log(`${total} frames em ${((Date.now() - t0) / 1000).toFixed(0)}s -> ${outArg}`);
    }
  } finally { await browser.close(); srv.close(); }
})().catch(e => { console.error(e.message || e); process.exit(1); });
