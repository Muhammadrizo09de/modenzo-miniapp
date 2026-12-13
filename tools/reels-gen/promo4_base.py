"""Modenzo AI — scene-for-scene remake of the 'Pulse' launch ad structure (9:16, real app UI)."""
import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1200, 30
DUR = 50.0
SP = "/tmp/claude-0/-home-claude-modenzo-miniapp/93328cb5-f37b-59c7-b702-0fddfcc3caaf/scratchpad/"
UL, UD = SP + "uil/", SP + "ui/"
FD = "/usr/share/fonts/opentype/inter/"
G = (61, 220, 151); GD = (20, 148, 95); DARK = (9, 11, 10); INK = (17, 23, 20); MUT = (110, 120, 115)
LBG = (244, 246, 245); WHITE = (255, 255, 255)

_f = {}
def F(w, s):
    k = (w, s)
    if k not in _f: _f[k] = ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)
    return _f[k]
def cl(x, a=0., b=1.): return max(a, min(b, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def bo(t):
    t = cl(t); c1 = 1.3; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def win(t, a, b, fi=.25, fo=.25): return eo((t - a) / fi) * (1 - eo((t - (b - fo)) / fo))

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
    if a < 1:
        out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    c.alpha_composite(out, (x0, y0))

def mblur(im, amt):
    """horizontal motion blur + ghost, amt 0..1"""
    if amt <= 0.02: return im
    k = int(2 + amt * 60)
    arr = np.asarray(im).astype(np.float32)
    pad = np.pad(arr, ((0, 0), (k, k), (0, 0)))
    cs = np.cumsum(pad, axis=1); out = (cs[:, 2 * k:] - cs[:, :-2 * k]) / (2 * k)
    out = out[:, :arr.shape[1]]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")

# ---------------- assets ----------------
def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    o = im.convert("RGBA"); o.putalpha(m); return o
def card(path, width, crop=None, r=30, light=True):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    im = rounded(im, r)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, outline=((214, 222, 218) if light else (56, 66, 61)) + (255,), width=3)
    pad = 80; out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 24, pad + im.width, pad + im.height + 24), r, fill=(0, 0, 0, 70 if light else 200))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(36))); out.alpha_composite(im, (pad, pad)); return out

def blob(r, col, a):
    s = int(r * 2.8); im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=col + (a,))
    return im.filter(ImageFilter.GaussianBlur(r * .5))

def mlogo(size, col=G):
    s = size; pad = int(s * .3); im = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y): return (pad + x / 100 * s, pad + y / 100 * s)
    w = int(s * .09); pts = [P(26, 58.6), P(26, 33), P(30.6, 30.6), P(50, 48), P(69.4, 30.6), P(74, 33), P(74, 58.6)]
    d.line(pts, fill=col + (255,), width=w, joint="curve")
    for p in pts: d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col + (255,))
    r1 = s * .055; c1 = P(26, 68); d.ellipse((c1[0] - r1, c1[1] - r1, c1[0] + r1, c1[1] + r1), outline=col + (255,), width=int(s * .042))
    r2 = s * .065; c2 = P(74, 68); d.ellipse((c2[0] - r2, c2[1] - r2, c2[0] + r2, c2[1] + r2), fill=col + (255,))
    return im
def glowed(im, rad, col=G, k=.9):
    g = im.getchannel("A").filter(ImageFilter.GaussianBlur(rad)).point(lambda v: int(min(255, v * k * 1.6)))
    gl = Image.new("RGBA", im.size, col + (0,)); gl.putalpha(g)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(gl); out.alpha_composite(im); return out
def padim(im, p):
    o = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o

def rings_img(t, R=900):
    """concentric green rings like the reference 'radar' transition"""
    s = R * 2; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(5):
        r = (60 + ((t * 900 + k * 180) % 900))
        a = int(255 * (1 - r / 960) ** 1.4)
        d.ellipse((R - r, R - r, R + r, R + r), outline=G + (a,), width=int(40 + r * .08))
    im = im.filter(ImageFilter.GaussianBlur(14))
    d = ImageDraw.Draw(im); rr = 70 + 10 * math.sin(t * 8); d.ellipse((R - rr, R - rr, R + rr, R + rr), fill=G + (255,))
    return im

