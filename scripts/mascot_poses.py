#!/usr/bin/env python3
"""Funke-Posen-Bibliothek (channel/mascot.md, Weg A).

Erzeugt mit Qwen Image 3 Edit (Higgsfield) aus master.png Posen auf weißem Grund und stellt sie
lokal frei (Flutfüllung vom Bildrand, nur Pillow). Ergebnis: channel/mascot/poses/<name>.png mit
transparentem Hintergrund, Rohbilder in channel/mascot/poses/raw/ (nicht committen).
Vorher Preis über den Estimate-Endpunkt abfragen; über BUDGET_USD wird nichts erzeugt.

Aufruf: python scripts/mascot_poses.py [--dry-run] [--only waving ...] [--cutout-only]
"""
import argparse
import html
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import mascot_round2 as r2  # noqa: E402
import style_test as st  # noqa: E402

DIR = st.ROOT / "channel" / "mascot"
OUT = DIR / "poses"
RAW = OUT / "raw"
MASTER = DIR / "master.png"
BUDGET_USD = 0.60

KEEP = (
    "Redraw exactly this robot character from the reference image, keep every design detail identical: "
    "old CRT television head with very rounded corners and a cross-hatched black ink frame, small round knobs on "
    "both sides, whole screen glowing neon cyan (#00E5FF), two big round friendly eyes with white highlights and a "
    "small smile line on the screen, thin antenna on the top right with a neon cyan ball, short ribbed body, short "
    "arms with thick round mitten hands, short thick stubby legs with round feet. Same hand-drawn black ink and "
    "cross-hatching style, same proportions. The character alone, full body, centered, with some margin, on a plain "
    "flat pure white background, no paper texture, no ground line, no shadow, nothing else in the image. "
    "Neon cyan only on the screen and the antenna ball. "
)

POSES = [
    ("waving", "winkt", "Waving happily with the right mitten hand raised high."),
    ("point_left", "zeigt nach links", "Body turned slightly, pointing with one arm stretched out to the left side of the image, eyes looking left."),
    ("point_right", "zeigt nach rechts", "Body turned slightly, pointing with one arm stretched out to the right side of the image, eyes looking right."),
    ("amazed", "staunt", "Amazed: eyes very big with sparkles, small round open mouth, both mittens raised to the sides of the screen."),
    ("startled", "erschrickt", "Startled: jumping slightly off the ground, arms up, eyes wide, small ink shock lines around the head."),
    ("cheering", "freut sich", "Cheering: both arms raised high, eyes are happy arcs, big open smile without teeth."),
    ("thinking", "denkt nach", "Thinking: one mitten hand touching the side of the head, eyes looking up, small ink question mark above."),
    ("sitting", "sitzt auf der Kante", "Sitting on a ledge that is not drawn: the body sits at the bottom of the figure, the bottom of the body forms a flat horizontal line, both stubby legs hang straight down below that line and dangle freely in the air in front, mitten hands rest flat beside the body on the same invisible line, relaxed smile. Front view."),
    ("walk_1", "läuft (Phase 1)", "Strict side profile view, the whole robot faces right and walks to the right, the screen is seen from the side as a narrow cyan edge with one eye visible, left leg stepping forward, right leg back, arms swinging. Not a front view."),
    ("walk_2", "läuft (Phase 2)", "Strict side profile view, the whole robot faces right and walks to the right, the screen is seen from the side as a narrow cyan edge with one eye visible, right leg stepping forward, left leg back, arms swinging the other way. Not a front view."),
    ("sad", "traurig", "Sad: head slightly lowered, eyes looking down, smile line turned slightly down, arms hanging."),
    ("holding_sign", "hält ein Schild", "Holding up a blank empty rectangular sign board with both mittens above the head, the sign is plain white with a black ink outline and no text."),
]


