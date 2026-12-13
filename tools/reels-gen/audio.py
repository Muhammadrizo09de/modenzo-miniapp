import numpy as np, wave
SR = 44100

def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def kick(): n = int(.35 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .12)
def hat(): n = int(.06 * SR); x = np.random.randn(n); x = np.diff(np.concatenate([[0], x])); return x * env(n, .001, .015) * .25
def snare(): n = int(.2 * SR); t = np.arange(n) / SR; return (np.random.randn(n) * .5 + np.sin(2 * np.pi * 190 * t) * .5) * env(n, .001, .06) * .6
def whoosh(d=.45):
    n = int(d * SR); x = np.random.randn(n)
    k = np.linspace(0.02, 0.4, n); y = np.zeros(n); acc = 0
    for i in range(n): acc += k[i] * (x[i] - acc); y[i] = acc
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 1.2
def pop(f=880): n = int(.12 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (f + 600 * np.exp(-t * 40)) * t) * env(n, .001, .04) * .5
def ding(f=1318.5):
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t) + .2 * np.sin(2 * np.pi * f * 3 * t)) * env(n, .002, .35) * .35
def note(f, d, v=.18):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * f * t)) * .3 + np.sin(2 * np.pi * f * t) * .7
    return s * env(n, .005, d * .5) * v

def add(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g

def track(dur, bpm=118, whooshes=(), pops=(), dings=(), bass=(45, 45, 41, 43), stop_at=None, tense=False, out="a.wav"):
    np.random.seed(3)
    buf = np.zeros(int(dur * SR) + SR)
    beat = 60 / bpm; t = 0; i = 0
    end = stop_at or dur
    while t < end:
        add(buf, kick(), t, .9 if i % 4 in (0, 2) else 0)
        if i % 4 in (1, 3): add(buf, snare(), t, .5)
        add(buf, hat(), t + beat / 2, 1)
        if tense: add(buf, hat(), t + beat / 4, .6); add(buf, hat(), t + 3 * beat / 4, .6)
        m = bass[(i // 4) % len(bass)]
        add(buf, note(440 * 2 ** ((m - 69) / 12), beat * .9, .16), t)
        t += beat; i += 1
    for w in whooshes: add(buf, whoosh(), max(0, w - .3), .35)
    for p in pops: add(buf, pop(), p, .7)
    for d in dings: add(buf, ding(), d, 1)
    buf = buf[:int(dur * SR)]
    fade = int(.4 * SR); buf[-fade:] *= np.linspace(1, 0, fade)
    buf = np.tanh(buf * 1.1) * .8
    data = (buf * 32767).astype(np.int16)
    with wave.open(out, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
