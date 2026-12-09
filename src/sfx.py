"""Efeitos sonoros e trilha escura gerados em código (sem arquivos externos, sem direitos autorais).

mix(timeline, voz, sr) -> np.ndarray estéreo: voz + trilha (abaixada sob a voz) + SFX
posicionados automaticamente a partir das cenas, transições, elementos e palavras de ênfase.
Síntese de whoosh/thud/tick/riser/heartbeat adaptada de claude-animation-skills (MIT).
"""
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(3)


def T(n):
    return np.arange(n) / SR


def bp(x, lo, hi):
    b, a = signal.butter(2, [lo / (SR / 2), min(hi / (SR / 2), .99)], "band")
    return signal.lfilter(b, a, x)


def lp(x, f):
    b, a = signal.butter(2, f / (SR / 2), "low")
    return signal.lfilter(b, a, x)


def hp(x, f):
    b, a = signal.butter(2, f / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def place(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    if i < len(buf):
        buf[i:j] += x[: j - i] * g


# ---------------- SFX ----------------
def whoosh(dur=.36, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); t = T(n)
    lo, hi = bp(x, 250, 1200), bp(x, 1500, 6000)
    k = np.linspace(0, 1, n) if up else np.linspace(1, 0, n)
    return (lo * (1 - k) + hi * k) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * 1.6


def thud(f0=60, dur=.45, g=1.0):
    n = int(dur * SR); t = T(n); f = f0 * (1 + 1.5 * np.exp(-t * 30))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    x += lp(rng.standard_normal(n), 900) * np.exp(-t * 40) * .5
    return x * g


def boom(dur=1.2):
    """impacto grave para palavras de ênfase"""
    n = int(dur * SR); t = T(n); f = 45 * (1 + 2 * np.exp(-t * 18))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    x += hp(rng.standard_normal(n), 2500) * np.exp(-t * 70) * .35
    return x


def tick():
    n = int(.04 * SR); t = T(n)
    return hp(rng.standard_normal(n), 3000) * np.exp(-t * 200) * .8 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150) * .4


def scribble(dur=.6):
    n = int(dur * SR); t = T(n)
    return bp(rng.standard_normal(n), 1500, 6000) * (.5 + .5 * np.sin(2 * np.pi * 14 * t)) ** 2 * np.sin(np.pi * t / dur) * .6


def riser(dur=2.0):
    n = int(dur * SR); t = T(n); f = 120 * (2 ** (t / dur * 2.5))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + bp(rng.standard_normal(n), 800, 5000) * .25 * (t / dur)
    return x * (t / dur) ** 2


def glitch(dur=.25):
    n = int(dur * SR); x = rng.standard_normal(n)
    hold = np.repeat(x[:: 180], 180)[:n]  # sample & hold = textura digital
    return hp(hold, 400) * (rng.random(n) > .3) * np.exp(-T(n) * 8) * .6


def flick():
    n = int(.09 * SR); t = T(n)
    return bp(rng.standard_normal(n), 2000, 8000) * np.exp(-t * 60) * .7


def heartbeat():
    out = np.zeros(int(.8 * SR)); place(out, thud(55, .3, .9), 0); place(out, thud(50, .3, .7), .22)
    return out


def shimmer(dur=1.5):
    out = np.zeros(int(dur * SR))
    for i, f in enumerate([1568, 2093, 2349, 3136, 2637, 4186]):
        n = int(.6 * SR); t = T(n)
        place(out, np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * .12, i * dur / 7)
    return out


def ding(f=880, dur=.9):
    """sino seco para CTAs (chama atenção sem ser alegre)"""
    n = int(dur * SR); t = T(n)
    x = np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)
    return x * np.exp(-t * 5) * np.minimum(1, t / .002) * .5


SFX_LIB = {"ding": ding,"whoosh": whoosh, "thud": thud, "boom": boom, "tick": tick, "scribble": scribble,
           "riser": riser, "glitch": glitch, "flick": flick, "heartbeat": heartbeat, "shimmer": shimmer}


