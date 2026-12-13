"""Modenzo AI neon launch video (16:10) in the style of the 'Unbound' launch reel."""
import sys, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1200, 30
DUR = 40.0
SP = "/tmp/claude-0/-home-claude-modenzo-miniapp/93328cb5-f37b-59c7-b702-0fddfcc3caaf/scratchpad/"
UD = SP + "ui/"
FD = "/usr/share/fonts/opentype/inter/"
BLUE = (59, 91, 255); LBLUE = (143, 163, 255); CYAN = (120, 200, 255); WHITE = (255, 255, 255); BGc = (4, 5, 14)
MINT = (61, 220, 151); RED = (255, 95, 95)
MO = 3.84                                   # music offset in the track
BEAT = 60 / 94.0; B0 = 4.34 - MO            # first beat in video time

def snap(t):  # nearest half-beat at or before t (within 0.33 s)
    k = math.floor((t - B0) / (BEAT / 2)); return B0 + k * BEAT / 2

_f = {}
def F(w, s):
    k = (w, s)
    if k not in _f: _f[k] = ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)
    return _f[k]
def cl(x, a=0., b=1.): return max(a, min(b, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def bo(t):
    t = cl(t); c1 = 1.4; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def place(c, im, cx, cy, s=1.0, a=1.0):
    if a <= 0.004 or s <= 0.01: return
    w, h = im.size; dw, dh = w * s, h * s
    left, top = cx - dw / 2, cy - dh / 2
    ix, iy = math.floor(left), math.floor(top); fx, fy = left - ix, top - iy
    ow, oh = int(math.ceil(dw)) + 2, int(math.ceil(dh)) + 2
    x0, y0 = max(0, ix), max(0, iy); x1, y1 = min(W, ix + ow), min(H, iy + oh)
    if x1 <= x0 or y1 <= y0: return
    ox, oy = x0 - ix, y0 - iy
    out = im.transform((x1 - x0, y1 - y0), Image.AFFINE, (1 / s, 0, (ox - fx) / s, 0, 1 / s, (oy - fy) / s), resample=Image.BICUBIC)
    if a < 1: out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    c.alpha_composite(out, (x0, y0))

def persp_coeffs(src, dst):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def tilt_place(c, im, cx, cy, s, ry=0.0, rx=0.0, a=1.0):
    """fake 3D: rotate around Y (ry, -1..1) and X (rx) by warping corners"""
    w, h = im.width * s, im.height * s
    dy = h * .18 * ry; dx = w * .12 * rx
    pts = [(cx - w / 2 + dx, cy - h / 2 + dy), (cx + w / 2 - dx, cy - h / 2 - dy), (cx + w / 2 + dx, cy + h / 2 + dy), (cx - w / 2 - dx, cy + h / 2 - dy)]
    # y-rotation: right edge shorter when ry>0
    pts = [(cx - w / 2 * (1 - .06 * ry), cy - h / 2 * (1 + .12 * ry) + dx * 0), (cx + w / 2 * (1 - .06 * ry), cy - h / 2 * (1 - .12 * ry)),
           (cx + w / 2 * (1 - .06 * ry), cy + h / 2 * (1 - .12 * ry)), (cx - w / 2 * (1 - .06 * ry), cy + h / 2 * (1 + .12 * ry))]
    if rx:
        pts = [(pts[0][0] + w * .1 * rx, pts[0][1]), (pts[1][0] - w * .1 * rx, pts[1][1]), (pts[2][0], pts[2][1]), (pts[3][0], pts[3][1])]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = int(max(0, min(xs))), int(max(0, min(ys))); x1, y1 = int(min(W, max(xs))) + 1, int(min(H, max(ys))) + 1
    if x1 <= x0 or y1 <= y0: return
    dst = [(p[0] - x0, p[1] - y0) for p in pts]; src = [(0, 0), (im.width, 0), (im.width, im.height), (0, im.height)]
    out = im.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, persp_coeffs(src, dst), resample=Image.BICUBIC)
    if a < 1: out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    c.alpha_composite(out, (x0, y0))

def glowed(im, rad, col=BLUE, k=1.0):
    g = im.getchannel("A").filter(ImageFilter.GaussianBlur(rad)).point(lambda v: int(min(255, v * k * 1.8)))
    gl = Image.new("RGBA", im.size, col + (0,)); gl.putalpha(g)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(gl); out.alpha_composite(im); return out
def padim(im, p):
    o = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o
def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    o = im.convert("RGBA"); o.putalpha(m); return o
def timg(text, size, col=WHITE, w="SemiBold"):
    f = F(w, size); bb = f.getbbox(text)
    im = Image.new("RGBA", (bb[2] + 24, int(size * 1.3)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, int(size * .08)), text, font=f, fill=col + (255,)); return im
def gtext(text, size, w="SemiBold"):
    return glowed(padim(timg(text, size, WHITE, w), 40), 18, BLUE, .55)

def blob(rx, ry, col, a):
    im = Image.new("RGBA", (int(rx * 2.6), int(ry * 2.6)), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((im.width / 2 - rx, im.height / 2 - ry, im.width / 2 + rx, im.height / 2 + ry), fill=col + (a,))
    return im.filter(ImageFilter.GaussianBlur(min(rx, ry) * .55))

def neon_card(path, width, crop=None):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    im = rounded(im, 26); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 26, outline=LBLUE + (255,), width=4)
    return glowed(padim(im, 70), 26, BLUE, .9)

def mglyph(s, prog=1.0, col=WHITE, w=None):
    pad = int(s * .3); im = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y): return (pad + x / 100 * s, pad + y / 100 * s)
    w = w or int(s * .085)
    pts = [P(26, 58.6), P(26, 33), P(30.6, 30.6), P(50, 48), P(69.4, 30.6), P(74, 33), P(74, 58.6)]
    segs = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, b) for a, b in segs]; tot = sum(L) * prog; dr = [pts[0]]
    for (a, b), l in zip(segs, L):
        if tot <= 0: break
        k = min(1, tot / l); dr.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); tot -= l
    if len(dr) > 1:
        d.line(dr, fill=col + (255,), width=w, joint="curve")
        for p in dr: d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col + (255,))
    if prog > .05:
        r1 = s * .055; c1 = P(26, 68); d.ellipse((c1[0] - r1, c1[1] - r1, c1[0] + r1, c1[1] + r1), outline=col + (255,), width=int(s * .04))
    if prog > .97:
        r2 = s * .065; c2 = P(74, 68); d.ellipse((c2[0] - r2, c2[1] - r2, c2[0] + r2, c2[1] + r2), fill=col + (255,))
    return im

