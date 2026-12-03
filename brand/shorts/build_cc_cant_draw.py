"""Can Claude…? #3: "I can't draw, so I described my robot to Claude" (9:16, ~22 s).

Voice = Amit's ElevenLabs take. Pictures: a deliberately bad scribble, the description typed into a chat
box, the three original concepts (brand/bit/design-options.png), quick cuts of Bit as presenter, pet and
comic hero, Bit Level 3 gameplay, and Bit himself.

Usage: python3 build_cc_cant_draw.py VO.mp3 VO_WORDS.json REPO_ROOT OUT.mp4
"""
import os, sys, json, math, random, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cc_lib import *

VO, VW, ROOT, OUT = sys.argv[1:5]
TMP = tempfile.mkdtemp(prefix="ccdraw_")
V = json.load(open(VW))
R = lambda p: os.path.join(ROOT, p)
TEASER = R("brand/motion/bit-level-1/out/teaser_9x16.mp4")
CAP_Y = 300
HI = {"draw", "described", "pink", "screen", "code", "three", "this", "presenter", "pet", "comic", "hero", "games", "player", "draw."}

# lines: text, audio start, audio end, aligned words
L = {
    1: ("I can't draw. So I described my robot to Claude instead.", 0.00, 5.25, V[0:11]),
    2: ("Pink. A screen for a face. A little code sign on his chest.", 5.25, 9.45, V[11:24]),
    3: ("It gave me three robots. I picked this one.", 9.45, 12.75, V[24:33]),
    4: ("Then he became my presenter, a pet, a comic hero.", 12.75, 16.68, V[33:43]),
    5: ("And now Claude builds whole games where he's the player.", 16.68, 19.85, V[43:53]),
    6: ("Not bad for a guy who can't draw.", 19.85, 22.05, V[53:61]),
}
w = lambda i: V[i][1]          # time of word i in the take (= timeline time: the take runs straight through)

# ---------------------------------------------------------------- graphics
def scribble_png(path):
    """A proudly terrible robot drawing on a sheet of paper."""
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([140, 420, 940, 1300], fill=(244, 238, 224))
    rnd = random.Random(4)
    def wob(pts, width=9):
        out = [(x + rnd.uniform(-9, 9), y + rnd.uniform(-9, 9)) for x, y in pts]
        d.line(out, fill=(40, 40, 50), width=width, joint="curve")
    def box(x0, y0, x1, y1):
        n = 6; pts = []
        for (ax, ay), (bx, by) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
            pts += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
        wob(pts + [pts[0]])
    box(400, 560, 690, 800)                     # head, lopsided
    box(430, 830, 650, 1100)                    # body
    wob([(440, 900), (300, 960), (260, 1040)]); wob([(650, 880), (790, 820), (830, 760)])
    wob([(480, 1100), (470, 1230)]); wob([(600, 1100), (630, 1225)])
    d.ellipse([465, 640, 505, 690], fill=(40, 40, 50)); d.ellipse([590, 655, 625, 700], fill=(40, 40, 50))
    wob([(480, 740), (540, 765), (610, 735)], 7); wob([(545, 560), (555, 480)]); d.ellipse([538, 455, 578, 495], outline=(40, 40, 50), width=7)
    im.save(path)

def chat_bg(path):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle([70, 560, 1010, 1260], 36, fill=(24, 24, 34), outline=(70, 70, 90), width=4)
    d.text((120, 630), "Claude", font=F(44), fill=(217, 119, 87), anchor="lm")
    d.text((120, 700), "You:", font=F(40), fill=(130, 130, 150), anchor="lm")
    im.save(path)

PROMPT = [("A pink robot.", 790), ("A screen for a face.", 880), ("A little </> on his chest.", 970)]
def prompt_png(path, k):
    im = blank(); d = ImageDraw.Draw(im)
    for txt, y in PROMPT[:k + 1]:
        d.text((120, y), txt, font=F(58), fill=(255, 255, 255), anchor="lm")
    im.save(path)

def hook_png(path):
    im = blank(); d = ImageDraw.Draw(im)
    d.text((W / 2 + 6, 1468), "I CAN'T DRAW.", font=F(120), fill=(0, 0, 0, 200), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, 200))
    d.text((W / 2, 1460), "I CAN'T DRAW.", font=F(120), fill=(255, 225, 77), anchor="mm", stroke_width=12, stroke_fill=(20, 10, 40))
    im.save(path)

