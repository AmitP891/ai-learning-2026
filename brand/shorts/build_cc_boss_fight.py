"""Can Claude…? #1: "Can Claude make a boss fight?" (9:16, ~27 s).

Cut from the boss-fight long-form (bM0CGRnKVwo) and the Bit Level 1 teaser. Voice = Amit's narration
from the long-form; pictures = the 9:16 teaser, a rebuilt round-1 black opening and score cards.

Usage: python3 build_cc_boss_fight.py LONGFORM.mp4 TEASER_9x16.mp4 ALIGN_DIR OUT.mp4
ALIGN_DIR holds bossA.json / bossB.json (pocketsphinx word times for the long-form windows).
"""
import os, sys, json, tempfile
from PIL import ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cc_lib import *

LF, TZ, AL, OUT = sys.argv[1:5]
TMP = tempfile.mkdtemp(prefix="ccboss_")
A = json.load(open(f"{AL}/bossA.json")); Bw = json.load(open(f"{AL}/bossB.json"))
CAP_Y = 650
HI = {"claude", "3", "3/10", "black", "swipe", "bigger", "8", "homework", "exciting"}

# line: (text, audio start, audio end, aligned words or None)
L = {
    1: ("This boss fight was made entirely with code.", 0.00, 2.80, A[0:8]),
    2: ("Claude Code wrote every frame and every sound.", 5.62, 8.66, A[14:22]),
    3: ("And then, it marked its own homework.", 8.82, 10.93, A[22:29]),
    4: ("And its first attempt scored a three out of ten.", 11.70, 14.10, A[29:39]),
    5: ("And the hook? Three,", 149.80, 151.30, Bw[10:14]),
    6: ("because the first two seconds were a black screen, and on shorts, that's exactly when people swipe away.", 151.70, 157.05, Bw[14:32]),
    7: ("Open on the most exciting moment. Make Bit bigger.", 159.92, 163.90, Bw[41:50]),
    8: ("The hook went from three to eight.", 181.78, 183.75, None),
}

tz = lambda s, vf="scale=1080:1920": (TZ, s, vf)
DARK = "scale=1080:1920,eq=brightness=-0.28:saturation=0.7"
segs, caps, t = [], [], 0.0


def add(line, dur, video=None, color=None, tz_audio=None, a_off=0.0, cap=True):
    """Add one segment carrying (part of) a voice line."""
    global t
    text, a0, a1, al = L[line]
    s = {"dur": dur, "audio": [(LF, a0 + a_off, 1.0)]}
    if video: s["video"] = video
    else: s["color"] = color or (0, 0, 0)
    if tz_audio is not None: s["audio"].append((TZ, tz_audio, 0.22))
    segs.append(s); t += dur
    return t - dur


def caption_line(line, seg_t0):
    text, a0, a1, al = L[line]
    shifted = [(w, seg_t0 + (st - a0), seg_t0 + (en - a0)) for w, st, en in al] if al else None
    for words, c0, c1 in timed_chunks(text, seg_t0, seg_t0 + (a1 - a0), shifted):
        p = f"{TMP}/cap{len(caps):02d}.png"
        caption_png(words, p, y=CAP_Y, hi=HI, size=84)
        caps.append((p, c0, c1))


# graphics
def hook_png(path):
    im = blank(); d = ImageDraw.Draw(im)
    for txt, y, col in (("CAN CLAUDE MAKE", 680, (255, 225, 77)), ("A BOSS FIGHT?", 815, CYAN)):
        d.text((W / 2 + 6, y + 8), txt, font=F(94), fill=(0, 0, 0, 200), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, 200))
        d.text((W / 2, y), txt, font=F(94), fill=col, anchor="mm", stroke_width=12, stroke_fill=(20, 10, 40))
    im.save(path)

def score_png(path, txt, col, sub):
    im = blank(); d = ImageDraw.Draw(im)
    d.rounded_rectangle([190, 900, 890, 1330], 40, fill=(10, 10, 18, 235), outline=col, width=10)
    d.text((W / 2, 980), sub, font=F(58), fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1170), txt, font=F(230), fill=col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    im.save(path)