print("assets", flush=True)
A = {}
A["feed"] = neon_card(UD + "feed.png", 1100)
A["needs"] = neon_card(UD + "needs.png", 1000)
A["loads"] = neon_card(UD + "loadtable.png", 1500)
A["dec"] = neon_card(UD + "decision.png", 1300, crop=(0, 0, 1650, 753))
A["map"] = neon_card(UD + "map.png", 1500)
A["ai"] = neon_card(UD + "ai_summary.png", 1000)
A["todos"] = neon_card(UD + "todos.png", 1400)
A["gross"] = neon_card(UD + "gross.png", 1300)
A["floor"] = blob(1100, 260, BLUE, 230); A["floor2"] = blob(700, 160, (150, 170, 255), 200)
A["orb"] = blob(420, 420, BLUE, 120)
A["streak"] = blob(900, 70, (120, 150, 255), 160)

def bg(t, floor=1.0, streak=None):
    c = Image.new("RGBA", (W, H), BGc + (255,))
    if floor > 0:
        place(c, A["floor"], W / 2 + 60 * math.sin(t * .6), H + 80 - 60 * floor, 1, .9 * floor)
        place(c, A["floor2"], W / 2, H + 40 - 40 * floor, 1, .8 * floor)
    place(c, A["orb"], W * .15 + 80 * math.sin(t * .4), H * .25, 1, .35)
    if streak is not None and 0 <= streak <= 1:
        s = A["streak"].rotate(-18, expand=True, resample=Image.BICUBIC)
        place(c, s, -400 + (W + 800) * streak, H * .4, 1, math.sin(streak * math.pi) * .9)
    return c

def underline(c, cx, y, w, p, a=1.0):
    if p <= 0: return
    ln = Image.new("RGBA", (int(w) + 80, 60), (0, 0, 0, 0))
    ImageDraw.Draw(ln).rounded_rectangle((40, 26, 40 + w * p, 34), 4, fill=(200, 210, 255, 255))
    place(c, glowed(ln, 14, BLUE, 1.2), cx - w / 2 + (w + 80) / 2 - 40, y, 1, a)

def reveal_text(c, t, t0, text, size, cx, cy, out=None, w="SemiBold", glow_line=False):
    p = eo((t - t0) / .45); a = p * (1 if out is None else 1 - eo((t - out) / .2))
    if a <= 0: return
    im = gtext(text, size, w); cw = int(im.width * eo((t - t0) / .5))
    if cw < 2: return
    crop = im.crop((0, 0, cw, im.height))
    place(c, crop, cx - im.width / 2 + cw / 2, cy, 1, a)
    if glow_line: underline(c, cx, cy + size * .75, im.width - 80, eo((t - t0 - .15) / .5), a)