# ---------------- trilha: drone escuro em Ré menor com pulso lento ----------------
def drone(dur):
    n = int(dur * SR); t = T(n)
    pad = np.zeros(n)
    for f, a in [(73.42, 1), (110.0, .5), (146.83, .35), (174.61, .18)]:
        pad += a * np.sin(2 * np.pi * f * t * (1 + .002 * np.sin(2 * np.pi * .07 * t)))
    pad = lp(pad, 900) * (.75 + .25 * np.sin(2 * np.pi * t / 8))
    pulse = np.zeros(n)
    beat = 60 / 68
    for k in range(int(dur / beat) + 1):
        place(pulse, thud(48, .5, .5), k * beat)
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / .6)
    return (pad * .5 + pulse * .6) * fade


def auto_sfx(tl, dur):
    s = np.zeros(int(dur * SR))
    for i, c in enumerate(tl["cenas"]):
        tr = c.get("transicao", "corte")
        if i > 0 and tr == "whip":
            place(s, whoosh(.36), c["start"] - .2, .35)
        elif tr == "glitch":
            place(s, glitch(), c["start"], .45)
        elif tr in ("flash", "zoom"):
            place(s, thud(70, .35), c["start"], .45)
        if c.get("anim") == "impacto":
            place(s, thud(62, .45), c["start"], .5)
        for e in c.get("elementos", []):
            t0, tipo = e["t0"], e["tipo"]
            if tipo == "riscar":
                place(s, scribble(.3), t0 + e.get("risco_em", .6), .55)
            elif tipo == "assinatura":
                place(s, scribble(e.get("duracao", 1.0)), t0 + .25, .45)
            elif tipo == "relogio":
                for k in range(int(c["end"] - t0) + 1):
                    place(s, tick(), t0 + k, .5)
            elif tipo == "contador":
                d = e.get("duracao", 1.4)
                for k in range(12):
                    place(s, tick(), t0 + d * (1 - (1 - k / 12) ** .5), .3)
            elif tipo in ("grafico", "barra"):
                place(s, riser(e.get("duracao", 2.0)), t0 + .2, .35)
            elif tipo in ("linhas", "seta", "duplo"):
                place(s, whoosh(.3, tipo != "duplo"), t0, .3)
            elif tipo == "pulso":
                place(s, heartbeat(), t0, .55)
            elif tipo == "calendario":
                per = e.get("periodo", .55)
                k = 1
                while t0 + k * per < c["end"] and k <= e.get("vezes", 99):
                    place(s, flick(), t0 + k * per - .1, .45); k += 1
            elif tipo == "comparativo":
                place(s, tick(), t0, .45); place(s, tick(), t0 + e.get("dir_em", .6), .45)
            elif tipo == "arvore":
                place(s, shimmer(e.get("duracao", 2.2)), t0, .4)
            elif tipo.startswith("cta_"):
                place(s, whoosh(.3), t0 - .15, .3); place(s, ding(), t0 + .05, .45)
            elif tipo == "lista":
                place(s, thud(70, .4), t0, .5); place(s, tick(), t0 + .1, .4)
            elif tipo == "degraus":
                for k in range(e.get("n", 5)):
                    place(s, tick(), t0 + .5 + k * .35, .35)
        for x in c.get("sfx", []):
            place(s, SFX_LIB[x["tipo"]](), c["start"] + x.get("em", 0), x.get("ganho", .5))
    for w in tl["words"]:
        if w.get("enf"):
            place(s, boom(), w["s"] - .02, .8)
    return s


