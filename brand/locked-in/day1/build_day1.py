"""LOCKED IN · Day 1 — picture renderer.

Renders 1080x1920 @30fps from the 9 scene stills (800x1422 captures) with
per-shot camera moves, shakes, red flicker, captions, rule/code/countdown
cards and the end choice card. Audio is built separately (build_audio.py).

Usage: python3 build_day1.py OUT_SILENT.mp4 [--preview]
"""
import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
D = "/home/claude/ai-learning-2026/brand/locked-in/day1/"
F = "/usr/share/fonts/opentype/inter/"
SRC = {i: Image.open(f"{D}hires/s{i}.jpg").convert("RGB") for i in range(1, 10)}
SW, SH = 800, 1422  # layout coords; sources are 1152x2048
K = 1152 / 800

def font(sz, w="ExtraBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", sz)

# ---------------------------------------------------------------- timeline
# (t0, t1, scene, (cx,cy,w) start, (cx,cy,w) end, extras)
SHOTS = [
    (0.0, 2.5, 1, (400, 711, 800), (400, 690, 700), {"slam": 0.15, "flicker": (0.0, 0.9)}),
    (2.5, 4.9, 1, (240, 560, 470), (240, 540, 410), {}),
    (4.9, 7.2, 2, (560, 560, 620), (470, 600, 560), {"crackle": True}),
    (7.2, 9.2, 2, (400, 711, 800), (400, 760, 690), {"flicker": (7.2, 9.2)}),
    (9.2, 11.6, 3, (400, 711, 800), (400, 640, 620), {"bangs": [9.6, 10.15, 10.7, 11.2]}),
    (11.6, 14.0, 3, (230, 600, 430), (580, 600, 430), {}),
    (14.0, 16.4, 4, (400, 711, 800), (400, 640, 620), {"snap": True}),
    (16.4, 18.6, 5, (400, 760, 800), (420, 740, 700), {}),
    (18.6, 20.8, 5, (520, 560, 580), (540, 540, 500), {}),
    (20.8, 22.4, 6, (250, 560, 520), (250, 540, 480), {}),
    (22.4, 23.9, 6, (420, 711, 800), (470, 760, 600), {}),
    (23.9, 26.0, 7, (400, 711, 800), (400, 711, 700), {}),
    (26.0, 27.6, 7, (380, 820, 430), (380, 830, 360), {}),
    (27.6, 29.8, 8, (400, 711, 800), (470, 700, 680), {}),
    (29.8, 31.9, 8, (600, 560, 440), (620, 560, 400), {}),
    (31.9, 33.3, 3, (400, 560, 560), (400, 560, 470), {}),
    (33.3, 34.7, 3, (400, 560, 420), (400, 560, 370), {"bangs": [33.5, 34.0]}),
    (34.7, 36.9, 9, (400, 711, 800), (380, 660, 700), {}),
    (36.9, 44.0, 9, (380, 660, 700), (380, 650, 670), {"choice": True}),
]
END = 44.0

# Captions: (t0, t1, speaker or None, text)
CAPS = [
    (0.3, 2.5, None, "Ten minutes to closing…"),
    (2.5, 3.5, None, "and the shutters"),
    (3.5, 4.8, None, "came down on their own."),
    (5.0, 9.1, "TANNOY", "Staff… do not… open… the doors."),
    (9.3, 10.6, None, "Outside, someone's"),
    (10.6, 11.6, None, "banging on the glass."),
    (11.6, 13.9, None, "And he isn't alone."),
    (14.1, 16.1, None, "They turn towards the sound."),
    (16.6, 18.6, "MRS BAGLEY", "That's my husband!"),
    (18.6, 19.6, "MRS BAGLEY", "Please, the side door,"),
    (19.6, 20.7, "MRS BAGLEY", "let him in!"),
    (20.9, 23.8, "BARB", "His arm. Look at his arm."),
    (24.0, 25.6, None, "Is that a bite…"),
    (25.6, 27.4, None, "or a scratch from the fence?"),
    (27.8, 29.8, "NICKY", "I can open it. Ten seconds."),
    (29.8, 31.8, "NICKY", "Your call, shelf boy."),
    (32.0, 34.5, None, "Twenty metres. Fifteen…"),
    (34.9, 36.8, None, "Everyone's looking at you."),
]
NAME_COL = {"TANNOY": "#9aa0a6", "MRS BAGLEY": "#F2B33D", "BARB": "#C0392B", "NICKY": "#7f8c8d"}