print("assets", flush=True)
A = {}
A["loadsL"] = card(UL + "loadsL.png", 1900); A["panel"] = card(UL + "panel.png", 760)
A["dash"] = card(UL + "dash.png", 1500); A["aisum"] = card(UL + "aisum.png", 1300)
A["todosL"] = card(UL + "todosL.png", 1900); A["decisionL"] = card(UL + "decisionL.png", 1500)
A["grossL"] = card(UL + "grossL.png", 1900); A["det"] = card(UL + "detcard.png", 1300); A["detfull"] = card(UL + "det.png", 1300)
A["team"] = card(UL + "team.png", 1100); A["mapD"] = card(UD + "map.png", 1500, light=False)
A["feedD"] = card(UD + "feed.png", 1200, light=False); A["loadsD"] = card(UD + "loadtable.png", 1300, light=False)
A["gblob"] = blob(560, G, 120); A["gblob2"] = blob(420, (120, 240, 190), 110); A["dblob"] = blob(500, G, 55)
A["logo"] = glowed(padim(mlogo(300), 40), 26); A["logo_s"] = mlogo(120); A["logo_d"] = mlogo(120, INK)

# ---------------- text ----------------
def timg(text, size, col, w="SemiBold"):
    f = F(w, size); bb = f.getbbox(text)
    im = Image.new("RGBA", (bb[2] + 24, int(size * 1.32)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, int(size * .1)), text, font=f, fill=col + (255,)); return im
