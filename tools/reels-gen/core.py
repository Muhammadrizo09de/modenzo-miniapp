import math, subprocess, numpy as np, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", s)
    return _fc[k]

EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=EMO, embedded_color=True, anchor="mm")
        bb = im.getbbox() or (0, 0, 1, 1)
        im = im.crop(bb)
        r = size / max(im.size)
        _ec[k] = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return _ec[k]

NAVY = (9, 18, 42); NAVY2 = (18, 34, 74); MINT = (62, 230, 176); YEL = (255, 200, 61)
RED = (255, 90, 95); WHITE = (245, 248, 255); GREY = (150, 165, 200)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def back_out(t):
    t = clamp(t); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def gradient(top, bot):
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top)[None, None, :]; b = np.array(bot)[None, None, :]
    arr = (a + (b - a) * y).repeat(W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")

def wrap(text, f, maxw):
    out = []
    for para in text.split("\n"):
        words, line = para.split(" "), ""
        for w in words:
            t = (line + " " + w).strip()
            if f.getlength(t) <= maxw or not line:
                line = t
            else:
                out.append(line); line = w
        out.append(line)
    return out

def text_img(text, weight, size, color, maxw=940, align="center", spacing=1.15, stroke=0, stroke_fill=(0, 0, 0)):
    f = font(weight, size)
    lines = wrap(text, f, maxw)
    lh = int(size * spacing)
    w = int(max(f.getlength(l) for l in lines)) + 8 + stroke * 2
    h = lh * len(lines) + int(size * 0.3) + stroke * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        lw = f.getlength(l)
        x = (w - lw) / 2 if align == "center" else 4
        d.text((x + stroke, i * lh + stroke), l, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def pill(w, h, fill, r=None, outline=None, width=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=r if r is not None else h // 2, fill=fill, outline=outline, width=width)
    return im

def paste(canvas, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def glow(im, radius=18, color=None):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(radius))
    g = Image.new("RGBA", im.size, (color or MINT) + (0,)); g.putalpha(a)
    pad = Image.new("RGBA", im.size, (0, 0, 0, 0)); pad.alpha_composite(g); pad.alpha_composite(im)
    return pad

def logo_m(size=260, prog=1.0):
    s = size; pad = 40
    im = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(pad, pad + s), (pad, pad), (pad + s / 2, pad + s * 0.55), (pad + s, pad), (pad + s, pad + s)]
    segs = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, b) for a, b in segs]; tot = sum(L) * prog
    for (a, b), l in zip(segs, L):
        if tot <= 0: break
        k = min(1, tot / l); e = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d.line([a, e], fill=MINT + (255,), width=int(s * 0.12), joint="curve"); tot -= l
    r = s * 0.09
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=NAVY + (255,), outline=MINT + (255,), width=int(s * 0.05))
    return glow(im, 22)

def end_card(c, t, line1, line2, cta):
    """t: seconds since end card start"""
    paste(c, logo_m(230, ease_out(t / 0.7)), W / 2, 640, scale=back_out(t / 0.5))
    paste(c, text_img("MODENZO AI", "Black", 92, WHITE), W / 2, 880, alpha=ease_out((t - .3) / .4))
    paste(c, text_img(line1, "SemiBold", 52, GREY, maxw=900), W / 2, 1010, alpha=ease_out((t - .5) / .4))
    p = pill(820, 130, MINT + (255,))
    pt = text_img("Telegram: @modenzoaibot", "ExtraBold", 54, NAVY)
    p.alpha_composite(pt, ((p.width - pt.width) // 2, (p.height - pt.height) // 2 + 4))
    paste(c, p, W / 2, 1190, scale=back_out((t - .7) / .45), alpha=ease_out((t - .7) / .2))
    paste(c, text_img(line2, "Bold", 58, YEL, maxw=920), W / 2, 1370 + 6 * math.sin(t * 6), alpha=ease_out((t - 1.0) / .4))

class Confetti:
    def __init__(s, n=90, seed=1):
        r = random.Random(seed)
        s.p = [(r.uniform(0, W), r.uniform(-400, -20), r.uniform(-60, 60), r.uniform(300, 700), r.choice([MINT, YEL, RED, WHITE, (160, 120, 255)]), r.uniform(0, 6.28)) for _ in range(n)]
    def draw(s, c, t):
        d = ImageDraw.Draw(c)
        for x, y, vx, vy, col, ph in s.p:
            X = x + vx * t + 30 * math.sin(t * 3 + ph); Y = y + vy * t
            if -20 < Y < H:
                w = 14 * abs(math.cos(t * 5 + ph)) + 3
                d.rectangle((X - w, Y - 7, X + w, Y + 7), fill=col + (255,))

def encode(frames_fn, n, out, audio):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frames_fn(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
