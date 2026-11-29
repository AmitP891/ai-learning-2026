"""Bit Pet Short (9:16, ~40 s), cut from the long-form's voiceover and footage. Points to the full build on YouTube.
Usage: python3 build_bit_pet_short.py WORK_DIR OUT.mp4   (WORK_DIR as for brand/longform/build_bit_pet.py)"""
import os, re, json, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
W, H, FPS, SR = 1080, 1920, 30, 44100
F = "/usr/share/fonts/opentype/inter/"
BK = lambda s: ImageFont.truetype(F + "InterDisplay-Black.otf", s)
BD = lambda s: ImageFont.truetype(F + "InterDisplay-Bold.otf", s)
MONO = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
BANG = lambda s: ImageFont.truetype(os.path.join(ROOT, "brand/fonts/Bangers-Regular.ttf"), s)
PINK, LIME, CYAN, WHITE, RED, GOLD, INK, GREEN, GREY = (240, 53, 158), (57, 255, 136), (0, 240, 255), (255, 255, 255), (255, 70, 90), (255, 214, 80), (10, 11, 24), (40, 210, 110), (170, 176, 200)
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]
def run(cmd): subprocess.run(cmd, check=True)

WORK, OUT = sys.argv[1], sys.argv[2]
VO = os.path.join(WORK, "vo/amit_vo.mp3"); REC = os.path.join(WORK, "bitpet-24h.mov"); CAP = os.path.join(WORK, "cap")
LINES = [l.strip() for l in open(os.path.join(WORK, "vo/lines.txt")) if l.strip()]
WORDS = json.load(open(os.path.join(WORK, "vo/words.json")))
NUM = {"twenty-four": "twenty four", "thirty-nine": "thirty nine", "ninety-three": "ninety three", "sixty-nine": "sixty nine", "ten-second": "ten second",
       "bug-catching": "bug catching", "one-line": "one line", "welcome-back": "welcome back"}
def norm(s):
    t = s.lower()
    for k, v in NUM.items(): t = t.replace(k, v)
    t = t.replace("p.m.", "p m").replace("a.m.", "a m").replace("usb", "u s b").replace("claude's", "claude").replace("maths", "math").replace("greyed", "grayed").replace("rebooted", "booted")
    return re.findall(r"[a-z']+", t)
# display words per line (what the viewer reads), aligned 1:1 with the aligner's tokens where possible
OWN = []
for i, l in enumerate(LINES): OWN += [i] * len(norm(l))
def line_words(n):
    idx = [j for j, o in enumerate(OWN) if o == n - 1 and j < len(WORDS)]
    return [(WORDS[j][1], WORDS[j][2]) for j in idx]
def line_span(n, upto=None):
    ws = line_words(n); a = ws[0][0]
    b = ws[-1][1] if upto is None else ws[upto - 1][1]
    return max(0.0, a - 0.08), b + 0.12

# segments: (kind, vo_line or None, source, ss, words_upto, silent_len)
SEGS = [("HOOK", 1, "REC", 0.0, None), ("BUILD", 3, "B_feed", 0.0, None), ("ZERO", 18, "REC", 2.4, None), ("BACK", 19, "REC", 7.9, None),
        ("SNACK", None, "REC", 14.2, 3.2), ("TESTS", 22, "C_play", 0.5, None), ("FIX", 23, "G_banner_wake", 1.25, 5), ("ASK", 26, "A_happy", 0.0, None),
        ("END", None, "A_happy", 2.0, 3.2)]
TL = []; t = 0.0
for kind, ln, src, ss, x in SEGS:
    if ln is None: a, b = None, None; d = x
    else: a, b = line_span(ln, x); d = b - a + (1.1 if kind == "FIX" else 0)
    TL.append(dict(kind=kind, line=ln, src=src, ss=ss, t0=t, t1=t + d, va=a, vb=b)); t += d
TOTAL = t

CARD_W = 820; CARD_H = round(CARD_W * 1010 / 692); CARD_X = (W - CARD_W) // 2; CARD_Y = 400
def make_bg(path):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): u = y / H; d.line([(0, y), (W, y)], fill=(int(34 + 18 * u), int(16 + 8 * u), int(60 + 22 * u)))
    for x in range(0, W, 44):
        for y in range(0, H, 44): d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(70, 50, 110))
    g = Image.new("RGB", (W, H)); ImageDraw.Draw(g).ellipse((100, 500, 980, 1500), fill=(150, 40, 120))
    Image.blend(im, g.filter(ImageFilter.GaussianBlur(180)), 0.3).save(path)
