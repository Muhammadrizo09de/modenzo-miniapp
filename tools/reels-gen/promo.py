"""Modenzo AI promo in the style of a premium SaaS launch ad (kinetic text + real UI)."""
import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 41.5
SP = "/tmp/claude-0/-home-claude-modenzo-miniapp/93328cb5-f37b-59c7-b702-0fddfcc3caaf/scratchpad/"
UI = SP + "ui/"
FD = "/usr/share/fonts/opentype/inter/"
MINT = (61, 220, 151); MINT_T = (91, 227, 168); BG = (6, 9, 8); TXT = (236, 241, 238); MUTED = (148, 160, 154)
RED = (255, 110, 110); AMBER = (255, 194, 102)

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

# ---------- subpixel placement ----------
def place(c, im, cx, cy, s=1.0, a=1.0):
    if a <= 0.004 or s <= 0.01: return
    w, h = im.size; dw, dh = w * s, h * s
    left, top = cx - dw / 2, cy - dh / 2
    ix, iy = math.floor(left), math.floor(top); fx, fy = left - ix, top - iy
    ow, oh = int(math.ceil(dw)) + 2, int(math.ceil(dh)) + 2
    # clip to canvas
    x0, y0 = max(0, ix), max(0, iy); x1, y1 = min(W, ix + ow), min(H, iy + oh)
    if x1 <= x0 or y1 <= y0: return
    ox, oy = x0 - ix, y0 - iy
    out = im.transform((x1 - x0, y1 - y0), Image.AFFINE, (1 / s, 0, (ox - fx) / s, 0, 1 / s, (oy - fy) / s), resample=Image.BICUBIC)
    if a < 1:
        al = out.getchannel("A").point(lambda v: int(v * a)); out.putalpha(al)
    c.alpha_composite(out, (x0, y0))

# ---------- assets ----------
def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    o = im.convert("RGBA"); o.putalpha(m); return o

def card(path, width, crop=None, r=34, glow=True, border=(56, 66, 61)):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    k = width / im.width
    im = im.resize((width, int(im.height * k)), Image.LANCZOS)
    im = rounded(im, r)
    d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, outline=border + (255,), width=3)
    pad = 90
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    if glow:
        sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 20, pad + im.width, pad + im.height + 20), r, fill=(0, 0, 0, 200))
        sh = sh.filter(ImageFilter.GaussianBlur(40)); out.alpha_composite(sh)
        g = Image.new("RGBA", out.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((pad, pad, pad + im.width, pad + im.height), r, outline=MINT + (110,), width=10)
        g = g.filter(ImageFilter.GaussianBlur(24)); out.alpha_composite(g)
    out.alpha_composite(im, (pad, pad)); return out

def blob(r, col, a):
    s = int(r * 2.6); im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=col + (a,))
    return im.filter(ImageFilter.GaussianBlur(r * .45))

def logo(size):
    s = size; pad = int(s * .35)
    im = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y): return (pad + x / 100 * s, pad + y / 100 * s)
    w = int(s * .085)
    pts = [P(26, 58.6), P(26, 33), P(30.6, 30.6), P(50, 48), P(69.4, 30.6), P(74, 33), P(74, 58.6)]
    d.line(pts, fill=MINT + (255,), width=w, joint="curve")
    for p in (pts[0], pts[1], pts[-2], pts[-1]):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=MINT + (255,))
    r1 = s * .054; c1 = P(26, 67); d.ellipse((c1[0] - r1, c1[1] - r1, c1[0] + r1, c1[1] + r1), outline=MINT + (255,), width=int(s * .04))
    r2 = s * .062; c2 = P(74, 67); d.ellipse((c2[0] - r2, c2[1] - r2, c2[0] + r2, c2[1] + r2), fill=MINT + (255,))
    g = im.getchannel("A").filter(ImageFilter.GaussianBlur(s * .06))
    gl = Image.new("RGBA", im.size, MINT + (0,)); gl.putalpha(g.point(lambda v: int(v * .8)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(gl); out.alpha_composite(im); return out

def ring(r, width, a=255):
    s = int(r * 2 + width * 4); im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), outline=MINT + (a,), width=width)
    g = im.filter(ImageFilter.GaussianBlur(width * .8)); g.alpha_composite(im); return g

