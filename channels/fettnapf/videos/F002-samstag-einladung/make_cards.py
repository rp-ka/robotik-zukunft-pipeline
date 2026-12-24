"""F002: Titelkarte (erstes Bild = Startbild im Feed) und Thumbnails aus Standbildern der Clips, Text per Pillow."""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "thumbs_src"; SRC.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
IMPACT = "C:/Windows/Fonts/impact.ttf"


def frame(clip, t):
    p = SRC / f"{pathlib.Path(clip).stem}_{t}.png"
    if not p.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(HERE / "clips" / clip), "-frames:v", "1", str(p)], check=True)
    return ImageEnhance.Color(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)).enhance(1.2)


def band(img, y0, y1, alpha=150):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(y0, y1):
        edge = min(y - y0, y1 - y) / 80
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(alpha * min(1, edge))))
    return Image.alpha_composite(img.convert("RGBA"), ov)


def centered(d, y, lines, size, sw=10):
    for text, color in lines:
        s = size
        while d.textlength(text, font=ImageFont.truetype(IMPACT, s)) > 1010: s -= 4
        f = ImageFont.truetype(IMPACT, s)
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=color, stroke_width=sw, stroke_fill="black")
        y += int(s * 1.12)
    return y


def card(name, base, lines, y, size, alpha=150):
    img = band(base, y - 50, y + len(lines) * int(size * 1.12) + 50, alpha)
    centered(ImageDraw.Draw(img), y, lines, size)
    p = HERE / name; img.convert("RGB").save(p); return p


if __name__ == "__main__":
    card("titlecard.png", frame("clip2.mp4", 7.2), [("ICH DACHTE,", "white"), ("ES IST EIN DATE.", "white"), ("ICH HATTE", RED), ("BLUMEN DABEI.", RED)], 1040, 120, 170)
    card("thumb_a.png", frame("clip3.mp4", 8.6), [("IM HEMD.", RED)], 1180, 250)
    card("thumb_b.png", frame("clip3.mp4", 4.5), [("DATE?", "white"), ("UMZUG.", RED)], 1080, 230)
    # RP 24.12.2026: thumb_b verrät „Umzug“; gleiches Bild, Text „Perfektes Date?“
    card("thumb_d.png", frame("clip3.mp4", 4.5), [("PERFEKTES", "white"), ("DATE?", RED)], 1080, 230)
    top = frame("clip2.mp4", 7.2).crop((0, 150, W, H // 2 + 150)).resize((W, H // 2))
    bot = frame("clip4.mp4", 2.5).crop((0, 250, W, H // 2 + 250)).resize((W, H // 2))
    split = Image.new("RGB", (W, H)); split.paste(top, (0, 0)); split.paste(bot, (0, H // 2))
    ImageDraw.Draw(split).rectangle((0, H // 2 - 6, W, H // 2 + 6), fill="black")
    card("thumb_c.png", split, [("ERWARTUNG", "white"), ("REALITÄT", RED)], H // 2 - 200, 190)
    print("ok")