def make_frame(path):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((CARD_X - 12, CARD_Y - 12, CARD_X + CARD_W + 12, CARD_Y + CARD_H + 12), 40, fill=PINK + (150,))
    im = im.filter(ImageFilter.GaussianBlur(18)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((CARD_X - 7, CARD_Y - 7, CARD_X + CARD_W + 7, CARD_Y + CARD_H + 7), 34, outline=PINK + (255,), width=6); im.save(path)

def scene(out, bg, frame, s):
    dur = s["t1"] - s["t0"]; src, ss = s["src"], s["ss"]
    if src == "REC": ins, crop = ["-ss", str(ss), "-t", str(dur + 1), "-i", REC], "crop=940:1372:1000:303,"
    else: ins, crop = ["-stream_loop", "-1", "-ss", str(ss), "-t", str(dur + 1), "-i", os.path.join(CAP, src + ".mp4")], ""
    fc = (f"[1:v]{crop}scale={CARD_W}:{CARD_H},setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration={dur + 1}[c];"
          f"[0:v][2:v]overlay=0:0[b];[b][c]overlay={CARD_X}:{CARD_Y}[v]")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(dur), "-i", bg, *ins, "-loop", "1", "-t", str(dur), "-i", frame,
         "-filter_complex", fc, "-map", "[v]", "-an", "-t", str(dur), *ENC, out])

def T(d, xy, s, f, fill, a=1.0, anchor="la", stroke=0, sf=INK):
    d.text(xy, s, font=f, fill=fill + (int(255 * a),), anchor=anchor, stroke_width=stroke, stroke_fill=sf + (int(255 * a),))
def title(d, xy, s, size, col, a, anchor="mm"):
    T(d, (xy[0] + 6, xy[1] + 8), s, BANG(size), (0, 0, 0), a * 0.55, anchor, 12, (0, 0, 0)); T(d, xy, s, BANG(size), col, a, anchor, 12, (20, 10, 40))
def pill(d, cx, y, s, col, a, size=54, fg=INK):
    w = d.textlength(s, font=BD(size)) + 60; h = size + 34
    d.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + h), h // 2, fill=col + (int(245 * a),)); T(d, (cx, y + h / 2), s, BD(size), fg, a, "mm")
def tick(d, cx, cy, r, a, col=GREEN):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (int(255 * a),))
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=WHITE + (int(255 * a),), width=max(3, int(r / 4)), joint="curve")
def cross(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (int(255 * a),)); q = r * .4
    for sg in (1, -1): d.line([(cx - q, cy - q * sg), (cx + q, cy + q * sg)], fill=WHITE + (int(255 * a),), width=max(3, int(r / 4)))
def stamp(im, s, col, cx, cy, a, size=130, rot=-9):
    lay = Image.new("RGBA", (1000, 320)); d = ImageDraw.Draw(lay); w = d.textlength(s, font=BK(size))
    d.rounded_rectangle((500 - w / 2 - 34, 160 - size * .72, 500 + w / 2 + 34, 160 + size * .72), 22, fill=(10, 8, 24, int(170 * a)), outline=col + (int(255 * a),), width=12)
    T(d, (500, 160), s, BK(size), col, a, "mm"); im.alpha_composite(lay.rotate(rot, resample=Image.BICUBIC), (int(cx - 500), int(cy - 160)))

def display_tokens(n):
    """Words as the viewer should read them, timed by the aligner (numbers joined back up)."""
    text = LINES[n - 1].replace('"', ""); out = []; ws = line_words(n); k = 0
    for w in text.split():
        m = len(norm(w)) or 1
        if k < len(ws): out.append((w, ws[k][0], ws[min(k + m, len(ws)) - 1][1]))
        k += m
    return out
CAPS = {s["line"]: display_tokens(s["line"]) for s in TL if s["line"]}

