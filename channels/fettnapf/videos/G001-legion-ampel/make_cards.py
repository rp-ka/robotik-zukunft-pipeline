"""G001: drei Thumbnails aus Standbildern der Clips, Text per Pillow. Ampel und Gesichter bleiben frei.
    python channels/fettnapf/videos/G001-legion-ampel/make_cards.py
"""
import pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "thumbs_src"; SRC.mkdir(exist_ok=True)
CLIPS = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "clips"
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = next(f for f in ("C:/Windows/Fonts/impact.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if pathlib.Path(f).exists())


def frame(clip, t, box=None):
    """Standbild, optional als Ausschnitt (links, oben, Breite) in Anteilen, immer 9:16."""
    p = SRC / f"{clip}_{t}.png"
    if not p.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(CLIPS / f"{clip}.mp4"), "-frames:v", "1", str(p)], check=True)
    img = Image.open(p).convert("RGB")
    if box:
        x, y, w = box
        img = img.crop((int(x * img.width), int(y * img.height), int((x + w) * img.width), int((y + w) * img.height)))
    return img.resize((W, H), Image.LANCZOS)


def thumb(name, img, lines, y, size):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    y1 = y + len(lines) * int(size * 1.12)
    for yy in range(y - 60, min(H, y1 + 60)):
        d.line([(0, yy), (W, yy)], fill=(0, 0, 0, int(130 * min(1, (yy - y + 60) / 90, (y1 + 60 - yy) / 90))))
    img = Image.alpha_composite(img.convert("RGBA"), ov); d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, size)
    for text, color in lines:
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=color, stroke_width=12, stroke_fill="black")
        y += int(size * 1.12)
    img.convert("RGB").save(HERE / name)


if __name__ == "__main__":
    thumb("thumb_a.png", frame("clip1", 0.1, (0.11, 0.0, 0.82)), [("SEIT 2000", "white"), ("JAHREN ROT", RED)], 1345, 165)
    thumb("thumb_b.png", frame("clip2", 4.5, (0.12, 0.0, 0.86)), [("GEDRÜCKT?", RED)], 1560, 200)
    thumb("thumb_c.png", frame("clip3", 2.5), [("VORWÄRTS!", RED)], 1500, 200)