def cursor():
    im = Image.new("RGBA", (70, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(6, 4), (6, 66), (22, 52), (34, 80), (45, 75), (33, 49), (55, 49)], fill=(255, 255, 255, 255), outline=(20, 20, 40, 255))
    return im
CUR = cursor()
def ripple(c, x, y, t, t0):
    q = (t - t0) / .5
    if 0 < q < 1:
        r = Image.new("RGBA", (240, 240), (0, 0, 0, 0)); ImageDraw.Draw(r).ellipse((10, 10, 230, 230), outline=LBLUE + (255,), width=10)
        place(c, glowed(r, 10), x, y, .2 + 1.0 * eo(q), 1 - q)

def pill(text, size, glow=True):
    f = F("SemiBold", size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + size * 2.4), int(size * 2.1)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.height // 2, fill=(12, 16, 40, 255), outline=LBLUE + (255,), width=4)
    d.text((im.width / 2, im.height / 2), text, font=f, fill=WHITE + (255,), anchor="mm")
    return glowed(padim(im, 40), 22, BLUE, 1.0) if glow else im

# -------- timeline (scene starts snapped to the beat) --------
TS = {k: snap(v) for k, v in dict(B=3.4, C=5.4, D=6.9, E=11.0, F=13.9, G=17.4, Hm=20.6, I=24.4, J=27.6, K=29.6, L=33.6, M=36.8).items()}
TB, TC, TD, TE, TF, TG, TH, TI, TJ, TK, TL, TM = [TS[k] for k in "B C D E F G Hm I J K L M".split()]

