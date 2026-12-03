"""Shared helpers for the "Can Claude…?" tech Shorts (1080x1920, 30 fps).

A Short is a list of segments. Each segment has a duration, a picture (a clip with an ffmpeg filter, or a
still PNG with a slow push-in) and optional audio pieces (file, source start, gain). Segments are rendered
one by one, joined, then caption/graphic PNGs are laid over the whole thing and the mix is loudness
normalised to -14 LUFS.
"""
import os, re, json, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
INTER_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(INTER_BLACK):
    INTER_BLACK = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
PINK, CYAN, BG = (240, 53, 158), (0, 240, 255), (13, 13, 20)
F = lambda s: ImageFont.truetype(INTER_BLACK, s)
M = lambda s: ImageFont.truetype(MONO, s)


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def blank():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


# ------------------------------------------------------------------ captions
DIGITS = {"three": "3", "ten": "10", "eight": "8", "nine": "9", "two": "2", "four": "4"}


def caption_png(words, path, y=700, hi=(), size=78):
    """Word-chunk caption: white heavy sans, black outline, keywords on a pink box."""
    im = blank(); d = ImageDraw.Draw(im); f = F(size)
    toks = [DIGITS.get(w.lower().strip(",.?!"), w).upper() if w.lower().strip(",.?!") in DIGITS else w.upper() for w in words]
    gap = size * 0.28
    widths = [f.getlength(t) for t in toks]
    while sum(widths) + gap * (len(toks) - 1) > 980 and size > 50:
        size -= 4; f = F(size); gap = size * 0.28; widths = [f.getlength(t) for t in toks]
    x = (W - (sum(widths) + gap * (len(toks) - 1))) / 2
    for t, w in zip(toks, widths):
        key = t.strip(",.?!'").lower() in hi
        if key:
            d.rounded_rectangle([x - 14, y - size * 0.62, x + w + 14, y + size * 0.62], 14, fill=PINK)
        d.text((x, y), t, font=f, fill=(255, 255, 255), anchor="lm", stroke_width=0 if key else 8, stroke_fill=(0, 0, 0))
        x += w + gap
    im.save(path)


def chunk_words(text, max_words=3):
    """Split a line into caption chunks of up to max_words, breaking after punctuation."""
    words, chunks, cur = text.split(), [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or re.search(r"[,.?!]$", w):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks


def timed_chunks(text, t0, t1, aligned=None, max_words=3):
    """Caption chunks with times. aligned = list of (word, start, end) in source time for this line,
    already shifted to the Short's timeline; falls back to spreading by character count."""
    chunks = chunk_words(text, max_words)
    n = sum(len(c) for c in chunks)
    out, k = [], 0
    if aligned and len(aligned) == n:
        for c in chunks:
            out.append((c, aligned[k][1], None)); k += len(c)
    else:
        lens = [sum(len(w) + 1 for w in c) for c in chunks]; tot = sum(lens); acc = 0
        for c, l in zip(chunks, lens):
            out.append((c, t0 + (t1 - t0) * acc / tot, None)); acc += l
    res = []
    for i, (c, s, _) in enumerate(out):
        e = out[i + 1][1] if i + 1 < len(out) else t1
        res.append((c, max(t0, s), e))
    return res


# ------------------------------------------------------------------ segments
def render_segment(seg, path, tmp):
    """seg: dict(dur, video=(file, start, vf) | still=png | color=(r,g,b), push=0.06, audio=[(file, start, gain)])"""
    dur = seg["dur"]
    ins, fc = [], []
    if "video" in seg:
        f, s, vf = seg["video"]
        ins += ["-ss", f"{s:.3f}", "-t", f"{dur + 0.5:.3f}", "-i", f]
        fc.append(f"[0:v]{vf},fps={FPS},setsar=1,trim=duration={dur:.3f},setpts=PTS-STARTPTS")
    elif "still" in seg:
        ins += ["-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", seg["still"]]
        p = seg.get("push", 0.05)
        fc.append(f"[0:v]fps={FPS},scale=w='trunc({W}*(1+{p}*t/{dur:.3f})/2)*2':h=-2:eval=frame,"
                  f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2,setsar=1,trim=duration={dur:.3f},setpts=PTS-STARTPTS")
    else:
        c = seg.get("color", BG)
        ins += ["-f", "lavfi", "-t", f"{dur + 0.5:.3f}", "-i", f"color=c=0x{c[0]:02x}{c[1]:02x}{c[2]:02x}:s={W}x{H}:r={FPS}"]
        fc.append(f"[0:v]setsar=1,trim=duration={dur:.3f},setpts=PTS-STARTPTS")
    fc[-1] += ",format=yuv420p[v]"
    alabels = []
    for i, (af, s, g) in enumerate(seg.get("audio", [])):
        ins += ["-ss", f"{s:.3f}", "-t", f"{dur:.3f}", "-i", af]
        fade = min(0.06, dur / 4)
        fc.append(f"[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=duration={dur:.3f},asetpts=PTS-STARTPTS,"
                  f"afade=in:d={fade},afade=out:st={dur - fade:.3f}:d={fade},volume={g}[a{i}]")
        alabels.append(f"[a{i}]")
    n = len(alabels)
    ins += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    fc.append("".join(alabels) + f"[{n + 1}:a]amix=inputs={n + 1}:normalize=0:duration=longest,atrim=duration={dur:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
         "-t", f"{dur:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-c:a", "pcm_s16le", "-ar", "48000", path])


def build(segments, overlays, out, tmp=None):
    """overlays: list of (png, t0, t1). Returns total duration."""
    tmp = tmp or tempfile.mkdtemp(prefix="cc_")
    parts = []
    for i, s in enumerate(segments):
        p = f"{tmp}/seg{i:02d}.mov"; render_segment(s, p, tmp); parts.append(p)
    lst = f"{tmp}/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    joined = f"{tmp}/joined.mov"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    total = sum(s["dur"] for s in segments)
    ins, fc, last = ["-i", joined], [], "0:v"
    for j, (png, t0, t1) in enumerate(overlays):
        ins += ["-loop", "1", "-t", f"{total:.3f}", "-i", png]
        fc.append(f"[{j + 1}:v]format=rgba[o{j}];[{last}][o{j}]overlay=0:0:enable='between(t,{t0:.3f},{t1 - 0.02:.3f})'[v{j}]")
        last = f"v{j}"
    fc.append(f"[{last}]format=yuv420p[vout]")
    mix = f"{tmp}/mix.mov"
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "0:a",
         "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "copy", mix])
    m = subprocess.run(["ffmpeg", "-v", "info", "-i", mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    j = dict(re.findall(r'"(input_i|input_tp|input_lra|input_thresh|target_offset)" : "([-\d.inf]+)"', m))
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af", af, "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", out])
    return total