# --------------------------------------------------------------- helpers
def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

def crop_frame(img, cx, cy, w, dx=0, dy=0):
    w = min(w, SW - 2 * abs(dx) - 2, (SH - 2 * abs(dy) - 2) * 9 / 16)
    h = w * 16 / 9
    cx = min(max(cx + dx, w / 2), SW - w / 2)
    cy = min(max(cy + dy, h / 2), SH - h / 2)
    box = tuple(v * K for v in (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return img.resize((W, H), Image.LANCZOS, box=box)

def text_outline(dr, xy, s, f, fill, stroke=6, anchor="mm"):
    dr.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill="#111", anchor=anchor)

CAP_F = font(70)
def caption(fr, spk, s):
    dr = ImageDraw.Draw(fr)
    f = CAP_F
    while dr.textlength(s, font=f) > 960:
        f = font(f.size - 4)
    y = 1520
    if spk:
        nf = font(40)
        tw = dr.textlength(spk, font=nf)
        dr.rounded_rectangle((W / 2 - tw / 2 - 18, y - 104, W / 2 + tw / 2 + 18, y - 48), 12, fill=NAME_COL[spk])
        dr.text((W / 2, y - 76), spk, font=nf, fill="white", anchor="mm")
    text_outline(dr, (W / 2, y), s, f, "#FFF6E0", stroke=7)

def banner_card(fr, s, sub=None, col="#d62828", y=330, prog=1.0):
    dr = ImageDraw.Draw(fr, "RGBA")
    f = font(64)
    tw = dr.textlength(s, font=f)
    a = int(255 * prog)
    off = int((1 - prog) * 40)
    dr.rounded_rectangle((W / 2 - tw / 2 - 34, y - 56 + off, W / 2 + tw / 2 + 34, y + 56 + off), 18, fill=col[:7] + f"{a:02x}" if len(col) == 7 else col)
    dr.text((W / 2, y + off), s, font=f, fill=(255, 255, 255, a), anchor="mm")
    if sub:
        dr.text((W / 2, y + 90 + off), sub, font=font(58), fill=(255, 255, 255, a), anchor="mm", stroke_width=4, stroke_fill="#111")

def choice_card(fr, t):
    p = ease((t - 37.2) / 0.5)
    if p <= 0:
        return
    dark = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * p)))
    fr.paste(Image.alpha_composite(fr.convert("RGBA"), dark).convert("RGB"))
    dr = ImageDraw.Draw(fr, "RGBA")
    a = int(255 * p)
    off = int((1 - p) * 60)
    dr.text((W / 2, 1010 + off), "WHAT DO YOU DO?", font=font(88), fill=(255, 210, 31, a), anchor="mm", stroke_width=8, stroke_fill="#111")
    def btn(y, col, big, small, pp):
        o = int((1 - pp) * 80)
        aa = int(255 * pp)
        dr.rounded_rectangle((90, y + o, W - 90, y + 190 + o), 30, fill=col + (aa,), outline=(255, 255, 255, aa), width=5)
        dr.text((W / 2, y + 70 + o), big, font=font(76), fill=(255, 255, 255, aa), anchor="mm")
        dr.text((W / 2, y + 142 + o), small, font=font(38, "Bold"), fill=(255, 255, 255, aa), anchor="mm")
    btn(1120, (31, 157, 58), "A · OPEN", "he might be bitten", ease((t - 37.6) / 0.4))
    btn(1350, (214, 40, 40), "B · SHUT", "she'll never forgive you", ease((t - 38.4) / 0.4))
    q = ease((t - 39.6) / 0.4)
    if q > 0:
        bob = 8 * math.sin((t - 39.6) * 6)
        dr.text((W / 2, 1640 + bob), "COMMENT ONE WORD 👇" if False else "COMMENT ONE WORD ↓", font=font(54), fill=(255, 255, 255, int(255 * q)), anchor="mm", stroke_width=6, stroke_fill="#111")
        dr.text((W / 2, 1712), "most comments decides Day 2", font=font(38, "Bold"), fill=(255, 210, 31, int(255 * q)), anchor="mm", stroke_width=4, stroke_fill="#111")

