import sys, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.argv_saved = sys.argv; sys.argv = [sys.argv[0], "noop"]
import promo4_base as P
sys.argv = sys.argv_saved
W, H, FPS = P.W, P.H, P.FPS
bm = json.load(open(P.SP + "gen/beatmap.json")); b0, per = bm["b0"], bm["per"]
BOUND = sorted(bm["snap"].values())
STY = ["zoom", "whip", "flash", "morph"]
STYLE = {b: STY[i % 4] for i, b in enumerate(BOUND)}
STYLE[BOUND[3]] = "flash"      # into 'Meet' on the drop
STYLE[BOUND[4]] = "zoom"       # logo -> UI
STYLE[BOUND[-1]] = "flash"     # into end
D = 0.22
G = P.G

def motion(img, amt):
    if amt < .02: return img
    k = int(2 + amt * 90); a = np.asarray(img).astype(np.float32)
    pad = np.pad(a, ((0, 0), (k, k), (0, 0)), mode="edge"); cs = np.cumsum(pad, axis=1)
    out = (cs[:, 2 * k:] - cs[:, :-2 * k]) / (2 * k)
    return Image.fromarray(np.clip(out[:, :a.shape[1]], 0, 255).astype(np.uint8), "RGBA")

def scaled(img, s, cx=W / 2, cy=H / 2):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); P.place(c, img, cx, cy, s, 1.0); return c

def green_overlay(c, a, light=False):
    if a <= 0: return c
    ov = Image.new("RGBA", (W, H), G + (int(255 * a),)); c = c.copy(); c.alpha_composite(ov); return c

def post(c, t):
    for B in BOUND:
        if abs(t - B) < D:
            st = STYLE[B]; out = t < B
            p = (t - (B - D)) / D if out else 1 - (t - B) / D   # 0 far .. 1 at cut
            p = max(0, min(1, p)); e = p * p
            if st == "zoom":
                c = scaled(c, 1 + (.45 if out else .35) * e)
                if e > .05: c = c.filter(ImageFilter.BoxBlur(int(22 * e)))
                c = Image.blend(c, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .25 * e)
            elif st == "whip":
                dx = (-1 if out else 1) * W * .45 * e
                cc = Image.new("RGBA", (W, H), (0, 0, 0, 255)); P.place(cc, c, W / 2 + dx, H / 2, 1, 1); c = motion(cc, e)
            elif st == "flash":
                c = green_overlay(c, .95 * e ** .8)
                glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r = 200 + 900 * e
                ImageDraw.Draw(glow).ellipse((W / 2 - r, H / 2 - r * .7, W / 2 + r, H / 2 + r * .7), fill=(230, 255, 240, int(160 * e)))
                c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
            elif st == "morph":
                s = 1 - .55 * e; frame = P.rounded(c, int(40 + 160 * e))
                bg = Image.new("RGBA", (W, H), P.DARK + (255,)); P.place(bg, frame, W / 2, H / 2, s, 1)
                rr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); w2, h2 = W * s / 2, H * s / 2
                ImageDraw.Draw(rr).rounded_rectangle((W / 2 - w2, H / 2 - h2, W / 2 + w2, H / 2 + h2), int((40 + 160 * e) * s), fill=G + (int(255 * min(1, e * 1.3)),))
                bg.alpha_composite(rr); c = bg
            break
    # beat pulse
    k = math.floor((t - b0) / per); tb = b0 + k * per
    if k >= 0 and t >= tb:
        down = (k % 4 == 0); amp = .022 if down else .01
        bump = amp * math.exp(-(t - tb) / .11)
        if bump > .002: c = scaled(c, 1 + bump)
    return c

def frame(t): return post(P.frame(t), t)

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for tt in map(float, sys.argv[2:]): frame(tt).convert("RGB").save(P.SP + f"gen/n_{tt}.jpg", quality=80)
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))):
            pr.stdin.write(frame(i / FPS).convert("RGB").tobytes())
        pr.stdin.close(); pr.wait()
