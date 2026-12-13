import sys, math
from core import *
import audio

INTRO = 1.8; ST = 2.3
slides = [
    ((126, 58, 242), (40, 14, 110), "4 812", "marta yozdingiz:", "\"Trak qayerda?\"", "🚛"),
    ((255, 94, 58), (120, 20, 30), "2 soat", "o'rtacha davom etdi:", "\"5 minutda yetaman\"", "⏳"),
    ((20, 170, 120), (6, 60, 50), "1 263", "ta tungi qo'ng'iroq", "brokerlardan", "📞"),
    ((230, 60, 140), (90, 10, 60), "6 ☕", "kuniga kofe", "(shifokor bilmasin)", "😅"),
    ((40, 110, 255), (10, 30, 100), "Top so'z", "yilning eng ko'p yozilgani:", "\"Checking...\"", "🏆"),
]
END = INTRO + ST * len(slides); DUR = END + 4.0
conf = Confetti(110, 4)

def frame(t):
    if t < INTRO:
        c = gradient((25, 25, 35), (5, 5, 10))
        for i, col in enumerate([(126, 58, 242), (255, 94, 58), (20, 170, 120), (230, 60, 140)]):
            r = 300 + 120 * math.sin(t * 2 + i)
            blob = Image.new("RGBA", (int(r * 2) + 300, int(r * 2) + 300), (0, 0, 0, 0))
            ImageDraw.Draw(blob).ellipse((150, 150, r * 2 + 149, r * 2 + 149), fill=col + (150,))
            blob = blob.filter(ImageFilter.GaussianBlur(60))
            paste(c, blob, W / 2 + 300 * math.cos(t * 1.5 + i * 1.6), 960 + 400 * math.sin(t * 1.2 + i * 1.6))
        paste(c, text_img("Sizning", "Bold", 64, WHITE), W / 2, 640, alpha=ease_out(t / .3))
        paste(c, text_img("2026", "Black", 260, WHITE), W / 2, 830, scale=back_out((t - .1) / .4))
        paste(c, text_img("Wrapped", "Black", 150, YEL), W / 2, 1040, scale=back_out((t - .3) / .4))
        paste(c, text_img("dispetcher versiyasi 🚛".replace(" 🚛", ""), "ExtraBold", 66, WHITE), W / 2, 1210, alpha=ease_out((t - .6) / .3))
        paste(c, emoji("🚛", 110), W / 2, 1340, scale=back_out((t - .8) / .3))
        return c
    if t >= END:
        c = gradient(NAVY, NAVY2); te = t - END
        end_card(c, te, "2027 da: guruhlarni AI o'qiydi, siz uxlaysiz", "Dispetcher do'stingizga yuboring", None)
        paste(c, emoji("📩", 90), W / 2, 1480, scale=back_out((te - 1.3) / .3))
        paste(c, text_img("* hazil statistika", "Medium", 30, GREY), W / 2, 1560)
        return c
    k = int((t - INTRO) // ST); lt = t - INTRO - k * ST
    top, bot, big, l1, l2, em = slides[k]
    c = gradient(top, bot)
    # big rotating shapes
    sh = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((0, 0, 899, 899), 200, fill=(255, 255, 255, 28))
    paste(c, sh, 900, 380, rot=(t * 25) % 360)
    paste(c, sh, 150, 1600, rot=(-t * 20) % 360, scale=.8)
    if k == len(slides) - 1: conf.draw(c, lt)
    paste(c, text_img(f"{k + 1}/{len(slides)}", "Bold", 40, WHITE), W / 2, 330, alpha=.8)
    paste(c, text_img(l1, "Bold", 64, WHITE, maxw=950), W / 2, 560, alpha=ease_out(lt / .25))
    if big.replace(" ", "").isdigit():
        n = int(big.replace(" ", "")); v = int(n * ease_out(lt / .9)); shown = f"{v:,}".replace(",", " ")
    else:
        shown = big
    if shown.endswith(" ☕"):
        shown = shown[:-2]; paste(c, emoji("☕", 200), W / 2 + 210, 790, scale=back_out((lt - .2) / .3))
        paste(c, text_img(shown, "Black", 280, WHITE), W / 2 - 90, 790, scale=back_out(lt / .35))
    else:
        paste(c, text_img(shown, "Black", 230 if len(shown) <= 6 else 170, WHITE, stroke=0), W / 2, 790, scale=back_out(lt / .35))
    paste(c, text_img(l2, "ExtraBold", 78, YEL, maxw=950), W / 2, 1040, scale=back_out((lt - .35) / .3))
    paste(c, emoji(em, 220), W / 2, 1290, scale=back_out((lt - .55) / .3), rot=8 * math.sin(t * 4))
    return c

if __name__ == "__main__":
    out = sys.argv[1]
    cuts = [INTRO + i * ST for i in range(len(slides))] + [END]
    audio.track(DUR, bpm=120, bass=(48, 45, 41, 43), whooshes=cuts, pops=[c + .45 for c in cuts[:-1]], dings=[.4, END + .5], stop_at=END + 3.5, out="r2.wav")
    if len(sys.argv) > 2:
        for tt in map(float, sys.argv[2:]): frame(tt).convert("RGB").save(f"r2_{tt}.jpg", quality=80)
    else:
        encode(frame, int(DUR * FPS), out, "r2.wav")