def press_start_png(path, on):
    im = blank(); d = ImageDraw.Draw(im)
    d.text((W / 2, 1000), "ROUND 1 · FIRST 2 SECONDS", font=F(46), fill=(150, 150, 170), anchor="mm")
    if on: d.text((W / 2, 1180), "PRESS START", font=M(84), fill=(255, 255, 255), anchor="mm")
    im.save(path)

def swipe_png(path):
    im = blank(); d = ImageDraw.Draw(im)
    x, y = W / 2, 1450
    d.polygon([(x, y - 170), (x - 90, y - 60), (x - 35, y - 60), (x - 35, y + 90), (x + 35, y + 90), (x + 35, y - 60), (x + 90, y - 60)], fill=PINK)
    d.text((x, y + 160), "SWIPE", font=F(64), fill=PINK, anchor="mm")
    im.save(path)

def cta_png(path):
    im = blank(); d = ImageDraw.Draw(im)
    d.rounded_rectangle([140, 1560, 940, 1700], 70, fill=PINK, outline=(0, 0, 0), width=6)
    d.text((W / 2, 1630), "FULL BUILD ON MY CHANNEL", font=F(52), fill=(255, 255, 255), anchor="mm")
    im.save(path)

hook_png(f"{TMP}/hook.png"); score_png(f"{TMP}/s3.png", "3/10", (255, 70, 90), "HOOK SCORE, ROUND 1")
score_png(f"{TMP}/s38.png", "3 → 8", (57, 255, 136), "HOOK SCORE, ROUND 2")
press_start_png(f"{TMP}/ps_on.png", True); press_start_png(f"{TMP}/ps_off.png", False)
swipe_png(f"{TMP}/swipe.png"); cta_png(f"{TMP}/cta.png")

# ---------------------------------------------------------------- timeline
over = []
t1 = add(1, 2.80, video=tz(0.0), tz_audio=0.0)                      # flash: the finished fight
over.append((f"{TMP}/hook.png", 0.0, 2.6))
t2 = add(2, 3.04, video=tz(4.6), tz_audio=4.6); caption_line(2, t2)
t3 = add(3, 2.11, video=tz(7.7), tz_audio=7.7); caption_line(3, t3)
t4 = add(4, 2.40, video=tz(9.9, DARK)); caption_line(4, t4)
three_at = t4 + (A[35][1] - L[4][1])                                 # "three"
over.append((f"{TMP}/s3.png", three_at, t4 + 2.40))
t5 = add(5, 1.50, color=(0, 0, 0)); caption_line(5, t5)
t6 = add(6, 5.35, color=(0, 0, 0)); caption_line(6, t6)
for k in range(int((t6 + 5.35 - t5) / 0.5)):                          # blinking PRESS START, like round 1
    over.append((f"{TMP}/ps_on.png" if k % 2 == 0 else f"{TMP}/ps_off.png", t5 + k * 0.5, t5 + (k + 1) * 0.5))
swipe_at = t6 + (Bw[30][1] - L[6][1])
over.append((f"{TMP}/swipe.png", swipe_at, t6 + 5.35))
t7 = add(7, 1.40, video=tz(0.0), tz_audio=0.0)                       # "open on the most exciting moment"
segs[-1]["audio"][0] = (LF, L[7][1], 1.0)
t7b = add(7, 2.58, video=tz(13.6), tz_audio=13.6, a_off=1.40)
caption_line(7, t7)
t8 = add(8, 1.97, video=tz(15.4, DARK)); caption_line(8, t8)
over.append((f"{TMP}/s38.png", t8 + 0.2, t8 + 1.97))
t9 = t
segs.append({"dur": 3.6, "video": tz(16.4), "audio": [(TZ, 16.4, 0.85)]})
over.append((f"{TMP}/cta.png", t9 + 0.3, t9 + 3.6))

total = build(segs, over + caps, OUT, TMP)
print(f"{OUT}  {total:.2f}s")