def captions(d, s, u):
    """Two-line live captions above the card; current word in gold."""
    toks = CAPS[s["line"]]; vt = s["va"] + u
    chunks, cur = [], []
    for tk in toks:
        cur.append(tk)
        if len(cur) == 4 or tk[0][-1] in ".?!,": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    ch = next((c for c in chunks if c[0][1] - 0.05 <= vt <= (c[-1][2] + 0.25)), None)
    if ch is None: ch = max((c for c in chunks if c[0][1] <= vt), key=lambda c: c[0][1], default=None)
    if not ch: return
    words = [c[0].upper() for c in ch]; size = 74
    while size > 40 and d.textlength(" ".join(words), font=BK(size)) > 980: size -= 2
    f = BK(size); widths = [d.textlength(w + " ", font=f) for w in words]
    x = W / 2 - sum(widths) / 2; y = 250
    live = max((i for i, c in enumerate(ch) if c[1] <= vt), default=-1)
    for i, ((w, a0, a1), ww, wd) in enumerate(zip(ch, words, widths)):
        col = GOLD if i == live and vt <= a1 + 0.3 else WHITE
        T(d, (x, y), ww, f, col, 1.0, "lm", 9); x += wd

def overlay(t):
    s = next((x for x in TL if x["t0"] <= t < x["t1"]), TL[-1]); u = t - s["t0"]; L = s["t1"] - s["t0"]
    k = lambda x, dur=0.3: ease((u - x) / dur)
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    if s["line"]: captions(d, s, u)
    kind = s["kind"]
    if kind == "HOOK":
        title(d, (W / 2, 1640), "I LEFT HIM FOR 24 HOURS", 96, GOLD, k(0.1))
    elif kind == "BUILD":
        row = [(0.0, "1 PROMPT", CYAN), (1.0, "7 BOTS", LIME), (2.2, "13 MIN", GOLD)]
        xs = [W / 2 - 330, W / 2, W / 2 + 330]
        for (x, txt, c), cx in zip(row, xs):
            if u > x: pill(d, cx, 1610, txt, c, k(x), 48)
    elif kind == "ZERO":
        pill(d, W / 2, 1610, "MY REAL CHECK-IN · 24 H", CYAN, k(0.05), 46)
    elif kind == "BACK":
        title(d, (W / 2, 1650), "HE'S BACK", 130, LIME, k(0.1))
    elif kind == "SNACK":
        lines = [(0.2, "“crumbs in my vents”"), (1.2, "“Crunchy bits! 01101!”"), (2.2, "every line written by Claude")]
        for i, (x, txt) in enumerate(lines):
            if u > x: T(d, (W / 2, 200 + i * 90), txt, BK(64) if i < 2 else BD(48), WHITE if i < 2 else PINK, k(x), "mm", 8)
    elif kind == "TESTS":
        v = s["va"] + u; ws = CAPS[22]
        t39 = next(a for w, a, b in ws if w.lower().startswith("thirty")); trl = next(a for w, a, b in ws if w.lower() == "real")
        d.rounded_rectangle((90, 700, W - 90, 1250), 36, fill=(10, 8, 24, int(225 * k(0.1))), outline=CYAN + (int(255 * k(0.1)),), width=6)
        T(d, (W / 2, 770), "CLAUDE'S OWN TESTS", BD(50), GREY, k(0.1), "mm")
        if v > t39: T(d, (W / 2 - 60, 900), "39 / 39", BK(150), LIME, ease((v - t39) / .3), "mm", 8); tick(d, W / 2 + 270, 900, 56, ease((v - t39) / .3))
        if v > trl: T(d, (W / 2 - 60, 1110), "REAL LIFE: 1", BK(110), RED, ease((v - trl) / .3), "mm", 8); cross(d, W / 2 + 330, 1110, 52, ease((v - trl) / .3))
    elif kind == "FIX":
        stamp(im, "FIXED", LIME, W / 2, 760, k(0.3))
        pill(d, W / 2, 1610, "banner now shows when you come back", GREEN, k(0.6), 40, WHITE)
    elif kind == "ASK":
        title(d, (W / 2, 1650), "HOW LONG COULD YOU?", 100, GOLD, k(0.3))
    elif kind == "END":
        im.paste((10, 6, 24, int(225 * k(0.0, .25))), (0, 0, W, H))
        title(d, (W / 2, 640), "ADOPT BIT", 170, PINK, k(0.1))
        T(d, (W / 2, 830), "the full 24-hour build", BD(60), WHITE, k(0.3), "mm")
        pill(d, W / 2, 940, "ON MY YOUTUBE", RED, k(0.5), 76, WHITE)
        T(d, (W / 2, 1160), "link in bio", BK(70), GOLD, k(0.8), "mm", 6)
        T(d, (W / 2, 1290), "@vibewithamitai", BD(52), GREY, k(1.0), "mm")
    return im

