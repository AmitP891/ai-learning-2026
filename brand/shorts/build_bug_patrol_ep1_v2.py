"""Bit: Bug Patrol, Ep 1 "The Breach" v2: re-cut to COMIC-OPENING-RULES.md.

Usage: python3 build_bug_patrol_ep1_v2.py POSTED_EP1.mp4 CLIP04.mp4 OUT.mp4
POSTED_EP1 is content/videos/2026-11-28-bug-patrol-ep1-coldopen.mp4 (the version that went out).
CLIP04 is the raw Runway leap clip, used so the flash-forward has no speech burst over the hook.

New opening:
  0.00-2.65  flash-forward: Bit's leap, full frame, push-in, voice "Bug Patrol, deploying!" at ~0.15 s,
             hook "WHO SENT / THE BUGS?" in the lower third from frame one.
  2.65-      the episode from the top (old letterboxed cold open and big title card dropped),
             push-in on the Neon City shot, small corner label "BUG PATROL · EP 1".
"""
import os, sys, re, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

POSTED, CLIP04, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
BANG = os.path.join(HERE, "..", "fonts", "Bangers-Regular.ttf")
B = lambda s: ImageFont.truetype(BANG, s)
W, H = 1080, 1920
TMP = tempfile.mkdtemp(prefix="bp1v2_")

HOOK_SRC = 19.95      # posted-file time where the leap starts (episode 16.75 + 3.2 s cold open)
HOOK_CLIP = 1.75      # same moment inside the raw clip 04
HOOK_LEN = 2.65
EP_START = 3.2        # posted-file time where the episode proper starts (after old cold open + title)
CITY_LEN = 6.5        # Neon City shot length, gets the push-in
LABEL_END = 12.0

def hook_png(path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for txt, y, col in (("WHO SENT", 1250, (255, 225, 77)), ("THE BUGS?", 1410, (0, 230, 255))):
        d.text((W / 2 + 8, y + 10), txt, font=B(160), fill=(0, 0, 0, 200), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, 200))
        d.text((W / 2, y), txt, font=B(160), fill=col, anchor="mm", stroke_width=12, stroke_fill=(20, 10, 40))
    im.save(path)

def label_png(path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 60, 470, 140], 24, fill=(255, 79, 163, 235), outline=(0, 0, 0, 255), width=5)
    d.text((255, 100), "BUG PATROL · EP 1", font=B(54), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(path)

def run(cmd): return subprocess.run(cmd, check=True, capture_output=True, text=True)

hook_png(f"{TMP}/hook.png"); label_png(f"{TMP}/label.png")
dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", POSTED]).stdout)
ep_len = dur - EP_START
total = HOOK_LEN + ep_len

push = lambda amt, L: (f"scale=w='trunc({W}*(1+{amt}*min(t,{L})/{L})/2)*2':h=-2:eval=frame,"
                       f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2")
fc = [
    # flash-forward from the raw clip (same crop as the episode build), push-in 10 %
    f"[1:v]crop=iw-31:ih-63:16:27,fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
    f"setsar=1,trim=duration={HOOK_LEN},setpts=PTS-STARTPTS,{push(0.10, HOOK_LEN)},setsar=1[a]",
    # episode: Neon City with push-in, then the rest untouched
    f"[0:v]trim={EP_START}:{EP_START + CITY_LEN},setpts=PTS-STARTPTS,{push(0.08, CITY_LEN)},setsar=1[b1]",
    f"[0:v]trim={EP_START + CITY_LEN},setpts=PTS-STARTPTS,setsar=1[b2]",
    "[a][b1][b2]concat=n=3:v=1:a=0[base]",
    f"[2:v]format=rgba[h];[base][h]overlay=0:0:enable='lt(t,{HOOK_LEN})'[v1]",
    f"[3:v]format=rgba[l];[v1][l]overlay=0:0:enable='between(t,{HOOK_LEN},{LABEL_END})',format=yuv420p[vout]",
    # audio: hook moment then the episode, tiny fades at the joins
    f"[0:a]atrim={HOOK_SRC}:{HOOK_SRC + HOOK_LEN},asetpts=PTS-STARTPTS,afade=in:d=0.02,"
    f"afade=out:st={HOOK_LEN - 0.12}:d=0.12[x]",
    f"[0:a]atrim={EP_START},asetpts=PTS-STARTPTS,afade=in:d=0.05[y]",
    "[x][y]concat=n=2:v=0:a=1[aout]",
]
mix = f"{TMP}/mix.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", POSTED, "-ss", str(HOOK_CLIP), "-i", CLIP04,
     "-loop", "1", "-t", f"{total}", "-i", f"{TMP}/hook.png", "-loop", "1", "-t", f"{total}", "-i", f"{TMP}/label.png",
     "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{total}",
     "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "pcm_s16le", mix])

# two-pass loudnorm to -14 LUFS
m = run(["ffmpeg", "-v", "info", "-i", mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
j = dict(re.findall(r'"(input_i|input_tp|input_lra|input_thresh|target_offset)" : "([-\d.inf]+)"', m))
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af", af, "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-movflags", "+faststart", OUT])
print(f"{OUT}  {total:.2f}s")
