"""Thumbnails bauen (Teil der Stufe `gerendert`), 1280×720 für YouTube „Test & Compare“.

Liest videos/NNN-slug/metadata.json, Feld "thumbnails":

  "thumbnails": [
    {"id": "a", "text": "Saltos ja. Tasse?", "keyword": "Tasse?", "image": "assets/002.png"},
    {"id": "b", "text": "Das Hand-Problem", "keyword": "Hand", "image": "assets/044.png",
     "focus": 0.6}
  ]

Pro Variante: Motiv aus einem vorhandenen Bild (kostet nichts), rechts im Bild, links Papier
mit höchstens 3 Wörtern in fetter schwarzer Schrift, das Schlüsselwort in Neon-Cyan mit
schwarzer Kontur (Regeln in channel/prompts.md). "focus" (0 bis 1) verschiebt den
Bildausschnitt waagerecht, Standard 0.5.

Ausgabe: thumbnails/thumb_a.png usw. und thumbnails/uebersicht.png (alle nebeneinander, auch
klein wie auf dem Handy, zum Prüfen der Lesbarkeit). Das erste Thumbnail wird in
metadata.json als "thumbnail" eingetragen, falls dort noch keins steht.

Aufruf:
  python scripts/thumbnail.py videos/001-roboterhaende
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from render import CYAN, INK, PAPER, color_lock  # noqa: E402

SIZE = (1280, 720)
FONTS = [r"C:\Windows\Fonts\seguibl.ttf", r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def heavy_font(size):
    from PIL import ImageFont
    for path in FONTS:
        if pathlib.Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap(words, font, draw, max_w):
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if cur and draw.textlength(test, font=font) > max_w:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def build(video, spec):
    from PIL import Image, ImageDraw
    src = Image.open(video / spec["image"]).convert("RGB")
    src = color_lock(src)
    # Motiv: rechte 56 % des Thumbnails, Ausschnitt aus dem Bild nach "focus"
    mw, mh = round(SIZE[0] * 0.56), SIZE[1]
    scale = max(mw / src.width, mh / src.height) * 1.08
    src = src.resize((round(src.width * scale), round(src.height * scale)), Image.LANCZOS)
    fx = spec.get("focus", 0.5)
    left = round((src.width - mw) * fx)
    top = (src.height - mh) // 2
    motif = src.crop((left, top, left + mw, top + mh))

    canvas = Image.new("RGB", SIZE, PAPER)
    canvas.paste(motif, (SIZE[0] - mw, 0))
    # weicher Übergang vom Papier ins Motiv
    fade = Image.new("L", (160, SIZE[1]))
    for x in range(160):
        fade.paste(round(255 * (1 - x / 159)), (x, 0, x + 1, SIZE[1]))
    canvas.paste(Image.new("RGB", (160, SIZE[1]), PAPER), (SIZE[0] - mw, 0), fade)

    d = ImageDraw.Draw(canvas)
    words = spec["text"].split()
    if len(words) > 3:
        raise SystemExit(f"Thumbnail {spec['id']}: höchstens 3 Wörter, nicht {len(words)}.")
    keyword = spec.get("keyword", "")
    max_w = SIZE[0] * 0.42
    size = 170
    while size > 70:
        f = heavy_font(size)
        lines = wrap(words, f, d, max_w)
        line_h = round(size * 1.08)
        if len(lines) * line_h <= SIZE[1] * 0.8 and all(d.textlength(" ".join(l), font=f) <= max_w for l in lines):
            break
        size -= 8
    y = (SIZE[1] - len(lines) * line_h) // 2
    stroke = max(4, size // 18)
    for line in lines:
        x = 56
        for w in line:
            is_key = keyword and w.strip("?!.,") == keyword.strip("?!.,")
            d.text((x, y), w, font=f, fill=CYAN if is_key else INK,
                   stroke_width=stroke if is_key else 0, stroke_fill=INK)
            x += d.textlength(w + " ", font=f)
        y += line_h
    return canvas


def main():
    ap = argparse.ArgumentParser(description="Thumbnails bauen")
    ap.add_argument("video")
    args = ap.parse_args()
    video = pathlib.Path(args.video)
    video = video if video.is_absolute() else (ROOT / video).resolve()
    meta_path = video / "metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    specs = meta.get("thumbnails") or []
    if not specs:
        raise SystemExit("metadata.json hat keine \"thumbnails\". Erst im Skill thumbnail festlegen.")
    from PIL import Image
    out = video / "thumbnails"
    out.mkdir(exist_ok=True)
    made = []
    for spec in specs:
        im = build(video, spec)
        path = out / f"thumb_{spec['id']}.png"
        im.save(path)
        made.append((path, im))
        print(f"{path.relative_to(video)} ok")
    # Übersicht: groß und in Handy-Größe (ca. 360 px breit)
    sheet = Image.new("RGB", (SIZE[0] * len(made) // 2 + 20 * len(made), 360 + 220), (255, 255, 255))
    for i, (_, im) in enumerate(made):
        x = i * (SIZE[0] // 2 + 20)
        sheet.paste(im.resize((SIZE[0] // 2, SIZE[1] // 2)), (x, 0))
        sheet.paste(im.resize((320, 180)), (x, 380))
    sheet.save(out / "uebersicht.png")
    if not meta.get("thumbnail"):
        meta["thumbnail"] = str(made[0][0].relative_to(video).as_posix())
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Übersicht: {(out / 'uebersicht.png').relative_to(video)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