def red_flicker(fr, t, t0, t1):
    k = int((t - t0) * 12)
    if (k % 3 == 0) and t < t1:
        fr.paste(ImageEnhance.Brightness(fr).enhance(0.45))

# ------------------------------------------------------------------ render
def render(out, preview=False):
    fps = 10 if preview else FPS
    scale = 0.5 if preview else 1
    ow, oh = int(W * scale), int(H * scale)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{ow}x{oh}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n = int(END * fps)
    for i in range(n):
        t = i / fps
        sh = next(s for s in SHOTS if s[0] <= t < s[1])
        t0, t1, sc, a, b, ex = sh
        u = (t - t0) / (t1 - t0)
        if ex.get("snap"):
            u = 1 - (1 - min(u * 4, 1)) ** 3 if u < 0.25 else 0.9 + 0.1 * (u - 0.25) / 0.75
            u = min(u, 1)
        else:
            u = ease(u) * 0.85 + u * 0.15
        cx, cy, w = (a[j] + (b[j] - a[j]) * u for j in range(3))
        dx = dy = 0
        hits = ([ex["slam"]] if "slam" in ex else []) + ex.get("bangs", [])
        for hb in hits:
            if 0 <= t - hb < 0.35:
                k = (0.35 - (t - hb)) / 0.35
                amp = (26 if "slam" in ex else 12) * k
                dx += amp * math.sin(t * 90)
                dy += amp * math.cos(t * 77)
        fr = crop_frame(SRC[sc], cx, cy, w, dx, dy)
        if "flicker" in ex:
            red_flicker(fr, t, *ex["flicker"])
        if ex.get("crackle") and int(t * 15) % 7 == 0:
            fr = ImageEnhance.Brightness(fr).enhance(0.7)
        dr = ImageDraw.Draw(fr, "RGBA")
        # title tag
        if t < 4.9:
            al = int(255 * min(1, t / 0.3))
            dr.rounded_rectangle((60, 120, 60 + 560, 120 + 84), 14, fill=(214, 40, 40, al))
            dr.text((84, 162), "LOCKED IN · DAY 1", font=font(52), fill=(255, 255, 255, al), anchor="lm")
            dr.text((64, 250), "10:51 PM", font=font(44, "Bold"), fill=(255, 255, 255, al), anchor="lm", stroke_width=4, stroke_fill="#111")
        if 14.6 <= t < 16.4:
            banner_card(fr, "RULE #1", "THEY HUNT BY SOUND", "#d62828", 360, ease((t - 14.6) / 0.25))
        if 29.0 <= t < 31.9:
            banner_card(fr, "SIDE DOOR CODE: 4471", None, "#222222", 300, ease((t - 29.0) / 0.25))
        if 31.9 <= t < 34.7:
            lab = "20m" if t < 32.9 else "15m"
            sz = 220 + int(30 * math.sin((t % 1) * math.pi))
            text_outline(dr, (W / 2, 420), lab, font(sz), "#FF3B3B", stroke=10)
        for c0, c1, spk, s in CAPS:
            if c0 <= t < c1:
                caption(fr, spk, s)
        if ex.get("choice"):
            choice_card(fr, t)
        # fade in / out
        if t < 0.12:
            fr = ImageEnhance.Brightness(fr).enhance(t / 0.12)
        if scale != 1:
            fr = fr.resize((ow, oh))
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()

if __name__ == "__main__":
    render(sys.argv[1], "--preview" in sys.argv)
