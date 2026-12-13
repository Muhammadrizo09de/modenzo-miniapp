"""Modenzo AI motion design (16:10), structure after the 'Amazon motion design' reel: logo -> app icon -> phone -> 3D map -> 3D truck -> logo."""
import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1200, 30
BEAT = 60 / 93.0
DUR = 56 * BEAT
SP = "/tmp/claude-0/-home-claude-modenzo-miniapp/93328cb5-f37b-59c7-b702-0fddfcc3caaf/scratchpad/"
MOB = SP + "mob/"
FD = "/usr/share/fonts/opentype/inter/"
G = (61, 220, 151); GD = (20, 148, 95); INK = (17, 23, 20); MUT = (110, 120, 115); BG = (246, 247, 244)
WHITE = (255, 255, 255); RED = (226, 72, 60); BLUE = (64, 120, 255)

def b(n): return n * BEAT
_f = {}
def F(w, s):
    k = (w, s)
    if k not in _f: _f[k] = ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)
    return _f[k]
def cl(x, a=0., c=1.): return max(a, min(c, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def bo(t):
    t = cl(t); c1 = 1.5; c3 = c1 + 1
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

def blurx(im, amt):
    if amt <= .02: return im
    k = int(2 + amt * 50); a = np.asarray(im).astype(np.float32)
    pad = np.pad(a, ((0, 0), (k, k), (0, 0))); cs = np.cumsum(pad, axis=1)
    return Image.fromarray(np.clip(((cs[:, 2 * k:] - cs[:, :-2 * k]) / (2 * k))[:, :a.shape[1]], 0, 255).astype(np.uint8), "RGBA")
def blury(im, amt):
    return blurx(im.transpose(Image.TRANSPOSE), amt).transpose(Image.TRANSPOSE) if amt > .02 else im

def timg(text, size, col, w="Bold"):
    f = F(w, size); bb = f.getbbox(text)
    im = Image.new("RGBA", (bb[2] + 24, int(size * 1.3)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, int(size * .08)), text, font=f, fill=col + (255,)); return im
def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    o = im.convert("RGBA"); o.putalpha(m); return o
def blob(r, col, a):
    s = int(r * 2.8); im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=col + (a,))
    return im.filter(ImageFilter.GaussianBlur(r * .5))
def glowed(im, rad, col=G, k=1.0):
    g = im.getchannel("A").filter(ImageFilter.GaussianBlur(rad)).point(lambda v: int(min(255, v * k * 1.7)))
    gl = Image.new("RGBA", im.size, col + (0,)); gl.putalpha(g)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(gl); out.alpha_composite(im); return out
def padim(im, p):
    o = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o
def shadow(w, h, r, a=90, blur=40):
    im = Image.new("RGBA", (w + 200, h + 200), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((100, 100, 100 + w, 100 + h), r, fill=(0, 0, 0, a)); return im.filter(ImageFilter.GaussianBlur(blur))

def mpath(s, pad, prog=1.0, col=G, width=None):
    """route-M glyph drawn progressively"""
    im = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y): return (pad + x / 100 * s, pad + y / 100 * s)
    w = width or int(s * .09)
    pts = [P(26, 58.6), P(26, 33), P(30.6, 30.6), P(50, 48), P(69.4, 30.6), P(74, 33), P(74, 58.6)]
    segs = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, c) for a, c in segs]; tot = sum(L) * prog; drawn = [pts[0]]
    for (a, c), l in zip(segs, L):
        if tot <= 0: break
        k = min(1, tot / l); e = (a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k); drawn.append(e); tot -= l
    if len(drawn) > 1:
        d.line(drawn, fill=col + (255,), width=w, joint="curve")
        for p in drawn: d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col + (255,))
    if prog > .02:
        r1 = s * .055; c1 = P(26, 68); d.ellipse((c1[0] - r1, c1[1] - r1, c1[0] + r1, c1[1] + r1), outline=col + (255,), width=int(s * .042))
    if prog > .98:
        r2 = s * .065; c2 = P(74, 68); d.ellipse((c2[0] - r2, c2[1] - r2, c2[0] + r2, c2[1] + r2), fill=col + (255,))
    return im