def voice_chain(vo):
    """Tratamento da voz com Pedalboard (Spotify, GPL-3, uso interno): corta grave, tira o
    chiado agudo, comprime para a voz ficar presente e constante, e limita picos."""
    try:
        from pedalboard import Compressor, HighpassFilter, HighShelfFilter, PeakFilter, Pedalboard
    except ImportError:  # sem pedalboard: tratamento antigo
        vo = hp(vo, 80)
        return vo / (np.max(np.abs(vo)) + 1e-9) * .9
    vo = vo / (np.max(np.abs(vo)) + 1e-9) * .7
    board = Pedalboard([
        HighpassFilter(cutoff_frequency_hz=85),
        PeakFilter(cutoff_frequency_hz=250, gain_db=-2.0, q=1.0),      # tira o "abafado"
        PeakFilter(cutoff_frequency_hz=6500, gain_db=-3.0, q=2.5),     # de-esser simples (sibilância)
        HighShelfFilter(cutoff_frequency_hz=9000, gain_db=-1.5),
        Compressor(threshold_db=-20, ratio=3.0, attack_ms=6, release_ms=90),
        Compressor(threshold_db=-8, ratio=8.0, attack_ms=1, release_ms=60),  # segura picos
    ])
    out = board(vo.astype(np.float32)[None, :], SR)[0].astype(np.float64)
    return out / (np.max(np.abs(out)) + 1e-9) * .9


def ducking(VO, depth=.6, attack=.03, release=.35):
    """Envelope da voz (ataque rápido, soltura lenta) -> ganho da trilha: abaixa sob a fala."""
    env = np.abs(VO)
    hop = int(SR * .01)
    n = len(env) // hop + 1
    blocks = np.array([env[k * hop:(k + 1) * hop].max(initial=0) for k in range(n)])
    a, r = np.exp(-.01 / attack), np.exp(-.01 / release)
    sm = np.zeros(n); y = 0.0
    for k, x in enumerate(blocks):
        c = a if x > y else r
        y = c * y + (1 - c) * x
        sm[k] = y
    g = 1 - depth * np.clip(sm / .08, 0, 1)
    return np.interp(np.arange(len(VO)), np.arange(n) * hop, g)


def loudness(x, sr=SR):
    """LUFS integrado (pyloudnorm, MIT); None se não instalado."""
    try:
        import pyloudnorm as pyln
    except ImportError:
        return None
    return float(pyln.Meter(sr).integrated_loudness(x))


def limiter(x, peak_db=-1.5, look=.005, release=.08):
    """Limitador com antecipação: ganho = min(1, teto/|x|), mínimo numa janela e suavizado."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    ceil = 10 ** (peak_db / 20)
    a = np.max(np.abs(x), axis=1) if x.ndim == 2 else np.abs(x)
    g0 = np.minimum(1.0, ceil / (a + 1e-12))
    n = max(1, int(look * SR))
    g = minimum_filter1d(g0, size=2 * n + 1)
    g = uniform_filter1d(minimum_filter1d(g, size=int(release * SR)), size=n)
    g = np.minimum(g, g0)  # a suavização nunca deixa passar pico
    y = x * (g[:, None] if x.ndim == 2 else g)
    return np.clip(y, -ceil, ceil)


def normalize(x, target=-14.0, peak_db=-1.5, sr=SR):
    """Leva a mixagem a `target` LUFS (pyloudnorm) com teto de pico; sem pyloudnorm, devolve como está."""
    lu = loudness(x, sr)
    if lu is None or not np.isfinite(lu):
        return x, None
    y = x
    for _ in range(3):  # o limitador baixa um pouco o LUFS; corrige em até 3 passadas
        y = limiter(y * 10 ** ((target - lu) / 20), peak_db)
        lu = loudness(y, sr)
        if abs(lu - target) < .3:
            break
    return y, lu


def mix(tl, voz, sr_voz):
    dur = tl["dur"]
    n = int(dur * SR)
    vo = signal.resample_poly(voz, SR, sr_voz) if sr_voz != SR else voz
    vo = voice_chain(vo)
    VO = np.zeros(n); VO[: min(n, len(vo))] = vo[:n]
    music = drone(dur)
    duck = ducking(VO, depth=tl.get("trilha_duck", .6))
    sfx = auto_sfx(tl, dur)
    m = VO + music * tl.get("trilha_ganho", .16) * duck + sfx * .6
    m = m / (np.max(np.abs(m)) + 1e-9) * .89
    return np.stack([m, m], 1)