print("assets...", flush=True)
A = {}
A["feed"] = card(UI + "feed.png", 1700)
A["loadtable"] = card(UI + "loadtable.png", 2000)
A["load1042"] = card(UI + "load1042.png", 760)
A["map"] = card(UI + "map.png", 1600)
A["gross"] = card(UI + "gross.png", 1500)
A["needs"] = card(UI + "needs.png", 1100)
A["todos"] = card(UI + "todos.png", 2200)
A["decision"] = card(UI + "decision.png", 1500, crop=(0, 0, 1650, 753))
A["ai"] = card(UI + "ai_summary.png", 1100)
A["kpis"] = card(UI + "kpis.png", 1000)
A["blob"] = blob(520, MINT, 70); A["blob2"] = blob(380, (40, 120, 255), 40)
A["logo"] = logo(420); A["logo_s"] = logo(150)
A["ring"] = ring(300, 34)
BGI = Image.new("RGBA", (W, H), BG + (255,))

# ---------- kinetic text ----------
def word_img(text, size, color, weight="SemiBold"):
    f = F(weight, size); bb = f.getbbox(text)
    im = Image.new("RGBA", (bb[2] + 20, int(size * 1.35)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, int(size * .12)), text, font=f, fill=color + (255,))
    return im

class Line:
    """words: list of (text, t_appear, style) style: None | 'mint' | 'red' | 'mintpill' | 'redpill' """
    def __init__(s, words, size=96, cy=900, maxw=960, weight="SemiBold"):
        s.size = size; s.items = []
        f = F(weight, size); space = f.getlength(" ")
        rows, row, rw = [], [], 0
        for w in words:
            ww = f.getlength(w[0]) + (60 if w[2] and 'pill' in w[2] else 0)
            if row and rw + space + ww > maxw: rows.append((row, rw)); row, rw = [], 0
            rw = rw + (space if row else 0) + ww; row.append((w, ww))
        rows.append((row, rw))
        lh = size * 1.32; y0 = cy - lh * (len(rows) - 1) / 2
        for ri, (row, rw) in enumerate(rows):
            x = W / 2 - rw / 2
            for (w, ww) in row:
                text, t0, st = w
                col = {"mint": MINT_T, "red": RED, "amber": AMBER}.get(st, TXT)
                if st and 'pill' in st: col = (6, 36, 26) if st == 'mintpill' else (60, 8, 8)
                im = word_img(text, size, col, weight)
                s.items.append((im, x + ww / 2, y0 + ri * lh, t0, st, ww))
                x += ww + space
    def draw(s, c, t, out_t=None):
        fade = 1.0 if out_t is None else 1 - eo((t - out_t) / .25)
        if fade <= 0: return
        for im, x, y, t0, st, ww in s.items:
            p = (t - t0) / .22 if t0 > 0.05 else 1.0
            if p <= 0: continue
            a = eo(p) * fade; dy = (1 - eo(p)) * 34
            if st and 'pill' in st:
                pw = ww; ph = s.size * 1.18; pp = eo((t - t0) / .3)
                pill = Image.new("RGBA", (int(pw * pp) + 2, int(ph)), (0, 0, 0, 0))
                ImageDraw.Draw(pill).rounded_rectangle((0, 0, int(pw * pp), int(ph) - 1), int(ph * .28), fill=(MINT if st == 'mintpill' else RED) + (255,))
                place(c, pill, x - pw / 2 + pill.width / 2, y + dy + s.size * .07, 1, a)
            place(c, im, x, y + dy, 1, a)

def W_(spec, t0):
    """spec: list of (text, ms, style)"""
    return [(a, b / 1000 + t0, st) for a, b, st in spec]

# ---------- scenes ----------
L1 = Line(W_([("Your", 0, None), ("truck", 100, None), ("is", 500, None), ("45", 700, "redpill"), ("minutes", 1400, "red"), ("late.", 1700, "red")], 0), 104, 900)
L2a = Line(W_([("The", 2500, None), ("broker", 2600, None), ("already", 3100, None), ("knows.", 3500, "mintpill")], 0), 100, 820)
L2b = Line(W_([("But", 4200, None), ("you", 4400, None), ("don't.", 4700, "mint")], 0), 128, 1060, weight="Bold")
L4 = "What if one bot could watch them all?"
L11a = Line(W_([("Stop", 32600, None), ("chasing", 32800, "redpill"), ("drivers.", 33300, "red")], 0), 104, 820)
L11b = Line(W_([("Start", 34000, None), ("running", 34400, None), ("your", 34800, None), ("fleet.", 34900, "mintpill")], 0), 104, 1020)

