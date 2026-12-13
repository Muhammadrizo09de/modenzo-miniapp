import sys, math
from core import *
import audio

HOOK = 2.4; NO = 1.2; LIST = 6.6; OK = 2.0
T_NO = HOOK; T_LIST = HOOK + NO; T_OK = T_LIST + LIST; END = T_OK + OK; DUR = END + 3.8
ai = ["Guruhlarni 24/7 o'qiydi", "GPS'ni tekshiradi", "Sizga qisqa javob beradi"]
you = ["Broker bilan gaplashasiz", "Yuk topasiz", "Qarorni siz qabul qilasiz"]

def card(txt, col):
    ti = text_img(txt, "Bold", 44, WHITE, maxw=400)
    p = pill(470, ti.height + 50, col + (255,), r=30)
    p.alpha_composite(ti, ((470 - ti.width) // 2, 27)); return p
ai_c = [card(x, (24, 90, 80)) for x in ai]; you_c = [card(x, (60, 50, 120)) for x in you]

def frame(t):
    c = gradient(NAVY, NAVY2)
    if t < T_NO:
        cm = text_img("«Yaqinda ishni AI olib qo'yadi»", "SemiBold", 48, WHITE, maxw=760)
        b = pill(cm.width + 80, cm.height + 110, (34, 44, 80, 255), r=36)
        b.alpha_composite(text_img("Izohlardan 💬".replace(" 💬", ""), "Bold", 32, GREY), (40, 22))
        b.alpha_composite(cm, (40, 70))
        paste(c, b, W / 2, 560, scale=back_out(t / .35))
        paste(c, emoji("😂", 110), W / 2 + b.width / 2 - 30, 500, scale=back_out((t - .3) / .3))
        paste(c, text_img("AI dispetcherni ishsiz qoldiradimi?", "Black", 96, WHITE, maxw=960), W / 2, 900, scale=back_out((t - .5) / .35))
        paste(c, emoji("🤖", 260), W / 2, 1240, scale=back_out((t - .9) / .35), rot=10 * math.sin(t * 5))
        return c
    if t < T_LIST:
        lt = t - T_NO
        paste(c, text_img("Yo'q.", "Black", 260, RED), W / 2, 800, scale=back_out(lt / .3))
        paste(c, text_img("Mana nega 👇".replace(" 👇", ""), "ExtraBold", 80, WHITE), W / 2, 1050, alpha=ease_out((lt - .3) / .3))
        paste(c, emoji("👇", 120), W / 2, 1200, scale=back_out((lt - .5) / .3))
        return c
    if t < END:
        lt = t - T_LIST
        paste(c, text_img("AI", "Black", 80, MINT), 290, 400); paste(c, emoji("🤖", 100), 290, 510)
        paste(c, text_img("Siz", "Black", 80, (180, 160, 255)), 790, 400); paste(c, emoji("🧑‍💻", 100) if False else emoji("😎", 100), 790, 510)
        d = ImageDraw.Draw(c); d.line((540, 360, 540, 1300), fill=(255, 255, 255, 60), width=4)
        for i in range(3):
            ta = i * 2.1; tb = ta + 1.0
            paste(c, ai_c[i], 290, 700 + i * 220, scale=back_out((lt - ta) / .3), alpha=clamp((lt - ta) / .1))
            paste(c, you_c[i], 790, 700 + i * 220, scale=back_out((lt - tb) / .3), alpha=clamp((lt - tb) / .1))
        if t >= T_OK:
            ot = t - T_OK
            ov = Image.new("RGBA", (W, H), (9, 18, 42, int(248 * ease_out(ot / .25)))); c.alpha_composite(ov)
            paste(c, emoji("✅", 180), W / 2, 700, scale=back_out((ot - .1) / .3))
            paste(c, text_img("Sizning OK'ingizsiz haydovchilarga yozmaydi", "Black", 84, WHITE, maxw=940), W / 2, 980, scale=back_out((ot - .2) / .3))
        return c
    te = t - END
    end_card(c, te, "AI ishni olmaydi — tungi charchoqni oladi", "Siz-chi? Ha yoki Yo'q — izohda", None)
    paste(c, emoji("👇", 90), W / 2, 1480, scale=back_out((te - 1.2) / .3))
    return c

if __name__ == "__main__":
    out = sys.argv[1]
    cuts = [T_NO, T_LIST, T_OK, END]
    pops = [T_LIST + i * 2.1 for i in range(3)] + [T_LIST + i * 2.1 + 1 for i in range(3)]
    audio.track(DUR, bpm=112, bass=(45, 41, 43, 40), whooshes=cuts, pops=pops, dings=[T_OK + .1, END + .4], stop_at=END + 3.4, out="r3.wav")
    if len(sys.argv) > 2:
        for tt in map(float, sys.argv[2:]): frame(tt).convert("RGB").save(f"r3_{tt}.jpg", quality=80)
    else:
        encode(frame, int(DUR * FPS), out, "r3.wav")
