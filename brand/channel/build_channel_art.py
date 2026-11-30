"""Channel avatar (800x800) and banner (2560x1440) using the glossy 3D Bit from the Bit Pet thumbnail."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SRC = os.path.join(ROOT, "content/thumbnails/2026-11-29-bit-pet-final.jpg")
OUT = os.path.join(ROOT, "content/channel"); os.makedirs(OUT, exist_ok=True)
BANG = lambda s: ImageFont.truetype(os.path.join(ROOT, "brand/fonts/Bangers-Regular.ttf"), s)
BD = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", s)
BK = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", s)
PINK, CYAN, GOLD, LIME, INK = (240, 53, 158), (0, 240, 255), (255, 214, 80), (57, 255, 136), (20, 10, 40)
thumb = Image.open(SRC).convert("RGB")

# ---- avatar: Bit's head and chest, centred, on his own neon grid ----
av = thumb.crop((146, 212, 470, 536)).resize((800, 800), Image.LANCZOS)
av.save(os.path.join(OUT, "avatar-3d-bit.png"))

# ---- banner ----
W, H = 2560, 1440
bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H; d.line([(0, y), (W, y)], fill=(int(28 + 22 * t), int(12 + 8 * t), int(52 + 30 * t)))
hz = 1000
for k in range(-30, 31): d.line([(W / 2 + k * 60, hz), (W / 2 + k * 420, H)], fill=(80, 40, 150), width=3)
for j in range(10):
    y = hz + (H - hz) * (j / 10) ** 1.7; d.line([(0, y), (W, y)], fill=(80, 40, 150), width=3)
for x in range(0, W, 56):
    for y in range(0, hz, 56): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(70, 45, 120))
glow = Image.new("RGB", (W, H)); ImageDraw.Draw(glow).ellipse((1500, 250, 2300, 1150), fill=(170, 40, 130))
bg = Image.blend(bg, glow.filter(ImageFilter.GaussianBlur(220)), 0.35).convert("RGBA")
# Bit card (safe area is x 507-2053, y 508-931; card sits right, inside it)
card = thumb.crop((70, 180, 510, 630)).resize((440, 450), Image.LANCZOS)
ch = 400; card = card.resize((round(card.width * ch / card.height), ch), Image.LANCZOS)
m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 36, fill=255)
cx, cy = 2053 - card.width - 20, 520
gl = Image.new("RGBA", (W, H)); ImageDraw.Draw(gl).rounded_rectangle((cx - 14, cy - 14, cx + card.width + 14, cy + ch + 14), 44, fill=PINK + (200,))
bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
ImageDraw.Draw(bg).rounded_rectangle((cx - 8, cy - 8, cx + card.width + 8, cy + ch + 8), 40, outline=PINK + (255,), width=8)
cc = card.convert("RGBA"); cc.putalpha(m); bg.alpha_composite(cc, (cx, cy))
d = ImageDraw.Draw(bg)
def T(xy, s, f, col, stroke=10):
    d.text((xy[0] + 6, xy[1] + 8), s, font=f, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
    d.text(xy, s, font=f, fill=col, stroke_width=stroke, stroke_fill=INK)
T((540, 520), "VIBE WITH AMIT", BANG(190), GOLD, 12)
T((548, 735), "AI builds it. Bit plays it.", BK(68), (255, 255, 255), 6)
T((548, 812), "You pick what he builds next.", BD(52), CYAN, 5)
# schedule pill
s = "BUILD SUNDAYS 9AM  ·  COMIC SATURDAYS 6PM"; f = BD(38); w = d.textlength(s, font=f) + 60
d.rounded_rectangle((548, 878, 548 + w, 878 + 58), 29, fill=PINK); d.text((548 + w / 2, 907), s, font=f, fill=(255, 255, 255), anchor="mm")
bg.convert("RGB").save(os.path.join(OUT, "banner-3d-bit.jpg"), quality=93)
# preview with safe areas marked
pv = bg.convert("RGB").resize((1280, 720)); pd = ImageDraw.Draw(pv)
pd.rectangle((507 / 2, 508 / 2, 2053 / 2, 931 / 2), outline=(255, 255, 0), width=2)
pv.save(os.path.join(OUT, "banner-preview.jpg"))
print("ok")