def pill(text, size, fg=INK, bg=G, w="SemiBold", padx=.55):
    f = F(w, size); tw = f.getlength(text) if text else size * .9
    im = Image.new("RGBA", (int(tw + size * padx * 2), int(size * 1.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), int(size * .3), fill=bg + (255,))
    if text: d.text((im.width / 2, im.height / 2), text, font=f, fill=fg + (255,), anchor="mm")
    else:
        q = size * .32; d.rounded_rectangle((im.width / 2 - q, im.height / 2 - q, im.width / 2 + q, im.height / 2 + q), int(q * .3), fill=WHITE + (255,))
    return im

class Words:
    """items: list of (text, t, kind) kind None/'g' green text/'p' pill/'icon' green square; laid out in rows"""
    def __init__(s, items, size, cy, col, maxw=960, blur=True, w="SemiBold"):
        s.size, s.col, s.blur = size, col, blur; f = F(w, size); sp = f.getlength(" ")
        ims = []
        for txt, t0, k in items:
            if k == 'p': im = pill(txt, int(size * .82))
            elif k == 'icon': im = pill("", int(size * .82))
            else: im = timg(txt, size, GD if k == 'g' else col, w)
            ims.append((im, t0))
        rows, row, rw = [], [], 0
        for im, t0 in ims:
            ww = im.width - 24 if im.mode and True else im.width
            if row and rw + sp + ww > maxw: rows.append((row, rw)); row, rw = [], 0
            rw += (sp if row else 0) + ww; row.append((im, t0, ww))
        rows.append((row, rw)); lh = size * 1.25; y0 = cy - lh * (len(rows) - 1) / 2
        s.items = []
        for ri, (row, rw) in enumerate(rows):
            x = W / 2 - rw / 2
            for im, t0, ww in row:
                s.items.append((im, x + ww / 2, y0 + ri * lh, t0)); x += ww + sp
    def draw(s, c, t, out=None, dx=0, dy=0):
        fo = 1
        for im, x, y, t0 in s.items:
            p = (t - t0) / .28
            if p <= 0 or fo <= 0: continue
            a = eo(p) * fo
            if s.blur and p < 1: im2 = mblur(im, 1 - eo(p)); xo = (1 - eo(p)) * -40
            else: im2 = im; xo = 0
            place(c, im2, x + dx + xo, y + dy, 1, a)

def typed(c, t, t0, t1, lines, size, col, cy, pill_t=None, pill_txt=None, out=None):
    """typewriter: reveal chars between t0..t1, optional green pill appended at pill_t"""
    total = sum(len(l) for l in lines); n = int(cl((t - t0) / (t1 - t0)) * total)
    fo = 1
    f = F("SemiBold", size); lh = size * 1.25; y0 = cy - lh * (len(lines) - 1) / 2
    k = n; last = (0, 0)
    for i, ln in enumerate(lines):
        sh = ln[:max(0, min(len(ln), k))]; k -= len(ln)
        full_w = f.getlength(ln) + (f.getlength(" ") + F("SemiBold", int(size * .82)).getlength(pill_txt or "") + size if (pill_txt and i == len(lines) - 1) else 0)
        x0 = W / 2 - full_w / 2
        if sh:
            im = timg(sh, size, col); place(c, im, x0 + im.width / 2 - 12, y0 + i * lh, 1, fo)
        if len(sh) > 0 or i == 0: last = (x0 + f.getlength(sh), y0 + i * lh, i)
    x, y, li = last
    if pill_txt and pill_t is not None and t >= pill_t:
        p = pill(pill_txt, int(size * .82)); pp = eo((t - pill_t) / .25)
        place(c, p, x + f.getlength(" ") + p.width / 2, y + size * .05, .6 + .4 * bo((t - pill_t) / .3), pp * fo)
        x += f.getlength(" ") + p.width
    if (int(t * 2.5) % 2 == 0) or n < total:
        place(c, Image.new("RGBA", (6, int(size * 1.05)), col + (255,)), x + 8, y + size * .05, 1, fo)

def cursor():
    im = Image.new("RGBA", (70, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(6, 4), (6, 66), (22, 52), (34, 80), (45, 75), (33, 49), (55, 49)], fill=(20, 20, 20, 255), outline=(255, 255, 255, 255))
    return im
CUR = cursor()

def notif(title, body, w=900):
    im = Image.new("RGBA", (w, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 169), 40, fill=(255, 255, 255, 240), outline=(220, 226, 223, 255), width=2)
    d.rounded_rectangle((30, 40, 120, 130), 22, fill=G + (255,))
    lg = mlogo(70, WHITE); im.alpha_composite(lg, (75 - lg.width // 2, 85 - lg.height // 2))
    d.text((150, 42), title, font=F("Bold", 40), fill=INK + (255,)); d.text((150, 96), body, font=F("Medium", 34), fill=MUT + (255,))
    d.text((w - 40, 42), "now", font=F("Medium", 30), fill=MUT + (255,), anchor="ra")
    sh = Image.new("RGBA", (w + 80, 250), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, w + 40, 210), 40, fill=(0, 0, 0, 50))
    sh = sh.filter(ImageFilter.GaussianBlur(24)); sh.alpha_composite(im, (40, 30)); return sh

def chip(text, dark=True):
    f = F("SemiBold", 52); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + 70), 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 99), 22, fill=(24, 28, 26, 255) if dark else G + (255,))
    d.text((im.width / 2, 50), text, font=f, fill=(WHITE if dark else INK) + (255,), anchor="mm"); return im
def arrow_chip(lbl):
    im = Image.new("RGBA", (130, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 120, 120), 24, fill=G + (255,), outline=(255, 255, 255, 255), width=4)
    d.line((40, 65, 90, 65), fill=INK + (255,), width=8); d.polygon([(92, 65), (72, 48), (72, 82)], fill=INK + (255,))
    if lbl:
        d.rounded_rectangle((20, 128, 110, 166), 14, fill=WHITE + (255,), outline=G + (255,), width=3)
        d.text((65, 147), lbl, font=F("Bold", 24), fill=GD + (255,), anchor="mm")
    return im