# ---------------- assets ----------------
print("assets", flush=True)
BL1 = blob(520, G, 75); BL2 = blob(460, (120, 190, 255), 55); BL3 = blob(380, (255, 200, 120), 45)
SCR = {k: Image.open(MOB + k + ".png").convert("RGB") for k in ["home", "loads", "updates", "decision"]}
SW, SH = 450, 974   # phone screen size on canvas
def scr(k, scroll=0):
    im = SCR[k]; h = int(im.width * SH / SW)
    y = int(cl(scroll, 0, max(0, im.height - h)))
    return im.crop((0, y, im.width, y + h)).resize((SW, SH), Image.LANCZOS).convert("RGBA")
def phone(screen, tilt=0.0):
    fw, fh = SW + 36, SH + 36
    im = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, fw - 1, fh - 1), 78, fill=(22, 24, 23, 255))
    d.rounded_rectangle((4, 4, fw - 5, fh - 5), 74, outline=(70, 74, 72, 255), width=3)
    im.alpha_composite(rounded(screen, 60), (18, 18))
    d.rounded_rectangle((fw / 2 - 70, 34, fw / 2 + 70, 72), 19, fill=(10, 10, 10, 255))
    if abs(tilt) > .05: im = im.rotate(tilt, resample=Image.BICUBIC, expand=True)
    sh = shadow(im.width - 120, im.height - 120, 80, 80, 45)
    out = Image.new("RGBA", (sh.width, sh.height), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 50))
    out.alpha_composite(im, ((out.width - im.width) // 2, (out.height - im.height) // 2)); return out

# ---------- map texture ----------
rnd = random.Random(11)
MW, MH = 3000, 2400
def build_map():
    im = Image.new("RGB", (MW, MH), (236, 238, 233)); d = ImageDraw.Draw(im)
    # water
    d.polygon([(0, 1700), (700, 1550), (1300, 1800), (2000, 1650), (3000, 1900), (3000, 2400), (0, 2400)], fill=(198, 222, 240))
    xs = [0]; ys = [0]
    while xs[-1] < MW: xs.append(xs[-1] + rnd.choice([150, 170, 190, 210]))
    while ys[-1] < MH: ys.append(ys[-1] + rnd.choice([140, 160, 180]))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x0, y0, x1, y1 = xs[i] + 14, ys[j] + 14, xs[i + 1] - 14, ys[j + 1] - 14
            if y1 > 1600 + 150 * math.sin(i): continue
            if rnd.random() < .08:
                d.rounded_rectangle((x0, y0, x1, y1), 12, fill=(206, 230, 204)); continue
            # buildings with fake height
            for k in range(rnd.choice([1, 2, 2, 3])):
                bw = rnd.randint(40, int((x1 - x0) * .8)); bh = rnd.randint(40, int((y1 - y0) * .8))
                bx = rnd.randint(x0, x1 - bw); by = rnd.randint(y0, y1 - bh); hgt = rnd.randint(8, 22)
                d.rectangle((bx + hgt, by + hgt, bx + bw + hgt, by + bh + hgt), fill=(208, 211, 206))
                d.rectangle((bx, by, bx + bw, by + bh), fill=(250, 250, 248), outline=(220, 222, 218))
    for x in xs: d.line((x, 0, x, MH), fill=(255, 255, 255), width=18)
    for y in ys: d.line((0, y, MW, y), fill=(255, 255, 255), width=18)
    return im, xs, ys
MAP, MXS, MYS = build_map()
MPAD = 1400
_mp = Image.new("RGB", (MW + 2 * MPAD, MH + 2 * MPAD), (236, 238, 233)); _mp.paste(MAP, (MPAD, MPAD)); MAPP = _mp
# route along streets
def route():
    pts = []; x = MXS[3]; y = MYS[3]; pts.append((x, y))
    xi, yi = 3, 3
    for k in range(9):
        if k % 2 == 0: xi = min(xi + rnd.choice([1, 2]), len(MXS) - 4); x = MXS[xi]
        else: yi = min(yi + 1, 8); y = MYS[yi]
        pts.append((x, y))
    return pts
RT = route()
RL = [math.dist(a, c) for a, c in zip(RT[:-1], RT[1:])]; RTOT = sum(RL)
def rpos(p):
    d = p * RTOT
    for (a, c), l in zip(zip(RT[:-1], RT[1:]), RL):
        if d <= l: k = d / l; return (a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k), math.atan2(c[1] - a[1], c[0] - a[0])
        d -= l
    return RT[-1], 0
STOPS = [.33, .66, 1.0]

def persp_coeffs(src, dst):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def map_frame(p, zoom=1.0, tilt=1.0):
    (tx, ty), ang = rpos(p)
    cw, ch = 1500 / zoom, 940 / zoom
    x0, y0 = tx - cw / 2, ty - ch * .55
    crop = MAPP.crop((int(x0) + MPAD, int(y0) + MPAD, int(x0 + cw) + MPAD, int(y0 + ch) + MPAD)).convert("RGBA")
    k = crop.width / cw; d = ImageDraw.Draw(crop)
    def M(px, py): return ((px - x0) * k, (py - y0) * k)
    pts = [M(*q) for q in RT]
    d.line(pts, fill=(160, 205, 255, 255), width=int(34 * k), joint="curve")
    d.line(pts, fill=BLUE + (255,), width=int(20 * k), joint="curve")
    # travelled part
    tr = [RT[0]]; dd = p * RTOT
    for (a, c), l in zip(zip(RT[:-1], RT[1:]), RL):
        if dd >= l: tr.append(c); dd -= l
        else: tr.append((a[0] + (c[0] - a[0]) * dd / l, a[1] + (c[1] - a[1]) * dd / l)); break
    if len(tr) > 1: d.line([M(*q) for q in tr], fill=(150, 160, 175, 255), width=int(20 * k), joint="curve")
    for sp in STOPS:
        (sx, sy), _ = rpos(sp); X, Y = M(sx, sy); r = 22 * k
        done = p >= sp - .005
        d.ellipse((X - r, Y - r, X + r, Y + r), fill=(GD if done else WHITE) + (255,), outline=(GD if done else RED) + (255,), width=int(7 * k))
    # perspective tilt
    t = .22 * tilt
    src = [(0, 0), (crop.width, 0), (crop.width, crop.height), (0, crop.height)]
    dst = [(W * t, 0), (W * (1 - t), 0), (W * 1.12, H), (-W * .12, H)]
    co = persp_coeffs(src, dst)
    out = crop.transform((W, H), Image.PERSPECTIVE, co, resample=Image.BICUBIC)
    bgc = Image.new("RGBA", (W, H), (236, 238, 233, 255)); bgc.alpha_composite(out)
    # haze at top
    hz = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hz)
    for i in range(260): hd.line((0, i, W, i), fill=(246, 247, 244, int(255 * (1 - i / 260) ** 1.5)))
    bgc.alpha_composite(hz)
    # truck marker at projected position
    X, Y = M(tx, ty); den = co[6] * 0 + 1
    # invert: find dst point for src (X,Y) by solving forward mapping numerically
    fw = persp_coeffs(dst, src)
    a, b_, c, d2, e, f, g, h = fw; den = g * X + h * Y + 1
    sx, sy = (a * X + b_ * Y + c) / den, (d2 * X + e * Y + f) / den
    return bgc, (sx, sy), ang

def truck_marker(ang):
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((60, 60, 160, 160), fill=INK + (255,), outline=WHITE + (255,), width=8)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(110 + 34 * ca, 110 + 34 * sa), (110 - 22 * ca + 20 * sa, 110 - 22 * sa - 20 * ca), (110 - 10 * ca, 110 - 10 * sa), (110 - 22 * ca - 20 * sa, 110 - 22 * sa + 20 * ca)]
    d.polygon(pts, fill=G + (255,))
    return glowed(im, 16, G, .6)

