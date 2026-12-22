"""F006: 3 Thumbnails aus Standbildern (Nachtsicht aus render_tmp/s_2.mp4, sonst Clips), Text per Pillow.
    python channels/fettnapf/videos/F006-wg-joghurt/render.py   # erzeugt render_tmp/s_2.mp4
    python channels/fettnapf/videos/F006-wg-joghurt/make_cards.py
"""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "thumbs_src"; SRC.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
IMPACT = "C:/Windows/Fonts/impact.ttf"


def frame(clip, t):
    p = SRC / f"{pathlib.Path(clip).stem}_{t}.png"
    if not p.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str((HERE / clip if "/" in clip else HERE / "clips" / clip)), "-frames:v", "1", str(p)], check=True)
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
    card("thumb_a.png", frame("render_tmp/s_2.mp4", 2.4), [("ICH WAR'S?!", RED)], 1180, 230)
    card("thumb_b.png", frame("clip3.mp4", 5.0), [("DER DIEB", "white"), ("BIN ICH.", RED)], 70, 190)
    card("thumb_c.png", frame("clip4.mp4", 2.3), [("SIE WEISS ES.", RED)], 1250, 200)
    print("ok")