rnd = random.Random(5)
CHATS = ["Where's the truck?", "5 min away", "Broker: ETA??", "Lumper waiting", "Flat tire on I-80", "BOL sent", "Appointment missed!",
         "Call me back", "Detention?", "GPS not working", "At the shipper", "Need a break", "Check in done", "Running late",
         "Load 1042?", "Answer pls", "Waiting 3 hrs", "Rate con?", "Reefer temp?", "On my way"]
CH = []
for i, txt in enumerate(CHATS):
    f = F("Medium", 34); tw = f.getlength(txt)
    im = Image.new("RGBA", (int(tw) + 60, 74), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 73), 26, fill=(24, 30, 27, 245), outline=(56, 66, 61, 255), width=2)
    d.text((30, 16), txt, font=f, fill=TXT + (255,))
    CH.append((im, rnd.uniform(160, 920), rnd.uniform(360, 1520), 5.5 + i * 0.2))

def badge(n):
    f = F("Bold", 120); txt = str(n); tw = f.getlength(txt)
    im = Image.new("RGBA", (int(max(tw + 100, 220)), 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 219), 110, fill=RED + (255,)); d.text((im.width / 2, 110), txt, font=f, fill=(255, 255, 255, 255), anchor="mm")
    return im

def label(text, size=44, fg=(6, 36, 26), bg=MINT, weight="SemiBold"):
    f = F(weight, size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + size * 2, int(size * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), size, fill=bg + (255,)); d.text((im.width / 2, im.height / 2), text, font=f, fill=fg + (255,), anchor="mm")
    return im

def caption(c, text, t, t0, y=330, size=64, col=TXT, out=None):
    a = eo((t - t0) / .3) * (1 if out is None else 1 - eo((t - out) / .25))
    if a <= 0: return
    place(c, word_img(text, size, col), W / 2, y + (1 - eo((t - t0) / .3)) * 24, 1, a)

