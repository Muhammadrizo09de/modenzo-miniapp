import numpy as np, wave, sys
SR = 44100; DUR = 41.5
rng = np.random.default_rng(7)
N = int(DUR * SR); mus = np.zeros((N, 2)); sfx = np.zeros((N, 2))

def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def lp(x, k):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y
def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf) or i < 0: return
    x = x[:len(buf) - i]
    l, r = np.sqrt(.5 * (1 - pan)), np.sqrt(.5 * (1 + pan))
    if x.ndim == 1: buf[i:i + len(x), 0] += x * g * l * 1.41; buf[i:i + len(x), 1] += x * g * r * 1.41
    else: buf[i:i + len(x)] += x * g
def hz(m): return 440 * 2 ** ((m - 69) / 12)

def kick():
    n = int(.45 * SR); t = np.arange(n) / SR; f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .16) * 1.0
def hat(o=False):
    n = int((.18 if o else .05) * SR); x = rng.standard_normal(n); x = np.diff(np.concatenate([[0], x]))
    return x * env(n, .001, .06 if o else .012) * .22
def clap():
    n = int(.25 * SR); x = rng.standard_normal(n); x = lp(x, .5) - lp(x, .05)
    e = env(n, .001, .07); return x * e * .55
def pad(ms, d):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for m in ms:
        for det, ch in ((-.08, 0), (.08, 1), (0, 0), (0, 1)):
            f = hz(m) * (1 + det / 100 * 3)
            ph = rng.uniform(0, 6.28)
            saw = 2 * ((f * t + ph / 6.28) % 1) - 1
            out[:, ch] += saw * .05
    a = np.minimum(1, t / .6) * np.minimum(1, (d - t) / .5)
    for ch in (0, 1): out[:, ch] = lp(out[:, ch], .06) * a
    return out
def bass(m, d):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    x = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)
    return x * env(n, .005, d * .7) * .45
def pluck(m, d=.3):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * hz(m) * t)) * .5 + np.sin(2 * np.pi * hz(m) * 2 * t) * .5
    return lp(x, .25) * env(n, .002, .09) * .16
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    k = np.linspace(.01, .5, n); y = np.zeros(n); acc = 0
    for i in range(n): acc += k[i] * (x[i] - acc); y[i] = acc
    return y * (t / d) ** 2 * .5
def impact():
    n = int(2.0 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 6)) / SR) * env(n, .001, .6) + lp(rng.standard_normal(n), .2) * env(n, .001, .15) * .6) * .9
def whoosh(d=.5):
    n = int(d * SR); x = rng.standard_normal(n); k = .05 + .3 * np.sin(np.linspace(0, np.pi, n))
    y = np.zeros(n); acc = 0
    for i in range(n): acc += k[i] * (x[i] - acc); y[i] = acc
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * .6
def tick():
    n = int(.03 * SR); return rng.standard_normal(n) * env(n, .0005, .004) * .25
def click():
    n = int(.08 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 2400 * t) * env(n, .0005, .01) + rng.standard_normal(n) * env(n, .0005, .004) * .5) * .6
def chime():
    n = int(1.5 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f, g in ((1318.5, 1), (1975.5, .5), (2637, .3)): x += np.sin(2 * np.pi * f * t) * g
    return x * env(n, .002, .4) * .18

BPM = 100; b = 60 / BPM; bar = 4 * b
chords = [([57, 60, 64], 45), ([53, 57, 60], 41), ([48, 52, 55], 36), ([55, 59, 62], 43)]  # Am F C G
t = 0.0; i = 0
while t < DUR - .5:
    ch, bm = chords[i % 4]
    add(mus, pad(ch + [ch[0] + 12], bar + .4), t, 1.0)
    intro = t < 12.8; outro = t > 35.5
    if not intro:
        for k in range(4):
            add(mus, kick(), t + k * b, .85 if k in (0, 2) else .0)
            if k in (1, 3): add(mus, clap(), t + k * b, .5)
            add(mus, hat(), t + k * b + b / 2, 1, .3)
            add(mus, hat(), t + k * b + b / 4, .5, -.3); add(mus, hat(), t + k * b + 3 * b / 4, .5, -.3)
            add(mus, bass(bm, b * .9), t + k * b, 1)
            add(mus, bass(bm, b * .4), t + k * b + b / 2, .6)
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
        for k in range(8): add(mus, pluck(arp[k % 4]), t + k * b / 2, 1, (-.4 if k % 2 else .4))
    else:
        add(mus, kick(), t, .5)
        for k in range(8): add(mus, pluck([ch[0] + 12, ch[2] + 12][k % 2], .25), t + k * b / 2, .5, (-.3 if k % 2 else .3))
    t += bar; i += 1

add(sfx, riser(2.6), 10.2, .9)
add(sfx, impact(), 12.95, 1.0)
for tt in (2.35, 5.3, 10.2, 15.0, 18.0, 21.2, 22.2, 23.2, 24.2, 25.35, 29.4, 32.3, 35.6):
    add(sfx, whoosh(), tt - .25, .5)
for k in range(37): add(sfx, tick(), 10.5 + k * 2.0 / 37, .8, rng.uniform(-.3, .3))
add(sfx, click(), 31.25, 1.0); add(sfx, chime(), 31.3, .9)
add(sfx, chime(), 19.6, .5)
add(sfx, impact(), 35.6, .5)

# voice + ducking
with wave.open(sys.argv[1]) as w:
    sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
vo = np.zeros(N); vo[:min(N, len(v))] = v[:N]
e = np.abs(vo); win = int(.12 * SR); e = np.convolve(e, np.ones(win) / win, mode="same")
duck = 1 - .55 * np.clip(e / (e.max() * .25), 0, 1)
duck = np.convolve(duck, np.ones(int(.08 * SR)) / int(.08 * SR), mode="same")
mus *= duck[:, None] * .55
mix = mus + sfx * .8
mix[:, 0] += vo * 1.0; mix[:, 1] += vo * 1.0
fo = int(1.2 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
mix /= max(1e-6, np.abs(mix).max() / .9)
with wave.open(sys.argv[2], "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok")
