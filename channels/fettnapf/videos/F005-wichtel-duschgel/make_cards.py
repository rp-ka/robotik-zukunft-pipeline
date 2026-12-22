"""F005: Titelkarte (erstes Bild des Videos) und Thumbnails aus Standbildern der Clips, Text per Pillow."""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "thumbs_src"; SRC.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
IMPACT, ARIAL = "C:/Windows/Fonts/impact.ttf", "C:/Windows/Fonts/arialbd.ttf"

def frame(clip, t):
    p = SRC / f"{pathlib.Path(clip).stem}_{t}.png"
    if not p.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(HERE / "clips" / clip), "-frames:v", "1", str(p)], check=True)
    return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)

def band(img, y0, y1, alpha=150):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(y0, y1):
        edge = min(y - y0, y1 - y) / 80
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(alpha * min(1, edge))))
    return Image.alpha_composite(img.convert("RGBA"), ov)

def centered(d, y, lines, font, sw):
    for text, color in lines:
        w = d.textlength(text, font=font); d.text(((W - w) / 2, y), text, font=font, fill=color, stroke_width=sw, stroke_fill="black")
        y += int(font.size * 1.12)
    return y

def inset(img, pic, box, rot=-6):
    x, y, w = box
    p = pic.copy(); p.thumbnail((w, w * 2))
    fr = Image.new("RGB", (p.width + 24, p.height + 24), "white"); fr.paste(p, (12, 12))
    fr = ImageDraw.Draw(fr) and fr
    fr = fr.convert("RGBA").rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(fr, (x, y))

def title_card():
    img = band(frame("clip1.mp4", 8.6), 990, 1560)
    gift = Image.open(HERE.parents[1] / "cast" / "requisiten" / "duschgel_winterzauber.png").convert("RGB")
    gift = gift.crop((0, int(gift.height * 0.2), gift.width, int(gift.height * 0.85)))
    inset(img, gift, (40, 640, 260), rot=8)
    d = ImageDraw.Draw(img)
    centered(d, 1030, [("ICH HAB DAS GESCHENK", "white"), ("MEINER TANTE", "white"), ("WEITERVERSCHENKT.", RED), ("MIT KARTE.", "white")], ImageFont.truetype(IMPACT, 112), 9)
    p = HERE / "titlecard.png"; img.convert("RGB").save(p); return p

def thumb(name, base, lines, y, size=210, extra=None):
    img = band(base, y - 40, y + len(lines) * int(size * 1.12) + 40, 120)
    if extra: extra(img)
    d = ImageDraw.Draw(img)
    centered(d, y, lines, ImageFont.truetype(IMPACT, size), 12)
    img.convert("RGB").save(HERE / name)

if __name__ == "__main__":
    print(title_card())
    import shutil; shutil.copy(HERE / "titlecard.png", HERE / "thumb_a_base.png")
    thumb("thumb_a.png", frame("clip1.mp4", 8.6), [("PEINLICH.", RED)], 1180, 250,
          extra=lambda im: inset(im, Image.open(HERE.parents[1] / "cast" / "requisiten" / "duschgel_winterzauber.png").convert("RGB"), (50, 640, 260), 8))
    thumb("thumb_b.png", frame("clip3_v2.mp4", 6.5), [("DIE", "white"), ("RÜCKSEITE …", RED)], 1100, 200)
    top = frame("clip1.mp4", 8.6).crop((0, 0, W, H // 2 + 200)).resize((W, H // 2))
    bot = frame("clip3_v2.mp4", 8.5).crop((0, 300, W, H // 2 + 500)).resize((W, H // 2))
    split = Image.new("RGB", (W, H)); split.paste(top, (0, 0)); split.paste(bot, (0, H // 2))
    ImageDraw.Draw(split).rectangle((0, H // 2 - 6, W, H // 2 + 6), fill="black")
    thumb("thumb_c.png", split, [("WER WAR'S?", RED)], H // 2 - 130, 220)
    (HERE / "thumb_a_base.png").unlink()