def cursor_img():
    im = Image.new("RGBA", (80, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(8, 6), (8, 76), (26, 60), (40, 92), (52, 86), (38, 56), (62, 56)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    return im
CUR = cursor_img()

def bg(t, k=0):
    c = BGI.copy()
    place(c, A["blob"], W / 2 + 260 * math.sin(t * .35 + k), 700 + 260 * math.cos(t * .27), 1, .9)
    place(c, A["blob2"], W / 2 - 300 * math.cos(t * .3), 1400 + 200 * math.sin(t * .4 + k), 1, .8)
    return c

def frame(t):
    c = bg(t)
    # S1 + S2 ---------------------------------------------------------
    if t < 5.3:
        if t < 2.35:
            L1.draw(c, t, out_t=2.15)
        else:
            L2a.draw(c, t, out_t=5.05); L2b.draw(c, t, out_t=5.05)
        return c
    # S3: chaos -------------------------------------------------------
    if t < 10.2:
        lt = t - 5.3; out = 1 - eo((t - 9.95) / .25)
        for im, x, y, t0 in CH:
            p = (t - t0) / .25
            if p > 0: place(c, im, x + math.sin(t * 3 + y) * 6, y, .6 + .4 * bo(p), min(1, p) * .85 * out)
        dim = Image.new("RGBA", (W, H), (6, 9, 8, int(105 * eo(lt / .6) * out))); c.alpha_composite(dim)
        n = int(cl((t - 5.5) / .8) * 47)
        place(c, badge(n), W / 2, 760, bo((t - 5.5) / .4), out)
        caption(c, "unread messages", t, 5.9, 920, 72, TXT, 9.95)
        caption(c, "23 drivers", t, 7.7, 1090, 88, MINT_T, 9.95)
        caption(c, "1 of you", t, 9.1, 1230, 88, TXT, 9.95)
        return c
    # S4: typed question ---------------------------------------------
    if t < 12.8:
        st = 10.5; n = int(cl((t - st) / 2.0) * len(L4)); txt = L4[:n]
        f = F("SemiBold", 92); lines = ["What if one bot", "could watch them all?"]
        shown = []; k = n
        for ln in lines: shown.append(ln[:max(0, k)]); k -= len(ln) + 1
        out = 1 - eo((t - 12.55) / .25)
        for i, ln in enumerate(shown):
            if not ln: continue
            im = word_img(ln, 92, TXT)
            place(c, im, W / 2, 860 + i * 124, 1, out)
        # caret
        li = 0 if n <= len(lines[0]) else 1; ln = shown[li]
        x = W / 2 + f.getlength(ln) / 2 - f.getlength(lines[li]) / 2 + f.getlength(lines[li]) / 2 * 0
        x = W / 2 - f.getlength(ln) / 2 + f.getlength(ln) + 8 if ln else W / 2
        if int(t * 3) % 2 == 0 or n < len(L4):
            car = Image.new("RGBA", (8, 110), MINT + (255,)); place(c, car, x, 860 + li * 124, 1, out)
        return c
    # S5: Meet Modenzo AI --------------------------------------------
    if t < 15.0:
        lt = t - 12.8
        for k in range(3):
            p = (lt - k * .25) / 1.4
            if 0 < p < 1: place(c, A["ring"], W / 2, 860, .25 + 2.4 * eo(p), (1 - p) * .9)
        place(c, A["logo"], W / 2, 820, bo((lt - .15) / .45) * (1 + .03 * math.sin(lt * 4)))
        place(c, word_img("Meet", 76, MUTED, "Medium"), W / 2, 1110, 1, eo((lt - .2) / .3) * (1 - eo((t - 14.75) / .25)))
        im = word_img("Modenzo AI", 132, TXT, "Bold")
        place(c, im, W / 2, 1240, .9 + .1 * eo((lt - .55) / .4), eo((lt - .55) / .3) * (1 - eo((t - 14.75) / .25)))
        return c
    # S6: reads every group 24/7 -------------------------------------
    if t < 18.0:
        lt = t - 15.0; out = 1 - eo((t - 17.75) / .25)
        caption(c, "Reads every driver group", t, 15.2, 360, 70, TXT, 17.75)
        place(c, label("24/7 · AI agents"), W / 2, 470, bo((t - 16.8) / .35), out)
        s = .58 + .05 * eio(lt / 3)
        place(c, A["feed"], W / 2, 1110 - 40 * eio(lt / 3), s * (.9 + .1 * eo(lt / .5)), eo(lt / .4) * out)
        return c
    # S7: late before broker calls -----------------------------------
    if t < 21.2:
        lt = t - 18.0; out = 1 - eo((t - 20.95) / .25)
        caption(c, "Who's running late —", t, 18.1, 340, 70, TXT, 20.95)
        caption(c, "before the broker calls", t, 19.4, 430, 70, MINT_T, 20.95)
        # zoom from full table into row 1042
        z = eio((lt - .3) / 1.6)
        card_im = A["loadtable"]; s = .48 + .42 * z
        # focal point in card coords (row 1042, ETA column)
        fx, fy = 90 + 1453 * 2000 / 2360, 90 + 150 * 2000 / 2360
        cx0, cy0 = card_im.width / 2, card_im.height / 2
        scx = W / 2 - (fx - cx0) * s * z; scy = 1050 - (fy - cy0) * s * z * .9
        place(c, card_im, scx, scy, s, eo(lt / .35) * out)
        # glow box on "~45 min late"
        if lt > 1.6:
            gx = scx + (90 + 1800 * 2000 / 2360 - cx0) * s; gy = scy + (90 + 192 * 2000 / 2360 - cy0) * s
            gw, gh = 300 * s * 1.0, 80 * s
            box = Image.new("RGBA", (int(gw) + 40, int(gh) + 40), (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((20, 20, 20 + gw, 20 + gh), 18, outline=RED + (255,), width=6)
            g = box.filter(ImageFilter.GaussianBlur(10)); g.alpha_composite(box)
            place(c, g, gx, gy, 1, eo((lt - 1.6) / .25) * out * (.75 + .25 * math.sin(t * 9)))
            place(c, label("~45 min late", 46, (60, 8, 8), RED), gx, gy + 150, bo((lt - 1.8) / .35), out)
        return c
    # S8: every load / truck / update / one place --------------------
    if t < 25.35:
        lt = t - 21.2
        segs = [(21.2, "Every load", "loadtable", .45), (22.2, "Every truck", "map", .55), (23.2, "Every update", "needs", .8)]
        if t < 24.2:
            for i, (t0, cap, key, s) in enumerate(segs):
                if t0 <= t < t0 + 1.0:
                    p = (t - t0)
                    place(c, A[key], W / 2 + (1 - eo(p / .3)) * 300, 1030, s * (1 + .04 * p), eo(p / .2))
                    place(c, label(cap, 58), W / 2, 470, bo(p / .3))
        else:
            p = t - 24.2; out = 1 - eo((t - 25.1) / .25)
            place(c, A["map"], W / 2, 760 - 40 * eo(p / .6), .42, eo(p / .3) * out)
            place(c, A["loadtable"], W / 2, 1060, .4, eo((p - .1) / .3) * out)
            place(c, A["needs"], W / 2, 1380 + 40 * (1 - eo((p - .2) / .4)), .58, eo((p - .2) / .3) * out)
            place(c, label("In one place", 58), W / 2, 420, bo(p / .3), out)
        return c
    # S9: to-dos ------------------------------------------------------
    if t < 29.4:
        lt = t - 25.35; out = 1 - eo((t - 29.15) / .25)
        caption(c, "Finds what each driver needs", t, 25.5, 360, 66, TXT, 29.15)
        caption(c, "and reminds you on time", t, 27.6, 450, 66, MINT_T, 29.15)
        im = A["todos"]; s = .62 + .1 * eio(lt / 4)
        place(c, im, W / 2 + 260 - 520 * eio(lt / 3.8), 1080, s, eo(lt / .4) * out)
        return c
    # S10: tap send ---------------------------------------------------
    if t < 32.3:
        lt = t - 29.4; out = 1 - eo((t - 32.05) / .25)
        caption(c, "Updates go out only", t, 29.6, 360, 70, TXT, 32.05)
        caption(c, "after you tap Send", t, 30.4, 450, 70, MINT_T, 32.05)
        im = A["decision"]; s = .6 + .03 * eio(lt / 2.8)
        cx, cy = W / 2, 1080
        place(c, im, cx, cy, s, eo(lt / .35) * out)
        # Send button location in card coords
        bx = 90 + 443 * 1500 / 1650; by = 90 + 524 * 1500 / 1650
        sx = cx + (bx - im.width / 2) * s; sy = cy + (by - im.height / 2) * s
        click = 31.25
        if lt > .6:
            m = eio((t - 30.2) / .9)
            px = W * .85 + (sx - W * .85) * m; py = 1600 + (sy - 1600) * m
            pr = 1 - .15 * math.exp(-((t - click) / .08) ** 2)
            place(c, CUR, px + 22, py + 30, pr, out)
            if t > click:
                q = (t - click) / .5
                if q < 1: place(c, ring(60, 8), sx, sy, .3 + 1.2 * eo(q), (1 - q))
                place(c, label("Sent ✓".replace(" ✓", "") + " to driver", 44), sx + 60, sy + 150, bo((t - click - .05) / .3), out)
        return c
    # S11: stop / start -----------------------------------------------
    if t < 35.6:
        L11a.draw(c, t, out_t=35.35); L11b.draw(c, t, out_t=35.35)
        return c
    # S12: end ---------------------------------------------------------
    lt = t - 35.6
    for k in range(2):
        p = (lt - k * .3) / 1.6
        if 0 < p < 1: place(c, A["ring"], W / 2, 640, .3 + 2.0 * eo(p), (1 - p) * .7)
    place(c, A["logo"], W / 2, 620, .72 * bo(lt / .45))
    place(c, word_img("Modenzo AI", 120, TXT, "Bold"), W / 2, 870, 1, eo((lt - .2) / .3))
    place(c, word_img("AI dispatcher assistant in Telegram", 50, MUTED, "Medium"), W / 2, 975, 1, eo((lt - .4) / .3))
    place(c, A["ai"], W / 2, 1230 + 20 * math.sin(lt * 1.2), .62, eo((lt - .6) / .4))
    cta = label("Start free  ·  @modenzoaibot", 52)
    place(c, cta, W / 2, 1500, bo((lt - 1.8) / .4) * (1 + .025 * math.sin(lt * 5)))
    return c

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for tt in map(float, sys.argv[2:]): frame(tt).convert("RGB").save(SP + f"gen/pv_{tt}.jpg", quality=82)
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))):
            p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