def info_card(n_left, delivered, p):
    w, h = 560, 760; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 44, fill=(255, 255, 255, 250), outline=(225, 230, 227, 255), width=2)
    lg = mpath(56, 6); im.alpha_composite(lg, (36, 30)); d.text((112, 44), "Modenzo AI", font=F("Bold", 34), fill=INK + (255,))
    d.text((40, 130), "Load 1042 · Amazon", font=F("Medium", 30), fill=MUT + (255,))
    if not delivered:
        d.text((40, 180), "Arriving today", font=F("Bold", 50), fill=INK + (255,))
        d.text((40, 270), str(n_left), font=F("Bold", 150), fill=GD + (255,))
        d.text((40 + F("Bold", 150).getlength(str(n_left)) + 20, 360), "stops away" if n_left != 1 else "stop away", font=F("SemiBold", 40), fill=INK + (255,))
    else:
        d.ellipse((40, 190, 100, 250), fill=G + (255,)); d.line((55, 220, 68, 234, 88, 204), fill=WHITE + (255,), width=8)
        d.text((118, 186), "Delivered", font=F("Bold", 56), fill=GD + (255,))
        d.text((40, 290), "On time · 17:02 PST", font=F("SemiBold", 40), fill=INK + (255,))
    d.rounded_rectangle((40, 470, w - 40, 486), 8, fill=(230, 235, 232, 255)); d.rounded_rectangle((40, 470, 40 + (w - 80) * p, 486), 8, fill=G + (255,))
    d.ellipse((40, 540, 120, 620), fill=(232, 245, 238, 255)); d.text((80, 580), "AK", font=F("Bold", 30), fill=GD + (255,), anchor="mm")
    d.text((140, 548), "Akmal R.", font=F("Bold", 34), fill=INK + (255,)); d.text((140, 592), "Truck 2080 · 62 mph", font=F("Medium", 28), fill=MUT + (255,))
    d.text((40, 670), "ETA 17:05 PST", font=F("SemiBold", 32), fill=INK + (255,))
    sh = shadow(w, h, 44, 60, 36); out = Image.new("RGBA", sh.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, 24)); out.alpha_composite(im, (100, 100)); return out

