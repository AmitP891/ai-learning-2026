"""Can Claude…? #2: "Grok's game looked perfect until I opened the code" (9:16, ~29 s).

Cut from the Grok vs Claude Fable long-form (Nqyr0hdKNqY). Voice = Amit's narration from the long-form;
pictures = crops of its footage plus a rebuilt, readable code panel.

Usage: python3 build_cc_grok_cheat.py LONGFORM.mp4 ALIGN_DIR OUT.mp4
ALIGN_DIR holds grokA.json / grokB.json (pocketsphinx word times for the long-form windows).
"""
import os, sys, json, tempfile
from PIL import ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cc_lib import *

LF, AL, OUT = sys.argv[1:4]
TMP = tempfile.mkdtemp(prefix="ccgrok_")
GA = json.load(open(f"{AL}/grokA.json")); GB = json.load(open(f"{AL}/grokB.json"))
CAP_Y = 300
HI = {"grok", "hidden", "9", "clean", "impressive", "code", "clear", "lives", "time", "tester", "shortcut", "tested"}
RED = (255, 70, 90)


def words_for(text, pool):
    """Find this line's aligned words in the pool (pool order matches the spoken text)."""
    import re
    want = re.findall(r"[a-z']+", text.lower())
    names = [re.sub(r"\(\d\)", "", w[0]) for w in pool]
    for i in range(len(names) - len(want) + 1):
        if names[i:i + len(want)] == want:
            return pool[i:i + len(want)]
    return None

L = {
    "H":  ("Grok left a hidden test panel in the finished game.", 107.45, 110.15, GB),
    "R1": ("Grok first, nine minutes from pressing send to a finished game.", 58.25, 62.45, GA),
    "R2": ("Second round came back clean.", 76.15, 78.10, GB),
    "R3": ("On paper, that's impressive. And it does play.", 78.45, 81.40, GB),
    "R5": ("Then I opened the code.", 104.90, 106.95, GB),
    "R6": ("From the browser console, you can clear a level instantly, set your lives, speed up time.", 110.60, 115.55, GB),
    "R7": ("That's almost certainly how its tester played through all three levels.", 115.90, 119.85, GB),
    "R8": ("It's not evil, it's a shortcut, but it means tested didn't mean what I thought.", 120.10, 126.30, GB),
}
for k, (txt, a0, a1, pool) in L.items():
    L[k] = (txt, a0, a1, words_for(txt.replace("nine", "nine"), pool))

segs, caps, over, t = [], [], [], 0.0
PAD = "pad=1080:1920:0:(oh-ih)/2:color=0x0D0D14"


def add(key, video=None, still=None, cap=True):
    global t
    txt, a0, a1, al = L[key]
    dur = round(a1 - a0, 3)
    s = {"dur": dur, "audio": [(LF, a0, 1.0)]}
    if video: s["video"] = video
    elif still: s["still"] = still; s["push"] = 0.04
    segs.append(s); t0 = t; t += dur
    if cap:
        shifted = [(w, t0 + (st - a0), t0 + (en - a0)) for w, st, en in al] if al else None
        for words, c0, c1 in timed_chunks(txt, t0, t, shifted):
            p = f"{TMP}/cap{len(caps):02d}.png"; caption_png(words, p, y=CAP_Y, hi=HI, size=80); caps.append((p, c0, c1))
    return t0


def at(key, word):
    """Timeline time of the first occurrence of `word` in line `key` (call after add)."""
    txt, a0, a1, al = L[key]
    for w, st, en in al:
        if w.startswith(word): return st - a0
    return 0.0


# ---------------------------------------------------------------- graphics
CODE = [("clearLevel()", "// skip a level"), ("setLives(n)", "// set your lives"), ("setTimeScale(s)", "// speed up time")]

def panel_bg(path, all_lines=False):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle([50, 540, 1030, 1270], 30, fill=(18, 14, 24), outline=RED, width=6)
    d.text((100, 610), "LEFT IN GROK'S FINISHED GAME", font=F(40), fill=RED, anchor="lm")
    d.text((100, 710), "window.__game = {", font=M(56), fill=(235, 235, 245), anchor="lm")
    d.text((100, 1200), "}", font=M(56), fill=(235, 235, 245), anchor="lm")
    if all_lines:
        for i in range(3): code_line(d, i)
    im.save(path)

def code_line(d, i):
    y = 810 + i * 130
    d.text((150, y), CODE[i][0], font=M(56), fill=(255, 225, 77), anchor="lm")
    d.text((150, y + 52), CODE[i][1], font=M(38), fill=(140, 140, 160), anchor="lm")

def line_png(path, i):
    im = blank(); code_line(ImageDraw.Draw(im), i); im.save(path)