def frame(t):
    # A: question
    if t < TB:
        fl = eo((t - .6) / 1.2); c = bg(t, fl)
        reveal_text(c, t, .9, "What if your dispatch", 92, W / 2, 520, out=TB - .25)
        reveal_text(c, t, 2.0, "could run itself?", 92, W / 2, 640, out=TB - .25)
        return c
    # B: logo reveal
    if t < TC:
        lt = t - TB; c = bg(t, 1.0 - .6 * eo(lt / .4))
        p = eio(lt / 1.0)
        g = glowed(padim(mglyph(260, p), 30), 26, BLUE, 1.0)
        sh = -260 * eo((lt - 1.0) / .4)
        place(c, g, W / 2 + sh, 560, 1, 1)
        if lt > 1.0:
            tx = gtext("Modenzo AI", 130, "Bold"); q = eo((lt - 1.0) / .45); cw = int(tx.width * q)
            if cw > 2: place(c, tx.crop((0, 0, cw, tx.height)), W / 2 + sh + 150 + cw / 2, 565, 1, q)
        return c
    # C: glowing button + click
    if t < TD:
        lt = t - TC; c = bg(t, .6, streak=lt / (TD - TC))
        b = pill("Start shift  →", 48)
        place(c, b, W / 2, 600, bo(lt / .35) * (1 + .04 * math.exp(-((lt - .9) / .08) ** 2)))
        m = eio((lt - .2) / .6); px = W * .75 + (W / 2 + 120 - W * .75) * m; py = 900 + (615 - 900) * m
        place(c, CUR, px + 25, py + 35, 1, eo(lt / .2))
        ripple(c, px, py, t, TC + .9)
        if lt > 1.0: c.alpha_composite(Image.new("RGBA", (W, H), LBLUE + (int(200 * eo((lt - 1.0) / .4)),)))
        return c
    # D: UI cards tilting (feed, needs)
    if t < TE:
        lt = t - TD; c = bg(t, .8, streak=(lt % 2.0) / 2.0)
        if lt < 2.1:
            ry = .9 - 1.0 * eio(lt / 2.1)
            tilt_place(c, A["feed"], W / 2 + 60 - 140 * eio(lt / 2.1), 620, .95 + .08 * eio(lt / 2.1), ry, 0, eo(lt / .3))
        else:
            q = lt - 2.1; ry = -.8 + .9 * eio(q / 1.9)
            tilt_place(c, A["needs"], W / 2 - 60 + 120 * eio(q / 1.9), 620, 1.0, ry, 0, eo(q / .25))
        return c
    # E: hours -> seconds
    if t < TF:
        lt = t - TE; c = bg(t, 1.0)
        if t < TE + 1.45:
            reveal_text(c, t, TE + .05, "What used to take hours", 100, W / 2, 560, out=TE + 1.3, glow_line=True)
        else:
            reveal_text(c, t, TE + 1.5, "now takes seconds", 110, W / 2, 560, glow_line=True, w="Bold")
        return c
    # F: load board, zoom to late
    if t < TG:
        lt = t - TF; c = bg(t, .7)
        z = eio((lt - .6) / 1.8); card = A["loads"]
        s = .95 + .55 * z
        fx = 70 + 1453 * 1500 / 2360; fy = 70 + 150 * 1500 / 2360
        cx = W / 2 - (fx - card.width / 2) * s * z; cy = 640 - (fy - card.height / 2) * s * z * .85
        tilt_place(c, card, cx, cy, s, .5 * (1 - eio(lt / 1.2)), 0, eo(lt / .3))
        if lt > 2.2:
            gx = cx + (70 + 1800 * 1500 / 2360 - card.width / 2) * s; gy = cy + (70 + 192 * 1500 / 2360 - card.height / 2) * s
            box = Image.new("RGBA", (int(330 * s) + 40, int(90 * s) + 40), (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((20, 20, 20 + 330 * s, 20 + 90 * s), 18, outline=RED + (255,), width=6)
            place(c, glowed(box, 14, RED, 1.0), gx, gy, 1, eo((lt - 2.2) / .25) * (.75 + .25 * math.sin(t * 10)))
        return c
    # G: decision, tap send
    if t < TH:
        lt = t - TG; c = bg(t, .8, streak=lt / (TH - TG))
        card = A["dec"]; s = .95; cx, cy = W / 2, 620
        tilt_place(c, card, cx, cy, s, -.6 * (1 - eio(lt / 1.0)), 0, eo(lt / .3))
        bx = cx + (70 + 443 * 1300 / 1650 - card.width / 2) * s; by = cy + (70 + 524 * 1300 / 1650 - card.height / 2) * s
        m = eio((lt - .6) / .9); place(c, CUR, 1500 + (bx - 1500) * m + 25, 1050 + (by - 1050) * m + 35, 1, eo(lt / .3))
        ripple(c, bx, by, t, TG + 1.6)
        if lt > 1.65:
            place(c, pill("Update sent ✓".replace(" ✓", ""), 40), bx + 60, by - 170, bo((lt - 1.65) / .35))
        return c
    # H: map
    if t < TI:
        lt = t - TH; c = bg(t, .9)
        ry = -.9 + 1.4 * eio(lt / (TI - TH))
        tilt_place(c, A["map"], W / 2, 620, 1.0 + .08 * eio(lt / 3.8), ry, .3 * (1 - eio(lt / 1.5)), eo(lt / .3))
        return c
    # I: Every feature / carefully engineered
    if t < TJ:
        lt = t - TI; c = bg(t, 1.0)
        if lt < 1.6:
            place(c, gtext("Every", 110, "Bold"), W / 2 - 520, 600, 1, eo(lt / .3))
            place(c, gtext("Feature", 110, "Bold"), W / 2 + 520, 600, 1, eo((lt - .3) / .3))
            k = eio(lt / 1.6); tilt_place(c, A["gross"], W / 2 + 900 - 1800 * k, 610, .45, .8 - 1.6 * k, 0, 1)
        else:
            reveal_text(c, t, TI + 1.65, "Carefully engineered", 104, W / 2, 560, glow_line=True)
            reveal_text(c, t, TI + 2.2, "for dispatchers", 64, W / 2, 690)
        return c
    # J: logo with circuit lines
    if t < TK:
        lt = t - TJ; c = bg(t, .6)
        d = ImageDraw.Draw(c); p = eio(lt / 1.2)
        for sx, sy, ex, ey in ((W / 2 - 140, 600, 240, 600), (W / 2 + 140, 600, W - 240, 600), (W / 2, 470, W / 2, 200), (W / 2, 730, W / 2, 1000),
                               (W / 2 - 140, 600, 380, 300), (W / 2 + 140, 600, W - 380, 900)):
            mx = sx + (ex - sx) * p; my = sy + (ey - sy) * p
            ln = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(ln); ld.line((sx, sy, mx, my), fill=LBLUE + (255,), width=4)
            c.alpha_composite(glowed(ln, 8, BLUE, 1.0))
            if p > .95:
                nd = Image.new("RGBA", (140, 90), (0, 0, 0, 0)); ImageDraw.Draw(nd).rounded_rectangle((0, 0, 139, 89), 18, fill=(14, 18, 44, 255), outline=LBLUE + (255,), width=3)
                place(c, glowed(padim(nd, 20), 12), ex, ey, bo((lt - 1.15) / .3))
        ic = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); ImageDraw.Draw(ic).rounded_rectangle((0, 0, 259, 259), 64, fill=(10, 14, 40, 255), outline=LBLUE + (255,), width=5)
        g = mglyph(190); ic.alpha_composite(g, (130 - g.width // 2, 130 - g.height // 2))
        place(c, glowed(padim(ic, 50), 30, BLUE, 1.0), W / 2, 600, bo(lt / .35) * (1 + .03 * math.sin(lt * 6)))
        return c
    # K: bringing your whole fleet into one window + search pill
    if t < TL:
        lt = t - TK; c = bg(t, 1.0)
        if lt < 2.0:
            reveal_text(c, t, TK + .05, "Your whole fleet,", 96, W / 2, 520, out=TK + 1.85)
            reveal_text(c, t, TK + .7, "in one window", 96, W / 2, 640, out=TK + 1.85, glow_line=True)
        else:
            q = lt - 2.0
            pl = Image.new("RGBA", (1300, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
            d.rounded_rectangle((0, 0, 1299, 149), 75, fill=(10, 14, 40, 255), outline=LBLUE + (255,), width=4)
            g = mglyph(80); pl.alpha_composite(g, (40, 75 - g.height // 2))
            txt = "Truck 2080  ·  Barstow, CA  ·  62 mph  ·  ETA 17:05"
            n = int(cl(q / 1.2) * len(txt)); d.text((170, 75), txt[:n], font=F("SemiBold", 44), fill=WHITE + (255,), anchor="lm")
            d.rounded_rectangle((1100, 40, 1260, 110), 35, fill=MINT + (255,)); d.text((1180, 75), "On time", font=F("Bold", 28), fill=(6, 36, 26, 255), anchor="mm")
            place(c, glowed(padim(pl, 50), 26, BLUE, 1.0), W / 2, 600, .6 + .4 * bo(q / .4))
        return c
    # L: Track. Update. Deliver.
    if t < TM:
        lt = t - TL; c = bg(t, .8)
        words = [("Track.", -.2), ("Update.", .6), ("Deliver.", 1.4)]
        f = F("Bold", 120); total = sum(f.getlength(w) for w, _ in words) + 2 * 60; x = W / 2 - total / 2
        for wd, dt in words:
            ww = f.getlength(wd)
            if lt > dt + .25: place(c, gtext(wd, 120, "Bold"), x + ww / 2 + 12, 600, .9 + .1 * bo((lt - dt - .25) / .3), eo((lt - dt - .25) / .2))
            x += ww + 60
        return c
    # M: end card
    lt = t - TM; c = bg(t, 1.0)
    g = glowed(padim(mglyph(200), 30), 26, BLUE, 1.0)
    place(c, g, W / 2 - 330, 520, bo(lt / .35))
    place(c, gtext("Modenzo AI", 120, "Bold"), W / 2 + 160, 525, 1, eo((lt - .2) / .3))
    place(c, pill("Start free in Telegram  ·  @modenzoaibot", 40), W / 2, 760, bo((lt - .9) / .4))
    if t > DUR - 1.0: c.alpha_composite(Image.new("RGBA", (W, H), BGc + (int(255 * eo((t - (DUR - 1.0)) / 1.0)),)))
    return c

# camera bump on beats + scene flash
CUTS = [TB, TC, TD, TE, TF, TG, TH, TI, TJ, TK, TL, TM]
def post(c, t):
    k = math.floor((t - B0) / BEAT); tb = B0 + k * BEAT
    s = 1.0
    if t >= tb and k >= 0: s += (.014 if k % 4 == 0 else .006) * math.exp(-(t - tb) / .1)
    for cu in CUTS:
        d = t - cu
        if 0 <= d < .25: s += .06 * (1 - eo(d / .25))
        if -.12 < d < .2:
            c = c.copy(); c.alpha_composite(Image.new("RGBA", (W, H), LBLUE + (int(110 * math.exp(-abs(d) / .06)),)))
    if s > 1.002:
        cc = Image.new("RGBA", (W, H), BGc + (255,)); place(cc, c, W / 2, H / 2, s); return cc
    return c

if __name__ == "__main__":
    if sys.argv[1] == "times":
        print(json.dumps({k: round(v, 3) for k, v in TS.items()}))
    elif sys.argv[1] == "preview":
        for tt in map(float, sys.argv[2:]): post(frame(tt), tt).convert("RGB").save(SP + f"gen/gl_{tt}.jpg", quality=80)
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(min(b, DUR) * FPS))):
            t = i / FPS; pr.stdin.write(post(frame(t), t).convert("RGB").tobytes())
        pr.stdin.close(); pr.wait()