# ---------- isometric truck ----------
def iso(x, y, z, s=60, ox=0, oy=0):
    return (ox + (x - y) * math.cos(math.radians(30)) * s, oy + (x + y) * math.sin(math.radians(30)) * s - z * s)
def shade(c, k): return tuple(int(v * k) for v in c)
def truck_img(wheel_ang=0.0, door=0.0, s=62):
    im = Image.new("RGBA", (1500, 1000), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = 640, 420
    P = lambda x, y, z: iso(x, y, z, s, ox, oy)
    def box(x0, y0, z0, x1, y1, z1, col, top=None):
        d.polygon([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], fill=shade(col, .78) + (255,))   # front (y1)
        d.polygon([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], fill=shade(col, .9) + (255,))    # side (x1)
        d.polygon([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], fill=(top or col) + (255,))
    # shadow
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([P(-.3, -.3, 0), P(9.5, -.3, 0), P(9.5, 2.6, 0), P(-.3, 2.6, 0)], fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im)
    # wheels (side x-faces visible on y=2.3 side -> draw ellipses on front face)
    for wx in (1.1, 2.4, 5.6, 6.9, 8.4):
        cx, cy = P(wx, 2.32, .45); rx, ry = .5 * s * .9, .5 * s * 1.0
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(30, 32, 31, 255))
        d.ellipse((cx - rx * .5, cy - ry * .5, cx + rx * .5, cy + ry * .5), fill=(150, 156, 152, 255))
        for k in range(4):
            a = wheel_ang + k * math.pi / 2; d.line((cx, cy, cx + math.cos(a) * rx * .45, cy + math.sin(a) * ry * .45), fill=(60, 64, 62, 255), width=5)
    # trailer (x 0..6.6), cab (x 6.9..9.2)
    box(0, 0, .55, 6.6, 2.3, 3.3, (250, 251, 249), top=(255, 255, 255))
    # logo on trailer front face
    lg = mpath(150, 10, 1.0, GD); lgw = lg.resize((int(lg.width * 1.0), int(lg.height * .9)))
    q0 = P(1.0, 2.3, 2.9); im.alpha_composite(lgw, (int(q0[0]), int(q0[1]) - 20)); d = ImageDraw.Draw(im)
    t0 = P(3.0, 2.3, 2.15); d.text((t0[0], t0[1]), "MODENZO", font=F("Bold", 44), fill=INK + (255,))
    box(6.9, .1, .55, 9.2, 2.2, 2.6, G, top=shade(G, 1.05) if False else (90, 232, 170))
    d.polygon([P(8.3, 2.2, 1.6), P(9.1, 2.2, 1.6), P(9.1, 2.2, 2.4), P(8.3, 2.2, 2.4)], fill=(30, 40, 36, 255))  # side window
    d.polygon([P(9.2, .3, 1.6), P(9.2, 2.0, 1.6), P(9.2, 2.0, 2.4), P(9.2, .3, 2.4)], fill=(40, 52, 48, 255))   # windshield
    # rear doors at x=0 face (hidden side in this view) -> show opening as light from top
    if door > 0:
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        gd.polygon([P(.3, .3, 3.3), P(6.3, .3, 3.3), P(6.3, 2.0, 3.3), P(.3, 2.0, 3.3)], fill=G + (int(200 * door),))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
        # roof panels sliding open
        k = door
        d.polygon([P(0, 0, 3.3), P(3.3 - 3 * k, 0, 3.3), P(3.3 - 3 * k, 2.3, 3.3), P(0, 2.3, 3.3)], fill=(255, 255, 255, 255), outline=(220, 224, 221, 255))
        d.polygon([P(3.3 + 3 * k, 0, 3.3), P(6.6, 0, 3.3), P(6.6, 2.3, 3.3), P(3.3 + 3 * k, 2.3, 3.3)], fill=(255, 255, 255, 255), outline=(220, 224, 221, 255))
        d.polygon([P(3.3 - 3 * k, .15, 3.31), P(3.3 + 3 * k, .15, 3.31), P(3.3 + 3 * k, 2.15, 3.31), P(3.3 - 3 * k, 2.15, 3.31)], fill=(14, 40, 30, 255))
    return im