def cutout(src, dst, holes=()):
    """Weißen Hintergrund vom Bildrand her transparent machen."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    px = im.load()
    # Hintergrundfarbe aus dem Bildrand schätzen (weiß oder Papier)
    border = [px[x, y] for x in range(0, w, 16) for y in (2, h - 3)] + \
             [px[x, y] for y in range(0, h, 16) for x in (2, w - 3)]
    bg = [sorted(c[i] for c in border)[len(border) // 2] for i in range(3)]
    # Kandidaten für Hintergrund: nah an der Randfarbe oder sehr hell, kaum gesättigt
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if max(r, g, b) - min(r, g, b) < 35 and (
                min(r, g, b) > 215 or max(abs(r - bg[0]), abs(g - bg[1]), abs(b - bg[2])) < 45
            ):
                mp[x, y] = 255
    mask = mask.filter(ImageFilter.MedianFilter(5))  # Papierkörnung schließen
    mp = mask.load()
    step = 8
    seeds = [(x, 0) for x in range(0, w, step)] + [(x, h - 1) for x in range(0, w, step)]
    seeds += [(0, y) for y in range(0, h, step)] + [(w - 1, y) for y in range(0, h, step)]
    for s in seeds:
        if mp[s] == 255:
            ImageDraw.floodfill(mask, s, 128)
    # eingeschlossene helle Flächen im unteren Drittel (z. B. zwischen den Beinen) ebenfalls entfernen
    # (nur fast reines Weiß, damit helle Schraffur im Körper bleibt)
    strict = Image.new("L", (w, h), 0)
    sp = strict.load()
    for y in range(int(h * 0.65), h):
        for x in range(w):
            r, g, b = px[x, y]
            near_bg = max(abs(r - bg[0]), abs(g - bg[1]), abs(b - bg[2])) < 22 and min(bg) < 236
            if (min(r, g, b) > 238 or near_bg) and max(r, g, b) - min(r, g, b) < 20 and mp[x, y] != 128:
                sp[x, y] = 255
    strict = strict.filter(ImageFilter.MedianFilter(3))
    sp = strict.load()
    for y in range(int(h * 0.65), h, 6):
        for x in range(0, w, 6):
            if sp[x, y] == 255:
                ImageDraw.floodfill(strict, (x, y), 100)
                area = strict.histogram()[100]
                ImageDraw.floodfill(strict, (x, y), 128 if area > 1500 else 50)
    mp = mask.load()
    for y in range(int(h * 0.65), h):
        for x in range(w):
            if sp[x, y] == 128:
                mp[x, y] = 128
    alpha = mask.point(lambda v: 0 if v == 128 else 255)
    # gezielt eingeschlossene Papierreste entfernen (Saatpunkte in Originalkoordinaten)
    for seed in holes:
        probe = im.copy()
        ImageDraw.floodfill(probe, seed, (255, 0, 255), thresh=45)
        hole = Image.eval(probe.split()[1], lambda v: 255 if v == 0 else 0)
        hole = Image.composite(hole, Image.new("L", (w, h), 0), Image.eval(probe.split()[0], lambda v: 255 if v == 255 else 0))
        if 0 < hole.histogram()[255] < 15000:
            alpha.paste(0, mask=hole)
    alpha = alpha.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    bbox = alpha.getbbox()
    if bbox:
        pad = 16
        out = out.crop((max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, w), min(bbox[3] + pad, h)))
    out.save(dst, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--cutout-only", action="store_true")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    poses = [p for p in POSES if not args.only or p[0] in args.only]
    RAW.mkdir(parents=True, exist_ok=True)

    if not args.cutout_only:
        st.load_env()
        if not st.higgsfield_credentials():
            raise SystemExit("Keine Higgsfield-Keys in .env gefunden.")
        url = r2.upload(MASTER)
        est = st.http("POST", f"{r2.API}/estimate/{r2.MODEL}", r2.hf_headers(), r2.body(KEEP + poses[0][2], url))
        per_image = float(est.get("usd"))
        total = per_image * len(poses)
        print(f"Preis laut Higgsfield: {per_image:.4f} $ pro Bild, {total:.4f} $ für {len(poses)} Bilder")
        if args.dry_run:
            return
        if total > BUDGET_USD:
            raise SystemExit(f"Über Budget ({BUDGET_USD} $), nichts erzeugt.")
        n = 0
        for name, label, prompt in poses:
            try:
                st.download(r2.generate(KEEP + prompt, url), RAW / f"{name}.png")
                n += 1
                print(f"{name} ok")
            except Exception as e:  # noqa: BLE001
                print(f"{name} FEHLER: {e}")
        print(f"{n} Posen erzeugt, Kosten ca. {per_image * n:.4f} $")

    # neutrale Pose: Master freistellen (kein API-Aufruf)
    cutout(MASTER, OUT / "neutral.png", holes=[(580, 775)])  # Papier zwischen den Füßen
    for name, _, _ in POSES:
        if (RAW / f"{name}.png").exists():
            cutout(RAW / f"{name}.png", OUT / f"{name}.png")

    labels = [("neutral", "steht neutral")] + [(n, lab) for n, lab, _ in POSES]
    figs = "".join(
        f"<figure><img src='{n}.png' height='260'><figcaption>{html.escape(lab)} ({n})</figcaption></figure>"
        for n, lab in labels if (OUT / f"{n}.png").exists()
    )
    (OUT / "index.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Funke Posen</title>"
        "<style>body{font-family:sans-serif;display:flex;flex-wrap:wrap;gap:16px;"
        "background:repeating-conic-gradient(#ddd 0 25%,#fff 0 50%) 0 0/20px 20px}"
        "figure{margin:0;background:#efe9dd}figcaption{background:#fff;padding:2px 4px}</style>"
        "<h1 style='width:100%;background:#fff'>Funke Posen-Bibliothek (Karomuster = transparent)</h1>"
        f"{figs}",
        encoding="utf-8",
    )
    print(f"Übersicht: {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
