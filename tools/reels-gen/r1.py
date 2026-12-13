import sys, math, random
from core import *
import audio

ST = 2.4; T0 = 0.0
stages = [
    ("20:00", "Bugun tinch o'tadi", "😎", 0.15),
    ("23:00", "3 ta haydovchi javob bermayapti", "🙂", 0.35),
    ("01:30", "Broker qo'ng'iroq qilyapti...", "😐", 0.6),
    ("03:00", "47 ta o'qilmagan xabar", "😵", 0.85),
    ("05:00", "6-kofe. Ko'z ochiq, miya o'chiq", "💀", 1.0),
]
bubbles = ["Trak qayerda?", "5 minutda yetaman", "Broker: ETA?", "Lumper kutyapti", "Shina yorildi", "BOL yubordim",
           "Appointment o'tib ketdi!", "Javob bering!!", "Qayerdasiz?", "Detention?", "GPS ishlamayapti", "Hozir yetaman"]
END = ST * 5; DUR = END + 3.6
rnd = random.Random(7)
bpos = [((200 if i % 2 == 0 else 880) + rnd.uniform(-30, 30), 830 + (i // 2) * 65 + rnd.uniform(-10, 10), rnd.uniform(-7, 7)) for i in range(len(bubbles))]
bimgs = []
for b in bubbles:
    ti = text_img(b, "SemiBold", 32, WHITE, maxw=330)
    p = pill(ti.width + 44, ti.height + 26, (40, 52, 90, 235), r=28)
    p.alpha_composite(ti, (22, 15)); bimgs.append(p)
header = text_img("Dispetcherning tungi smenasi:\n5 bosqich", "Black", 66, WHITE, maxw=980)

def frame(t):
    if t >= END:
        c = gradient(NAVY, NAVY2); te = t - END
        end_card(c, te, "AI guruhlarni 24/7 o'qiydi", "Qaysi bosqichdasiz? 1–5 yozing", None)
        paste(c, emoji("👇", 90), W / 2, 1480, alpha=ease_out((te - 1.1) / .3))
        return c
    k = int(t // ST); lt = t - k * ST
    time_s, cap, em, stress = stages[k]
    prev = stages[k - 1][3] if k else 0
    s = prev + (stress - prev) * ease_out(lt / .6)
    top = mix(NAVY, (60, 10, 18), s * .8); bot = mix(NAVY2, (120, 20, 30), s * .7)
    c = gradient(top, bot)
    shake = (s ** 2) * 18 * (1 if k >= 3 else .3)
    sx = math.sin(t * 53) * shake; sy = math.cos(t * 41) * shake
    # flying chat bubbles (grow with stress)
    nb = int(len(bubbles) * clamp((s - .25) / .75)) if k >= 1 else 0
    for i in range(nb):
        x, y, r = bpos[i]
        paste(c, bimgs[i], x + sx * .5, y + sy * .5, scale=back_out((lt + (k * ST) - i * .25) / .3) if k == 3 else 1.0, alpha=.8, rot=r)
    paste(c, header, W / 2 + sx * .3, 360)
    # stage number dots
    for i in range(5):
        on = i <= k
        d = pill(110, 110, (MINT if s < .5 else (YEL if s < .8 else RED)) + (255,) if on else (255, 255, 255, 40))
        n = text_img(str(i + 1), "Black", 58, NAVY if on else WHITE)
        d.alpha_composite(n, ((110 - n.width) // 2, (110 - n.height) // 2 + 3))
        paste(c, d, W / 2 + (i - 2) * 140, 540, scale=back_out(lt / .35) if i == k else 1.0)
    paste(c, text_img(time_s, "Black", 150, YEL if k < 3 else RED), W / 2 + sx, 720 + sy, scale=back_out(lt / .3))
    paste(c, emoji(em, 300), W / 2 + sx, 1000 + sy, scale=back_out((lt - .1) / .35), rot=math.sin(t * 20) * 6 * s if k >= 3 else 0)
    cp = text_img(cap, "ExtraBold", 74, WHITE, maxw=900)
    bg = pill(cp.width + 70, cp.height + 40, (0, 0, 0, 150), r=40); bg.alpha_composite(cp, (35, 22))
    paste(c, bg, W / 2 + sx, 1260 + sy, alpha=ease_out((lt - .15) / .25), scale=0.9 + 0.1 * ease_out((lt - .15) / .25))
    # stress meter
    bar = Image.new("RGBA", (760, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
    d.rounded_rectangle((0, 0, 759, 33), 17, fill=(255, 255, 255, 40))
    d.rounded_rectangle((0, 0, max(34, int(759 * s)), 33), 17, fill=(MINT if s < .5 else (YEL if s < .8 else RED)) + (255,))
    paste(c, bar, W / 2, 1420)
    paste(c, text_img("STRESS", "Bold", 34, GREY), W / 2, 1470)
    return c

if __name__ == "__main__":
    out = sys.argv[1]
    cuts = [i * ST for i in range(1, 5)] + [END]
    audio.track(DUR, bpm=124, whooshes=cuts, pops=[.05] + cuts, dings=[END + .3], tense=True, stop_at=END, out="r1.wav")
    if len(sys.argv) > 2:
        for tt in map(float, sys.argv[2:]): frame(tt).convert("RGB").save(f"r1_{tt}.jpg", quality=80)
    else:
        encode(frame, int(DUR * FPS), out, "r1.wav")