def options_bg(path):
    im = Image.new("RGB", (W, H), BG)
    o = Image.open(R("brand/bit/design-options.png")).convert("RGB").resize((1080, 516), Image.LANCZOS)
    im.paste(o, (0, 700)); im.save(path)

def pick_png(path):
    """Dim B and C, ring A (Bit)."""
    im = blank(); d = ImageDraw.Draw(im)
    d.rectangle([360, 700, 1080, 1216], fill=(13, 13, 20, 170))
    d.rounded_rectangle([12, 690, 352, 1226], 30, outline=PINK, width=10)
    im.save(path)

def label_png(path, txt):
    im = blank(); d = ImageDraw.Draw(im)
    wd = F(64).getlength(txt) + 70
    d.rounded_rectangle([(W - wd) / 2, 1500, (W + wd) / 2, 1620], 60, fill=PINK, outline=(0, 0, 0), width=5)
    d.text((W / 2, 1560), txt, font=F(64), fill=(255, 255, 255), anchor="mm")
    im.save(path)

def bit_end(path):
    im = Image.new("RGB", (W, H), BG)
    b = Image.open(R("brand/bit/bit.png")).convert("RGBA"); b = b.resize((660, 770), Image.LANCZOS)
    im.paste(b, ((W - 660) // 2, 560), b); im.save(path)

scribble_png(f"{TMP}/scribble.png"); chat_bg(f"{TMP}/chat.png"); hook_png(f"{TMP}/hook.png")
for k in range(3): prompt_png(f"{TMP}/p{k}.png", k)
options_bg(f"{TMP}/options.png"); pick_png(f"{TMP}/pick.png"); bit_end(f"{TMP}/bitend.png")
for t in ("PRESENTER", "PET", "COMIC HERO"): label_png(f"{TMP}/l_{t}.png", t)
label_png(f"{TMP}/cta.png", "MEET BIT ON MY CHANNEL")

# ---------------------------------------------------------------- timeline (the take runs straight through)
segs, over, caps = [], [], []
def seg(t0, t1, **kw):
    s = {"dur": round(t1 - t0, 3), "audio": [(VO, t0, 1.0)]}
    bed = kw.pop("bed", 0.10)
    if bed: s["audio"].append((TEASER, (2.0 + t0) % 16, bed))
    s.update(kw); segs.append(s)

so = w(3) - 0.15                                    # "So I described…"
seg(0.0, so, still=f"{TMP}/scribble.png")
seg(so, 5.25, still=f"{TMP}/chat.png")
seg(5.25, 9.45, still=f"{TMP}/chat.png")
seg(9.45, 12.75, still=f"{TMP}/options.png")
pet, comic = w(38) - 0.05, w(40) - 0.05             # "a pet", "a comic hero"
seg(12.75, pet, video=(R("content/videos/2026-10-22-meet-bit.mp4"), 12.0, "crop=864:1536:216:384,scale=1080:1920"))
seg(pet, comic, video=(R("content/videos/2026-11-29-bit-pet-short.mp4"), 37.6, "crop=600:1067:240:330,scale=1080:1920"))
seg(comic, 16.68, video=(R("content/videos/2026-11-28-bug-patrol-ep1-v2.mp4"), 23.2, "scale=1080:1920"))
seg(16.68, 19.85, video=(R("brand/motion/bit-level-3/out/level3_9x16.mp4"), 5.0, "scale=1080:1920"), bed=0)
seg(19.85, 22.05, still=f"{TMP}/bitend.png")
T = 22.05

over.append((f"{TMP}/hook.png", 0.0, so))
for k, i in enumerate([11, 12, 17]):                # "pink", "a screen", "a little"
    over.append((f"{TMP}/p{k}.png", w(i), 9.45))
over.append((f"{TMP}/pick.png", w(31) - 0.05, 12.75))   # "this one"
over += [(f"{TMP}/l_PRESENTER.png", 12.9, pet), (f"{TMP}/l_PET.png", pet, comic), (f"{TMP}/l_COMIC HERO.png", comic, 16.68)]
over.append((f"{TMP}/cta.png", 20.2, T))

for n, (text, a0, a1, al) in L.items():
    if n == 1:                                        # hook text carries "I can't draw."
        text, al, a0 = "So I described my robot to Claude instead.", al[3:], so
    for words, c0, c1 in timed_chunks(text, a0, a1, al):
        p = f"{TMP}/cap{len(caps):02d}.png"; caption_png(words, p, y=CAP_Y, hi=HI, size=80); caps.append((p, c0, c1))

total = build(segs, over + caps, OUT, TMP)
print(f"{OUT}  {total:.2f}s")