def main():
    tmp = tempfile.mkdtemp(); P = lambda n: os.path.join(tmp, n)
    bg, fr = P("bg.png"), P("fr.png"); make_bg(bg); make_frame(fr)
    parts = []
    for i, s in enumerate(TL):
        o = P(f"s{i}.mp4"); scene(o, bg, fr, s); parts.append((o, s["t1"] - s["t0"]))
    ins, fc = [], ""
    for i, (p, dur) in enumerate(parts):
        ins += ["-i", p]; fc += f"[{i}:v]fps={FPS},setsar=1,trim=duration={dur:.4f},setpts=PTS-STARTPTS[v{i}];"
    base = P("base.mp4")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc + "".join(f"[v{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]", "-map", "[v]", *ENC, base])
    vid = P("v.mp4"); N = int(TOTAL * FPS)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", vid], stdin=subprocess.PIPE)
    for i in range(N):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        f_ = Image.frombuffer("RGB", (W, H), buf).convert("RGBA"); f_.alpha_composite(overlay(i / FPS)); enc.stdin.write(f_.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); dec.kill()
    # audio: VO slices + bed + sfx
    v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", VO, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(float) / 32768
    n = int(TOTAL * SR); mix = np.zeros(n); tt = np.arange(n) / SR
    for s in TL:
        if s["va"] is None: continue
        seg = v[int(s["va"] * SR):int(s["vb"] * SR)].copy(); fade = min(len(seg), 400); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
        o = int(s["t0"] * SR); mix[o:o + len(seg)] += seg[: n - o]
    def env(s0, dd):
        e = np.zeros(n); i0 = int(s0 * SR)
        if 0 <= i0 < n: e[i0:] = np.exp(-np.arange(n - i0) / SR / dd)
        return e
    beat = 60 / 100; bed = np.zeros(n); chords = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    for kk in range(int(TOTAL / (beat * 4)) + 1):
        for fq in chords[kk % 4]: bed += 0.03 * np.sin(2 * np.pi * fq * tt) * env(kk * beat * 4, 2.4)
    for kk in range(int(TOTAL / beat)):
        s0 = kk * beat
        if kk % 2 == 0: bed += 0.012 * np.sign(np.sin(2 * np.pi * [523.3, 659.3, 784.0, 659.3][(kk // 2) % 4] * tt)) * env(s0, .09)
        fr_ = 55 * 2 ** (-np.clip((tt - s0) * 30, 0, 3)); bed += 0.07 * np.sin(2 * np.pi * np.cumsum(fr_) / SR) * env(s0, .07) * (tt >= s0)
    gate = np.ones(n); z = next(s for s in TL if s["kind"] == "ZERO"); gate[int(z["t0"] * SR):int(z["t1"] * SR)] = 0.3
    gate = np.convolve(gate, np.ones(9000) / 9000, mode="same"); mix += bed * gate
    noise = np.random.default_rng(3).uniform(-1, 1, n)
    for s in TL[1:]: mix += 0.04 * noise * env(s["t0"], .1)
    def tone(t0, f0, f1, dur, vol):
        i0 = int(t0 * SR); m = int(dur * SR); x = np.arange(m) / SR; fq = np.linspace(f0, f1, m)
        y = vol * np.sign(np.sin(2 * np.pi * np.cumsum(fq) / SR)) * np.exp(-x / (dur * .7)); mix[i0:i0 + m] += y[: n - i0]
    b = next(s for s in TL if s["kind"] == "BACK"); tone(b["t0"] + .05, 220, 880, .5, .06); tone(b["t0"] + .55, 660, 1320, .35, .05)
    sn = next(s for s in TL if s["kind"] == "SNACK")
    for x in (0.2, 1.2): tone(sn["t0"] + x, 900, 500, .12, .05)
    mix = mix / np.max(np.abs(mix)) * 0.89; wav = P("a.wav")
    with wave.open(wav, "w") as wf: wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", P("pre.mp4")])
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", P("pre.mp4"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    run(["ffmpeg", "-v", "error", "-y", "-i", P("pre.mp4"), "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", P("ln.mp4")])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", P("ln.mp4"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    gain = -14.0 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    run(["ffmpeg", "-v", "error", "-y", "-i", P("ln.mp4"), "-c:v", "copy", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.78:level=disabled", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", OUT])
    print(OUT, round(TOTAL, 2))

if __name__ == "__main__":
    main()