def node(label, sym):
    f = F("SemiBold", 34); tw = f.getlength(label)
    im = Image.new("RGBA", (int(max(150, tw + 40)), 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = im.width / 2
    d.rounded_rectangle((cx - 60, 10, cx + 60, 130), 30, fill=WHITE + (255,), outline=(214, 222, 218, 255), width=3)
    d.text((cx, 70), sym, font=F("Bold", 56), fill=GD + (255,), anchor="mm")
    d.text((cx, 172), label, font=f, fill=INK + (255,), anchor="mm"); return im
NODES = [("ELD", "⌁"), ("Amazon Relay", "R"), ("Telegram", "➤"), ("GPS", "◎"), ("Sheets", "▦")]
NODES = [node(a, b) for a, b in NODES]

# ---------------- backgrounds ----------------
def bg_dark(t):
    c = Image.new("RGBA", (W, H), DARK + (255,))
    place(c, A["dblob"], W / 2 + 200 * math.sin(t * .4), 900 + 200 * math.cos(t * .3), 1, .7); return c
def bg_light(t, k=0.0, sweep=0.0):
    c = Image.new("RGBA", (W, H), LBG + (255,))
    place(c, A["gblob"], W * .9 + 140 * math.sin(t * .5 + k), H * 1.02, 1, .55)
    place(c, A["gblob2"], -60 + 120 * math.cos(t * .4 + k), H * .08, 1, .35)
    if sweep > 0:
        place(c, A["gblob"], W / 2, H + 300 - sweep * 900, 1.6, .9 * min(1, sweep * 2) * (1 - max(0, sweep - .7) / .3))
    return c

# ---------------- 16:10 scenes: captions = exact voiceover words ----------------
CY = 600
def Wd(items, size, cy, col=INK, maxw=1600, w="SemiBold"):
    return Words(items, size, cy, col, maxw=maxw, w=w)

S1 = Wd([("You", 0.0, None), ("just", .1, None), ("got", .2, None), ("", .5, 'icon'), ("three new loads", .8, None)], 92, CY, WHITE)
C3_lines = ["But which driver is actually"]
C4a = Wd([("Five minutes away…", 5.4, None)], 70, 170, WHITE); C4b = Wd([("…for two hours.", 6.4, 'g')], 70, 1030, WHITE)
C6 = Wd([("It lets you", 9.8, None), ("see every truck", 10.3, 'p'), ("live.", 11.3, None)], 72, 170)
C7 = Wd([("Right from your", 12.0, None), ("driver groups.", 12.5, 'g')], 76, 170)
C8a = Wd([("From the first message", 13.6, None)], 64, 600); C8b = Wd([("to delivery.", 14.7, 'g')], 64, 600)
C9 = Wd([("Everything", 15.6, None), ("is", 16.0, None), ("in", 16.1, None)], 104, CY)
C10 = Wd([("Connect your", 17.1, None), ("ELD,", 17.5, 'g'), ("Relay", 18.2, 'g'), ("and", 18.6, None), ("Telegram.", 18.7, 'g')], 66, 110)
C11 = Wd([("And", 19.4, None), ("that's", 19.6, None), ("it!", 19.8, None)], 120, CY)
C11b = Wd([("You're ready to go.", 20.3, None)], 72, 150)
C13a = Wd([("Double down on", 23.1, None), ("the loads", 23.9, 'g')], 72, 150)
C13b = Wd([("that actually", 24.4, None), ("make you money.", 25.1, 'g')], 72, 150)
C14 = Wd([("And know", 26.2, None), ("which driver", 26.8, 'g'), ("earns the most.", 27.5, None)], 72, 150)
C15 = Wd([("Track", 28.7, 'p'), ("your detention.", 29.0, None)], 76, 150)
C15b = Wd([("Get paid for", 29.8, None), ("every hour.", 30.4, 'g')], 76, 150)
C16 = Wd([("See every to-do", 31.8, None), ("your drivers mention.", 32.8, 'g')], 72, 150)
C17 = Wd([("See", 34.2, None), ("every single stop", 34.4, 'g'), ("before the load runs late.", 35.4, None)], 64, 150)
C19 = Wd([("It works for your", 42.7, None), ("whole team", 43.5, 'g')], 76, 160)
C20 = Wd([("And", 44.6, None), ("for", 44.8, None), ("you", 44.9, None), ("too.", 45.1, None)], 110, 480)

def fadeout(t, tend, d=.2): return 1.0

def frame(t):
    # Sc1
    if t < 1.3257:
        c = bg_dark(t); S1.draw(c, t, out=1.3); return c
    # Sc2 hero "Amazon Relay"
    if t < 2.9386:
        lt = t - 1.5; c = bg_dark(t); a = eo((t - 1.5) / .2)
        gr = np.zeros((1000, 1700, 4), np.uint8); xx = np.linspace(0, 1, 1700)[None, :]; yy = np.linspace(0, 1, 1000)[:, None]
        gr[..., 0] = (15 + 30 * yy + 0 * xx).astype(np.uint8); gr[..., 1] = (90 + 130 * (1 - yy) * (1 - .4 * xx)).astype(np.uint8)
        gr[..., 2] = (60 + 30 * yy).astype(np.uint8); gr[..., 3] = 255
        place(c, rounded(Image.fromarray(gr, "RGBA"), 60), W / 2, 620, .95 + .05 * eo(lt / .5), a)
        place(c, A["loadsD"], W / 2 + 320 - 60 * lt, 760, .5, a * eo((lt - .15) / .3))
        place(c, A["feedD"], W / 2 - 380 + 50 * lt, 830, .42, a * eo((lt - .3) / .3))
        sp = (1 - eo(lt / .6)) * 70; f = F("SemiBold", 150); txt = "Amazon Relay"
        x = W / 2 - (f.getlength(txt) + sp * (len(txt) - 1)) / 2
        for i, ch in enumerate(txt):
            im = timg(ch, 150, WHITE); cw = f.getlength(ch)
            place(c, im, x + cw / 2, 330, 1, a * eo((lt - i * .03) / .25)); x += cw + sp
        return c
    # Sc3 blob + typed question
    if t < 5.1967:
        c = bg_dark(t); lt = t - 2.9
        if lt < .35:
            r = 60 + 260 * eo(lt / .35); b = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
            ImageDraw.Draw(b).rounded_rectangle((400 - r, 400 - r * 1.1, 400 + r, 400 + r * 1.1), int(r * .9), fill=G + (255,))
            place(c, glowed(b, 30), W / 2, CY, 1, 1 - eo((lt - .2) / .15))
        typed(c, t, 3.05, 4.4, C3_lines, 84, WHITE, CY, pill_t=4.4, pill_txt="running late?", out=5.05)
        return c
    # Sc4 phone chat
    if t < 8.0999:
        c = bg_dark(t); lt = t - 5.25
        ph = Image.new("RGBA", (520, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(ph); m = eo(lt / .45)
        d.rounded_rectangle((0, 0, 519, 759), 60, fill=(int(61 * (1 - m) + 14 * m), int(220 * (1 - m) + 18 * m), int(151 * (1 - m) + 16 * m), 255), outline=G + (255,), width=5)
        if m > .6:
            d.text((260, 60), "Truck 2080", font=F("SemiBold", 32), fill=(220, 230, 225, 255), anchor="mm")
            d.line((30, 100, 490, 100), fill=(50, 60, 55, 255), width=2)
            def bub(y, txt, sub, me=False):
                f = F("Medium", 38); tw = f.getlength(txt); x0 = 30 if not me else 490 - tw - 56
                d.rounded_rectangle((x0, y, x0 + tw + 56, y + 110), 30, fill=(36, 44, 40, 255) if not me else (31, 90, 67, 255))
                d.text((x0 + 28, y + 18), txt, font=f, fill=(240, 245, 242, 255)); d.text((x0 + 28, y + 70), sub, font=F("Medium", 24), fill=(150, 160, 155, 255))
            if lt > .3: bub(140, "Where are you?", "14:02", True)
            if lt > .45: bub(280, "5 min away", "14:03")
            if lt > 1.3: bub(440, "Any update?", "16:05", True)
            if lt > 1.45: bub(580, "5 min away", "16:06")
        place(c, glowed(ph, 30, G, .5), W / 2, CY, (.3 + .7 * eo(lt / .45)) * (1 + .06 * eio((lt - .5) / 2.2)), fadeout(t, 8.1))
        C4a.draw(c, t, out=7.9); C4b.draw(c, t, out=7.9)
        return c
    # Sc5 Meet / rings / logo
    if t < 9.7128:
        c = bg_dark(t); lt = t - 8.1
        if t < 8.75:
            im = timg("Meet", 320, (120, 245, 185), "Bold")
            place(c, glowed(padim(mblur(im, max(0, .6 - lt * 1.5)), 60), 40, G, 1.0), W / 2, CY, .9 + .15 * eo(lt / .6), eo(lt / .15) * (1 - eo((t - 8.6) / .15)))
        if 8.55 < t < 9.35:
            place(c, rings_img(t - 8.55), W / 2, CY, .45 + .2 * eo((t - 8.55) / .8), eo((t - 8.55) / .15) * (1 - eo((t - 9.2) / .15)))
        if t > 9.1:
            p = eo((t - 9.1) / .35)
            place(c, A["logo"], W / 2 - 260 * p, CY, .55 * bo((t - 9.1) / .3))
            txt = timg("Modenzo AI", 130, WHITE); cw = int(txt.width * p)
            if cw > 2: place(c, txt.crop((0, 0, cw, txt.height)), W / 2 - 260 + 115 + cw / 2, CY, 1, p)
        return c
    # Sc6 see every truck live
    if t < 11.6483:
        lt = t - 9.8; c = bg_light(t, sweep=cl(lt / .5) if lt < .5 else 0); C6.draw(c, t, out=11.75)
        place(c, A["loadsL"], W / 2 + 90 - 180 * eio(lt / 2.1), 700, 1.0, eo(lt / .3) * fadeout(t, 11.9))
        return c
    # Sc7 right from your driver groups
    if t < 13.2612:
        lt = t - 11.9; c = bg_light(t); C7.draw(c, t, out=13.3)
        place(c, A["aisum"], W / 2, 690 - 20 * eio(lt / 1.5), 1.2, eo(lt / .3) * fadeout(t, 13.45))
        return c
    # Sc8 first message ... to delivery
    if t < 15.1967:
        lt = t - 13.45; c = bg_light(t)
        Wd([("From the first message", 13.6, None)], 54, CY, INK, maxw=620).draw(c, t, dx=-650, out=15.3)
        Wd([("to delivery.", 14.7, 'g')], 54, CY, INK, maxw=620).draw(c, t, dx=560, out=15.3)
        place(c, A["panel"], W / 2, CY + 20 - 20 * eio(lt / 2), .72, eo(lt / .3) * fadeout(t, 15.5))
        return c
    # Sc9 Everything is in [M] Modenzo
    if t < 16.8096:
        c = bg_light(t); sh = -230 * eo((t - 16.25) / .3)
        C9.draw(c, t, dx=sh, out=16.9)
        if t > 16.25:
            p = eo((t - 16.25) / .3); x0 = W / 2 + 230 + sh * 0
            place(c, A["logo_s"], x0, CY + 10, bo((t - 16.25) / .3) * 1.2, fadeout(t, 17.05))
            tm = timg("Modenzo", 120, INK); cw = int(tm.width * p)
            if cw > 2: place(c, tm.crop((0, 0, cw, tm.height)), x0 + 100 + cw / 2, CY, 1, p * fadeout(t, 17.05))
        return c
    # Sc10 integrations
    if t < 19.0677:
        lt = t - 17.05; c = bg_light(t); d = ImageDraw.Draw(c); C10.draw(c, t, out=19.2)
        cx, cy = W / 2 + 330, 700
        pos = [(520, 400), (360, 650), (520, 900), (900, 1000), (920, 360)]
        hub = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(hub).rounded_rectangle((10, 10, 210, 210), 50, fill=INK + (255,))
        lg = mlogo(150); hub.alpha_composite(lg, (110 - lg.width // 2, 110 - lg.height // 2))
        fo = fadeout(t, 19.35)
        for i, (x, y) in enumerate(pos):
            ti = .25 + i * .22; p = eo((lt - ti) / .35)
            if p <= 0: continue
            ex, ey = x + (cx - x) * p, y + (cy - y) * p
            d.line((x + 70, y, ex, ey), fill=G + (int(255 * fo),), width=6)
            place(c, NODES[i], x, y + 30, 1.5 * bo((lt - ti) / .35), fo)
        place(c, glowed(padim(hub, 30), 22, G, .6), cx, cy, 1.35 * bo(lt / .35), fo)
        return c
    # Sc11
    if t < 21.0032:
        c = bg_light(t)
        if t < 20.2: C11.draw(c, t, out=20.05)
        else:
            lt = t - 20.2; C11b.draw(c, t)
            place(c, A["dash"], W / 2, 700 + 80 * (1 - eo(lt / .4)), .9, eo(lt / .25) * fadeout(t, 21.0))
        return c
    # Sc12 typed
    if t < 22.9386:
        c = bg_light(t); typed(c, t, 21.0, 22.2, ["Stop chasing drivers for"], 92, INK, CY, pill_t=22.3, pill_txt="updates.", out=22.85); return c
    # Sc13
    if t < 25.8419:
        lt = t - 23.0; c = bg_light(t); g = A["grossL"]
        if t < 24.4:
            C13a.draw(c, t, out=24.25)
            place(c, g, W / 2 + 160 - 220 * eio(lt / 1.4), 700, .95, eo(lt / .3) * fadeout(t, 24.4))
            m = eio((lt - .3) / 1.0); place(c, CUR, 1500 - 500 * m, 1100 - 400 * m, 1, eo(lt / .3) * fadeout(t, 24.4))
        else:
            C13b.draw(c, t, out=25.95); s = .95; cy = 700
            place(c, g, W / 2, cy, s, eo((t - 24.4) / .25) * fadeout(t, 26.1))
            hy = cy + (80 + 170 - g.height / 2) * s; hb = Image.new("RGBA", (1620, 140), (0, 0, 0, 0))
            ImageDraw.Draw(hb).rounded_rectangle((20, 20, 1600, 135), 20, outline=G + (255,), width=8, fill=G + (40,))
            place(c, glowed(hb, 18, G, .8), W / 2, hy, 1, eo((t - 25.1) / .3) * fadeout(t, 26.1))
        return c
    # Sc14 which driver earns the most
    if t < 28.4225:
        lt = t - 26.1; c = bg_light(t); C14.draw(c, t, out=28.45); g = A["grossL"]; s = .95
        place(c, g, W / 2, 700, s, eo(lt / .3) * fadeout(t, 28.6))
        colx = W / 2 + (80 + 1830 - g.width / 2) * s
        hb = Image.new("RGBA", (190, 700), (0, 0, 0, 0)); ImageDraw.Draw(hb).rounded_rectangle((15, 15, 175, 685), 24, outline=G + (255,), width=8)
        place(c, glowed(hb, 16, G, .7), colx, 760, 1, eo((lt - 1.4) / .3) * fadeout(t, 28.6))
        return c
    # Sc15 detention + notification
    if t < 31.3257:
        lt = t - 28.6; c = bg_light(t, sweep=cl((t - 29.8) / 1.4) if t > 29.8 else 0)
        if t < 29.75: C15.draw(c, t, out=29.6)
        else: C15b.draw(c, t, out=31.45)
        place(c, A["detfull"], W / 2 - 200, 730 - 20 * eio(lt / 3), .9, eo(lt / .3) * fadeout(t, 31.6))
        if t > 29.9:
            place(c, notif("Detention running · $75", "Truck 2081 · Walmart DC #6031", 860), W - 520, 330 + 30 * (1 - eo((t - 29.9) / .3)), 1, eo((t - 29.9) / .25) * fadeout(t, 31.6))
        return c
    # Sc16 to-dos
    if t < 33.9064:
        lt = t - 31.6; c = bg_light(t); C16.draw(c, t, out=33.9)
        place(c, A["todosL"], W / 2 + 60 - 120 * eio(lt / 2.3), 730, .98, eo(lt / .3) * fadeout(t, 34.05))
        m = eio((lt - .4) / 1.2); px = 1500 + (1210 - 1500) * m; py = 1100 + (520 - 1100) * m
        place(c, CUR, px + 25, py + 35, 1 - .15 * math.exp(-((lt - 1.75) / .07) ** 2), eo(lt / .3) * fadeout(t, 34.05))
        if 1.75 < lt < 2.15:
            q = (lt - 1.75) / .4; r = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); ImageDraw.Draw(r).ellipse((10, 10, 190, 190), outline=G + (255,), width=10)
            place(c, r, px, py, .3 + .9 * eo(q), 1 - q)
        return c
    # Sc17 every single stop
    if t < 37.1322:
        lt = t - 34.05; c = bg_light(t); C17.draw(c, t, out=37.15)
        place(c, A["panel"], W / 2, 690 - 20 * eio(lt / 3), .74, eo(lt / .3) * fadeout(t, 37.3))
        return c
    # Sc18 chips
    if t < 41.0032:
        c = bg_light(t)
        items = [(37.6, chip("47 messages")), (38.5, arrow_chip("")), (39.0, chip("6 to-dos")), (39.7, arrow_chip("")), (40.1, chip("1 update")), (40.6, None)]
        K = 1.12
        widths = [im.width * K if im is not None else 600 for _, im in items]; gap = 36; xs = []; x = 0
        for w_ in widths: xs.append(x + w_ / 2); x += w_ + gap
        nshow = max(1, sum(1 for tt, _ in items if t >= tt)); shown_w = sum(widths[:nshow]) + gap * (nshow - 1)
        total = x - gap; tgt = W / 2 - shown_w / 2
        fin = W - 80 - total
        off = tgt if nshow < len(items) else tgt + (fin - tgt) * eo((t - items[-1][0]) / .45)
        fo = fadeout(t, 41.3)
        for i, (tt, im) in enumerate(items):
            if t < tt: continue
            p = bo((t - tt) / .35)
            if im is None:
                place(c, A["logo_s"], xs[i] + off - 190, CY, .95 * p, fo)
                place(c, timg("Modenzo", 96, INK), xs[i] + off + 60, CY - 5, 1, eo((t - tt) / .3) * fo)
            else: place(c, im, xs[i] + off, CY if im.height < 150 else CY + 30, p * K, eo((t - tt) / .2) * fo)
        return c
    # Sc19
    if t < 44.229:
        c = bg_light(t)
        if t < 42.75: typed(c, t, 41.1, 42.1, ["Run a dispatch"], 100, INK, CY, pill_t=42.2, pill_txt="office?", out=42.6)
        else:
            lt = t - 42.75; C19.draw(c, t, out=44.35)
            place(c, A["team"], W / 2, 640 + 40 * (1 - eo(lt / .4)), 1.55, eo(lt / .3) * fadeout(t, 44.5))
        return c
    # Sc20
    if t < 45.5193:
        c = bg_light(t); C20.draw(c, t, out=45.6)
        place(c, notif("Update sent", "Truck 2080 · Load 1042", 860), W / 2, 760 + 30 * (1 - eo((t - 44.7) / .3)), 1, eo((t - 44.7) / .25) * fadeout(t, 45.75))
        return c
    # Sc21 end
    c = bg_dark(t); lt = t - 45.75
    if lt < .8: place(c, rings_img(lt), W / 2, CY, .42 + .22 * eo(lt / .8), eo(lt / .12) * (1 - eo((lt - .65) / .15)))
    if lt > .6:
        p = eo((lt - .6) / .4)
        place(c, A["logo"], W / 2 - 270 * p, 540, .55 * bo((lt - .6) / .35))
        txt = timg("Modenzo AI", 130, WHITE); cw = int(txt.width * p)
        if cw > 2: place(c, txt.crop((0, 0, cw, txt.height)), W / 2 - 270 + 115 + cw / 2, 540, 1, p)
        tag = pill("your AI dispatcher in Telegram", 52)
        b = mblur(padim(tag, 40), max(0, .8 - (lt - 1.3) * 1.4))
        place(c, glowed(b, 26, G, .7), W / 2, 740, 1, eo((lt - 1.3) / .3))
        place(c, timg("@modenzoaibot", 48, (190, 200, 195), "Medium"), W / 2, 870, 1, eo((lt - 2.2) / .3))
    return c

if __name__ == "__main__" and sys.argv[1] != "noop":
    if sys.argv[1] == "preview":
        for tt in map(float, sys.argv[2:]): frame(tt).convert("RGB").save(SP + f"gen/m_{tt}.jpg", quality=80)
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))):
            p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
