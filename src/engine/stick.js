// ---------- personagem: poses PNG de assets/stick animadas continuamente ----------
// As poses são RGB com fundo preto; ao carregar, a luminância vira alfa (branco puro #FFFFFF).
const POSES = {};
const POSE_BASE_W = 940;           // largura do boneco na tela (escala 1): cabe na área segura do TikTok
const POSE_TOP = 790;              // topo do boneco (chapéu) na escala 1
// ponta do cigarro (fração da imagem) nas poses que fumam: fumaça animada por cima
const SMOKE_AT = { impact: [.155, .43], transition: [.15, .44] };

async function loadPoses(dir, names) {
  await Promise.all(names.map(n => new Promise((res, rej) => {
    const img = new Image();
    img.onload = () => {
      const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
      const g = c.getContext('2d'); g.drawImage(img, 0, 0);
      const d = g.getImageData(0, 0, c.width, c.height); const p = d.data;
      for (let i = 0; i < p.length; i += 4) {
        // funciona com PNG RGB sobre preto (alfa 255) e com PNG transparente do exportar.py
        const l = Math.max(p[i], p[i + 1], p[i + 2]) * p[i + 3] / 255;
        p[i] = p[i + 1] = p[i + 2] = 255; p[i + 3] = l;
      }
      g.putImageData(d, 0, 0); POSES[n] = c; res();
    };
    img.onerror = () => rej(new Error('pose não encontrada: ' + n));
    img.src = `${dir}/${n}.png`;
  })));
}

// estado do boneco num instante: deslocamento, escala, rotação e opacidade
function stickState(cena, lt, t) {
  const dur = cena.end - cena.start;
  let x = 0, y = 0, s = 1, r = 0, a = 1;
  // respiração + balanço contínuo (sempre ativo: o boneco nunca fica parado)
  const br = Math.sin(t * 2.4);
  y += br * 6; s += br * .006; r += Math.sin(t * 1.3 + .7) * .006;
  switch (cena.anim || 'respira') {
    case 'entra': {              // entrada com mola, de baixo
      // na 1ª cena o boneco já nasce visível (frame 1 = capa e gancho)
      const k = spring(lt * 1.6); y += (1 - k) * (cena.start === 0 ? 90 : 260); a = cena.start === 0 ? 1 : clamp(lt / .12); break;
    }
    case 'impacto': {            // soco de escala + tremor que decai
      const d = Math.exp(-lt * 7);
      s += .09 * d * Math.cos(lt * 26); const sh = shake(lt, 16 * d, 3); x += sh[0]; y += sh[1]; r += .03 * d * Math.sin(lt * 30); break;
    }
    case 'giro': {               // desliza lateral com inclinação
      const k = spring(lt * 1.4, 8, 5); x += (1 - k) * 340; r += (1 - k) * -.08; break;
    }
    case 'recua': {              // afasta lentamente (perde força)
      s -= .08 * ease(clamp(lt / Math.max(.5, dur))); y += 40 * ease(clamp(lt / Math.max(.5, dur))); break;
    }
    case 'avanca': {             // aproxima lentamente (pressão)
      s += .08 * ease(clamp(lt / Math.max(.5, dur))); break;
    }
    case 'firme': default: break;
  }
  return { x, y, s, r, a };
}

// desenha o boneco; lado: 'centro' | 'esq' | 'dir'; cor: alfa extra (ex.: fantasma)
function drawStick(ctx, pose, st, opt = {}) {
  const img = POSES[pose] || POSES.neutral; if (!img) return;
  const lado = opt.lado || 'centro';
  const baseS = (opt.escala || (lado === 'centro' ? 1 : .8));
  const cx = 510 + (lado === 'esq' ? -200 : lado === 'dir' ? 220 : 0) + st.x + (opt.dx || 0);
  const w = POSE_BASE_W * baseS * st.s, h = w * img.height / img.width;
  const bottom = POSE_TOP + POSE_BASE_W * baseS * img.height / img.width + st.y + (opt.dy || 0);
  ctx.save();
  ctx.globalAlpha *= st.a * (opt.alpha ?? 1);
  ctx.translate(cx, bottom); ctx.rotate(st.r);
  if (opt.espelhar) ctx.scale(-1, 1);
  ctx.drawImage(img, -w / 2, -h, w, h);
  // fumaça viva saindo do cigarro
  const sm = SMOKE_AT[pose];
  if (sm && !opt.semFumaca) drawSmoke(ctx, -w / 2 + sm[0] * w, -h + sm[1] * h, w / 1080, opt.t || 0);
  ctx.restore();
}

function drawSmoke(ctx, x0, y0, k, t) {
  ctx.save(); ctx.lineWidth = 4 * k; ctx.strokeStyle = WHITE; ctx.lineCap = 'round';
  for (let i = 0; i < 3; i++) {
    const ph = ((t * .45 + i / 3) % 1);       // cada fio sobe e some em ciclo
    ctx.globalAlpha = Math.sin(ph * Math.PI) * .55;
    ctx.beginPath();
    for (let j = 0; j <= 24; j++) {
      const u = j / 24, yy = y0 - (40 + ph * 260 + u * 160) * k;
      const xx = x0 + Math.sin(u * 5 + t * 1.7 + i * 2) * (10 + u * 26) * k;
      j ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy);
    }
    ctx.stroke();
  }
  ctx.restore();
}
