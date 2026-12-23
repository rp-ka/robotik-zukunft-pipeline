"""Drei Thumbnails für R001 (1280×720) aus den Clips.   python thumbs.py --clips <…/videos> --out <Ordner>"""
import argparse, io, pathlib, subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--clips", required=True); ap.add_argument("--out", default="."); A = ap.parse_args()
FONT = str(next(p for p in (HERE / "fonts/Arimo-Bold.ttf", HERE / "Arimo-Bold.ttf") if p.exists())); RED = "#E8412C"


def bild(folge, clip, t, crop, size):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(pathlib.Path(A.clips) / folge / "clips" / clip), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
    x, y, w, h = crop; im = Image.open(io.BytesIO(r)).convert("RGB").crop((x, y, x + w, y + h)).resize(size, Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.15)


def text(im, xy, zeilen, size, anchor="la"):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size); y = xy[1]
    for t, c in zeilen:
        d.text((xy[0], y), t, font=f, fill=c, stroke_width=size // 9, stroke_fill="black", anchor=anchor); y += int(size * 1.08)


def geteilt(l, r, x0=690, x1=590):
    m = Image.new("L", (1280, 720), 0); ImageDraw.Draw(m).polygon([(0, 0), (x0, 0), (x1, 720), (0, 720)], fill=255)
    o = r.copy(); o.paste(l, (0, 0), m); ImageDraw.Draw(o).line([(x0, -10), (x1, 730)], fill="white", width=14); return o


out = pathlib.Path(A.out); out.mkdir(exist_ok=True)
a = bild("F008-wg-generalprobe", "clip1.mp4", 1.0, (0, 395, 720, 405), (1280, 720))
text(a, (1255, 12), [("DAS BIN", "white"), ("NICHT ICH.", RED)], 92, "ra")
d = ImageDraw.Draw(a)
for w, c in ((34, "black"), (18, RED)): d.line([(770, 75), (530, 118)], fill=c, width=w)
d.polygon([(425, 138), (518, 66), (538, 176)], fill=RED, outline="black", width=7); a.save(out / "thumb_a.png")

l = Image.new("RGB", (1280, 720)); l.paste(bild("F002-samstag-einladung", "clip1a.mp4", 4.6, (110, 60, 560, 576), (700, 720)), (0, 0))
r = Image.new("RGB", (1280, 720)); r.paste(bild("F008-wg-generalprobe", "clip1.mp4", 1.0, (0, 380, 640, 660), (698, 720)).filter(ImageFilter.GaussianBlur(3)), (582, 0)); geteilt(l, r).save(out / "thumb_b.png")

l = Image.new("RGB", (1280, 720)); l.paste(bild("F002-samstag-einladung", "clip2.mp4", 5.6, (40, 150, 680, 700), (700, 720)), (0, 0))
r = Image.new("RGB", (1280, 720)); r.paste(bild("F002-samstag-einladung", "clip4.mp4", 1.6, (20, 230, 640, 660), (698, 720)), (582, 0))
c = geteilt(l, r); text(c, (925, 580), [("EIN DATE?", "white")], 106, "ma"); c.save(out / "thumb_c.png")