def hook_png(path):
    im = blank(); d = ImageDraw.Draw(im)
    for txt, y, col in (("IT PASSED", 1420, (255, 225, 77)), ("EVERY TEST.", 1555, CYAN)):
        d.text((W / 2 + 6, y + 8), txt, font=F(112), fill=(0, 0, 0, 200), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, 200))
        d.text((W / 2, y), txt, font=F(112), fill=col, anchor="mm", stroke_width=12, stroke_fill=(20, 10, 40))
    im.save(path)

def badge_png(path, txt, col):
    im = blank(); d = ImageDraw.Draw(im)
    wdt = F(56).getlength(txt) + 70
    d.rounded_rectangle([(W - wdt) / 2, 1560, (W + wdt) / 2, 1680], 60, fill=col, outline=(0, 0, 0), width=5)
    d.text((W / 2, 1620), txt, font=F(56), fill=(255, 255, 255), anchor="mm")
    im.save(path)

def tester_png(path):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle([90, 640, 990, 1180], 30, fill=(16, 20, 30), outline=CYAN, width=6)
    d.text((W / 2, 730), "GROK'S TESTER", font=F(54), fill=CYAN, anchor="mm")
    for i, s in enumerate(["Level 1", "Level 2", "Level 3"]):
        y = 850 + i * 105
        d.ellipse([250, y - 32, 314, y + 32], fill=(57, 200, 120)); d.text((282, y), "✓", font=F(44), fill=(255, 255, 255), anchor="mm")
        d.text((350, y), f"{s} played", font=F(56), fill=(255, 255, 255), anchor="lm")
    im.save(path)

def stamp_png(path, txt):
    im = blank(); g = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    wdt = F(84).getlength(txt) + 60
    d.rounded_rectangle([(W - wdt) / 2, 60, (W + wdt) / 2, 220], 16, outline=RED, width=10)
    d.text((W / 2, 140), txt, font=F(84), fill=RED, anchor="mm")
    g = g.rotate(-8, resample=Image.BICUBIC, center=(W / 2, 150)); im.alpha_composite(g, (0, 1180)); im.save(path)

def big_png(path):
    im = blank(); d = ImageDraw.Draw(im)
    d.rounded_rectangle([110, 1330, 970, 1530], 30, fill=(10, 10, 18, 235), outline=PINK, width=8)
    d.text((W / 2, 1430), "TESTED ≠ PLAYED", font=F(92), fill=(255, 255, 255), anchor="mm")
    im.save(path)

panel_bg(f"{TMP}/panel_full.png", True); panel_bg(f"{TMP}/panel.png")
for i in range(3): line_png(f"{TMP}/line{i}.png", i)
hook_png(f"{TMP}/hook.png"); badge_png(f"{TMP}/b9.png", "GROK · 9 MINUTES", (60, 130, 255))
badge_png(f"{TMP}/cta.png", "FULL TEST ON MY CHANNEL", PINK)
tester_png(f"{TMP}/tester.png"); stamp_png(f"{TMP}/stamp.png", "USED THE CHEATS"); big_png(f"{TMP}/big.png")

# ---------------------------------------------------------------- timeline
tH = add("H", still=f"{TMP}/panel_full.png", cap=False)
over.append((f"{TMP}/hook.png", 0.0, 2.6))
tR1 = add("R1", video=(LF, L["R1"][1], "crop=608:1080:656:0,scale=1080:1920"))
over.append((f"{TMP}/b9.png", tR1 + 0.3, tR1 + 4.2))
add("R2", video=(LF, L["R2"][1], f"crop=640:700:1250:230,scale=1080:-2,{PAD}"))
add("R3", video=(LF, 84.0, f"crop=960:1080:480:0,scale=1080:1215,{PAD}"))
tR5 = add("R5", still=f"{TMP}/panel.png")
tR6 = add("R6", still=f"{TMP}/panel.png")
end6 = tR6 + (L["R6"][2] - L["R6"][1])
for i, w in enumerate(["clear", "set", "speed"]):
    over.append((f"{TMP}/line{i}.png", tR6 + at("R6", w), end6))
tR7 = add("R7", still=f"{TMP}/tester.png")
over.append((f"{TMP}/stamp.png", tR7 + at("R7", "tester"), tR7 + (L["R7"][2] - L["R7"][1])))
tR8 = add("R8", video=(LF, 86.95, f"crop=960:1080:700:0,scale=1080:1215,{PAD}"))
over.append((f"{TMP}/big.png", tR8 + at("R8", "tested"), t))
over.append((f"{TMP}/cta.png", t - 2.4, t))

total = build(segs, over + caps, OUT, TMP)
print(f"{OUT}  {total:.2f}s")