# ---------- text ----------
def headline(c, t, t0, l1, l2, x, y, size=96, out=None):
    """two-line headline, left aligned at x; line 2 in green"""
    for i, (txt, col) in enumerate(((l1, INK), (l2, GD))):
        p = (t - t0 - i * .12) / .35
        if p <= 0: continue
        a = eo(p) * (1 if out is None else 1 - eo((t - out) / .2))
        im = timg(txt, size, col)
        im2 = blury(im, (1 - eo(p)) * .8)
        place(c, im2, x + im.width / 2, y + i * size * 1.08 + (1 - eo(p)) * 50, 1, a)

def bg(t):
    c = Image.new("RGBA", (W, H), BG + (255,))
    place(c, BL1, W * .78 + 120 * math.sin(t * .5), H * .25 + 80 * math.cos(t * .4), 1, .8)
    place(c, BL3, W * .18 + 100 * math.cos(t * .45), H * .85, 1, .7)
    place(c, BL2, W * .5 + 200 * math.sin(t * .3), H * 1.05, 1, .6)
    return c

def tap(c, x, y, t, t0):
    q = (t - t0) / .45
    if 0 < q < 1:
        r = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(r).ellipse((10, 10, 210, 210), outline=G + (255,), width=10)
        place(c, r, x, y, .2 + 1.0 * eo(q), 1 - q)
    dot = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); ImageDraw.Draw(dot).ellipse((4, 4, 76, 76), fill=(255, 255, 255, 170), outline=(0, 0, 0, 60), width=3)
    return dot

def toast(text, sub, w=420):
    im = Image.new("RGBA", (w, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 119), 30, fill=(255, 255, 255, 248), outline=(220, 226, 223, 255), width=2)
    d.rounded_rectangle((18, 22, 94, 98), 20, fill=G + (255,)); lg = mpath(56, 6, 1, WHITE); im.alpha_composite(lg, (56 - lg.width // 2, 60 - lg.height // 2))
    d.text((112, 24), text, font=F("Bold", 30), fill=INK + (255,)); d.text((112, 66), sub, font=F("Medium", 24), fill=MUT + (255,)); return im

# ---------------- timeline ----------------
T_LOGO, T_ICON, T_PHONE, T_FIND, T_KNOW, T_TAP, T_ZOOM, T_MAP, T_BOL, T_TRUCK, T_OPEN, T_END = [b(n) for n in (0, 6, 8, 10, 14, 18, 22, 24, 36, 38, 43, 46)]
TXT = "Modenzo AI"

def frame(t):
    c = bg(t)
    # ---- logo build
    if t < T_ICON:
        lt = t
        f = F("Bold", 170); x = W / 2 - (f.getlength(TXT) + 230) / 2 + 230
        place(c, glowed(padim(mpath(220, 30, eio((lt - .1) / 1.4), G), 20), 20, G, .5), x - 140, H / 2, 1, 1)
        for i, ch in enumerate(TXT):
            ti = .5 + i * BEAT / 4; p = (lt - ti) / .35
            cw = f.getlength(ch)
            if p > 0:
                im = timg(ch, 170, INK); place(c, blury(im, (1 - eo(p)) * .9), x + cw / 2 + 12, H / 2 + (1 - eo(p)) * 80 - 4, 1, eo(p))
            x += cw
        if lt > b(4.5):
            q = eo((lt - b(4.5)) / b(1.5)); ov = Image.new("RGBA", (W, H), BG + (int(255 * q),)); c.alpha_composite(ov)
            place(c, glowed(padim(mpath(220, 30), 20), 20, G, .5), W / 2 - 400 * (1 - q) - 140 * (1 - q), H / 2, 1, 1)
        return c
    # ---- app icon
    if t < T_PHONE:
        lt = t - T_ICON
        ic = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(ic).rounded_rectangle((0, 0, 299, 299), 72, fill=INK + (255,))
        lg = mpath(230, 10); ic.alpha_composite(lg, (150 - lg.width // 2, 150 - lg.height // 2))
        ic = glowed(padim(ic, 60), 30, G, .45)
        place(c, shadow(300, 300, 72, 60, 30), W / 2, H / 2 + 40, bo(lt / .45) * .9)
        place(c, ic, W / 2, H / 2 - 30 * math.sin(cl(lt / b(2)) * math.pi), bo(lt / .45) * (1 + .05 * math.sin(lt * 9) * (1 - cl(lt / b(2)))))
        return c
    # ---- phone section
    if t < T_ZOOM + b(2):
        lt = t - T_PHONE
        # phone morph from icon
        m = eo(lt / .45)
        scrk, scroll = "home", 0
        if t >= T_KNOW: scrk = "loads"; scroll = 900 * eio((t - T_KNOW) / b(2))
        if t >= T_TAP: scrk = "decision"; scroll = 380
        s = scr(scrk, scroll); d = ImageDraw.Draw(s)
        # overlays per beat section
        if T_FIND <= t < T_KNOW:
            q = t - T_FIND; n = int(cl((q - .2) / .8) * 4)
            d.rounded_rectangle((18, 64, 432, 112), 18, fill=(255, 255, 255, 255), outline=G + (255,), width=3)
            d.text((54, 74), ("2080"[:n] + ("|" if int(q * 3) % 2 == 0 else "")) or "|", font=F("SemiBold", 28), fill=INK + (255,))
            if q > 1.2:
                pp = eo((q - 1.2) / .3); y0 = 128
                d.rounded_rectangle((18, y0, 432, y0 + 170), 22, fill=(255, 255, 255, int(255 * pp)), outline=(214, 222, 218, int(255 * pp)), width=2)
                d.text((40, y0 + 18), "Truck 2080 · Akmal R.", font=F("Bold", 28), fill=INK + (int(255 * pp),))
                d.text((40, y0 + 62), "Rolling near Barstow, CA", font=F("Medium", 24), fill=MUT + (int(255 * pp),))
                d.text((40, y0 + 104), "● 62 mph · ETA 17:05", font=F("SemiBold", 24), fill=GD + (int(255 * pp),))
        if T_KNOW <= t < T_TAP and t > T_KNOW + b(2):
            pp = eo((t - T_KNOW - b(2)) / .3)
            tst = toast("~45 min late", "Load 1042 · before the broker", 414)
            s.alpha_composite(tst, (18, int(-130 + 170 * pp)))
        tilt = 4 * math.sin(lt * 1.3) * m
        ph = phone(s, tilt)
        px = W / 2 - 330 * eo((t - T_FIND) / .5) if t >= T_FIND else W / 2
        if t >= T_ZOOM:
            z = eio((t - T_ZOOM) / b(2)); sc = (.5 + .5 * m) * (1 + 3.2 * z); px = px + (W / 2 - px) * z
            place(c, ph, px, H / 2 + 20, sc * .98, 1)
            if z > .6:
                mf, pos, ang = map_frame(0.0, 1.0)
                mf.putalpha(int(255 * eo((z - .6) / .4))); c.alpha_composite(mf)
            return c
        place(c, ph, px, H / 2 + 20 + 12 * math.sin(lt * 2), (.4 + .6 * m) * .98, 1)
        # pulse ring around phone on beats of Find/Know sections
        if T_FIND <= t < T_KNOW: headline(c, t, T_FIND + .1, "Find any", "truck.", 980, 470)
        if T_KNOW <= t < T_TAP: headline(c, t, T_KNOW + .1, "Know it", "first.", 980, 470)
        if T_TAP <= t < T_ZOOM:
            headline(c, t, T_TAP + .1, "One tap.", "Sent.", 980, 470)
            # tap on Send (button around y=533/2532 of screen)
            sx = px - SW / 2 + 95; sy = H / 2 + 20 - SH / 2 + 533 / 844 * SH * .98
            if t > T_TAP + b(1.5):
                tap(c, sx, sy, t, T_TAP + b(2))
                place(c, tap(c, sx, sy, t, 99), sx + 6, sy + 6, 1, 1)
            if t > T_TAP + b(2):
                pp = eo((t - T_TAP - b(2)) / .3)
                place(c, toast("Update sent", "Truck 2080 · Load 1042", 460), px + 40, 250 + 30 * (1 - pp), 1.2, pp)
        return c
    # ---- 3D map
    if t < T_BOL:
        lt = t - T_MAP; dur = T_BOL - T_MAP
        delivered_t = b(34) - T_MAP
        p = eio(cl(lt / delivered_t)) if lt < delivered_t else 1.0
        zoom = 1.25 - .25 * eo(lt / 1.5)
        mf, (mx, my), ang = map_frame(p, zoom, 1.0)
        c.alpha_composite(mf)
        place(c, truck_marker(ang), mx, my, 1.0 + .08 * math.sin(lt * 6))
        lbl = timg("2080", 30, WHITE, "Bold"); bub = Image.new("RGBA", (lbl.width + 20, 52), (0, 0, 0, 0))
        ImageDraw.Draw(bub).rounded_rectangle((0, 0, bub.width - 1, 51), 20, fill=INK + (255,)); bub.alpha_composite(lbl, (10, 6))
        place(c, bub, mx + 90, my - 70)
        left = 3 - sum(1 for sp in STOPS if p >= sp - .005)
        card = info_card(left, p >= 1.0, p)
        place(c, card, 420, H / 2 + 20, .95, eo(lt / .4))
        # beat flash when a stop is reached
        for sp in STOPS:
            ts = delivered_t * 0 + None if False else None
        return c
    # ---- BOL card pop
    if t < T_TRUCK:
        lt = t - T_BOL
        mf, (mx, my), ang = map_frame(1.0, 1.0, 1.0); c.alpha_composite(mf)
        place(c, info_card(0, True, 1.0), 420, H / 2 + 20, .95)
        doc = Image.new("RGBA", (380, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(doc)
        d.rounded_rectangle((0, 0, 379, 299), 30, fill=WHITE + (255,), outline=(214, 222, 218, 255), width=2)
        d.rounded_rectangle((30, 30, 150, 190), 12, fill=(240, 243, 241, 255))
        for k in range(6): d.line((50, 60 + k * 20, 130, 60 + k * 20), fill=(190, 198, 194, 255), width=6)
        d.text((175, 40), "BOL", font=F("Bold", 44), fill=INK + (255,)); d.text((175, 100), "Load 1042", font=F("Medium", 28), fill=MUT + (255,))
        d.text((30, 225), "✓ Received", font=F("Bold", 34), fill=GD + (255,))
        place(c, doc, 760, 780, bo(lt / .35) * .95)
        if lt > b(1.2): c.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * eo((lt - b(1.2)) / b(.8))),)))
        return c
    # ---- 3D truck + headline + doors open + logo rises
    if t < T_END:
        lt = t - T_TRUCK
        roll = eo(lt / b(2.5)); x = -500 + (W / 2 + 180 + 500) * roll
        wheel = -lt * 14 * (1 - roll) - roll * 2
        door = eo((t - T_OPEN) / b(1.5)) if t > T_OPEN else 0
        tr = truck_img(wheel, door)
        if roll < 1: tr = blurx(tr, (1 - roll) * .9)
        bounce = 6 * math.sin(lt * 12) * math.exp(-max(0, lt - b(2.5)) * 3) if lt > b(2.3) else 0
        place(c, tr, x, H / 2 + 110 + bounce, .92)
        if t < T_OPEN + b(.5): headline(c, t, T_TRUCK + b(1), "Every mile.", "Covered.", 120, 260, 100, out=T_OPEN + b(.3))
        if t > T_OPEN:
            q = eo((t - T_OPEN - b(.8)) / b(1.6))
            # light rays
            rays = Image.new("RGBA", (900, 900), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
            for k in range(12):
                a = k * math.pi / 6 + lt * .6
                rd.polygon([(450, 450), (450 + 440 * math.cos(a - .08), 450 + 440 * math.sin(a - .08)), (450 + 440 * math.cos(a + .08), 450 + 440 * math.sin(a + .08))], fill=G + (60,))
            rays = rays.filter(ImageFilter.GaussianBlur(14))
            cx, cy = x - 60, H / 2 + 110 - 200 - 260 * q
            place(c, rays, cx, cy, .4 + .8 * q, q)
            ic = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); ImageDraw.Draw(ic).rounded_rectangle((0, 0, 259, 259), 64, fill=INK + (255,))
            lg = mpath(200, 8); ic.alpha_composite(lg, (130 - lg.width // 2, 130 - lg.height // 2))
            place(c, glowed(padim(ic, 50), 30, G, .7), cx, cy, .3 + .7 * q, eo((t - T_OPEN - b(.6)) / .3))
            headline(c, t, T_OPEN + b(1.5), "From pickup", "to delivery.", 120, 260, 100)
        return c
    # ---- end: logo + tagline
    lt = t - T_END
    q = eo(lt / .5)
    c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - q)))))
    f = F("Bold", 150)
    place(c, glowed(padim(mpath(200, 30, eio(lt / b(2)), G), 20), 22, G, .5), W / 2 - 430, H / 2 - 60, 1, 1)
    x = W / 2 - 300
    for i, ch in enumerate(TXT):
        p = (lt - .2 - i * BEAT / 6) / .3; cw = f.getlength(ch)
        if p > 0: place(c, blury(timg(ch, 150, INK), (1 - eo(p)) * .8), x + cw / 2 + 12, H / 2 - 60 + (1 - eo(p)) * 60, 1, eo(p))
        x += cw
    tg = timg("Your AI dispatcher in Telegram", 56, GD, "SemiBold")
    place(c, tg, W / 2, H / 2 + 110, 1, eo((lt - b(3)) / .4))
    pill = Image.new("RGBA", (560, 96), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill); pd.rounded_rectangle((0, 0, 559, 95), 48, fill=INK + (255,))
    pd.text((280, 48), "@modenzoaibot", font=F("Bold", 44), fill=WHITE + (255,), anchor="mm")
    place(c, pill, W / 2, H / 2 + 250, bo((lt - b(4.5)) / .4))
    if t > DUR - b(1.5):
        k = eo((t - (DUR - b(1.5))) / b(1.5)); c.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * k),)))
    return c

# beat pulse (subtle camera bump)
def post(c, t):
    k = math.floor(t / BEAT); tb = k * BEAT; amp = .016 if k % 4 == 0 else .007
    bump = amp * math.exp(-(t - tb) / .1)
    if bump > .002:
        cc = Image.new("RGBA", (W, H), BG + (255,)); place(cc, c, W / 2, H / 2, 1 + bump); return cc
    return c

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for tt in map(float, sys.argv[2:]): post(frame(tt), tt).convert("RGB").save(SP + f"gen/mo_{tt}.jpg", quality=80)
    else:
        a, b2, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(min(b2, DUR) * FPS))):
            t = i / FPS; pr.stdin.write(post(frame(t), t).convert("RGB").tobytes())
        pr.stdin.close(); pr.wait()
