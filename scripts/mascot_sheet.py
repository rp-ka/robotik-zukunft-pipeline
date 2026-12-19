#!/usr/bin/env python3
"""Funke-Referenzbogen aus channel/mascot/master.png (channel/mascot.md, Abschnitt 2, Schritt 3).

Erzeugt mit Qwen Image 3 Edit (Higgsfield) 3 Ansichten und 5 Ausdrücke, kopiert master.png als
view_front.png und setzt turnaround.png und expressions.png als Bögen zusammen (Pillow).
Vorher Preis über den Estimate-Endpunkt abfragen; über BUDGET_USD wird nichts erzeugt.

Aufruf: python scripts/mascot_sheet.py [--dry-run] [--only view_34 expr_happy ...]
"""
import argparse
import html
import shutil
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import mascot_round2 as r2  # noqa: E402
import style_test as st  # noqa: E402

DIR = st.ROOT / "channel" / "mascot"
MASTER = DIR / "master.png"
BUDGET_USD = 0.40

KEEP = (
    "Redraw exactly this robot character from the reference image, keep every design detail identical: "
    "old CRT television head with very rounded corners and a cross-hatched black ink frame, small round knobs on "
    "both sides, whole screen glowing neon cyan (#00E5FF), two big round friendly eyes with white highlights and a "
    "small smile line on the screen, thin antenna on the top right with a neon cyan ball, short ribbed body, short "
    "arms with thick round mitten hands, short thick stubby legs with round feet. Same hand-drawn black ink and "
    "cross-hatching style, same proportions, plain warm off-white paper, full body, centered, nothing else in the "
    "image. Neon cyan only on the screen and the antenna ball. "
)

ITEMS = [
    ("view_34", "Ansicht 3/4", "Three-quarter view: the whole robot is clearly rotated 45 degrees to its right, so the left side of the television casing and its side knob are clearly visible and the screen is seen at an angle and foreshortened, body and feet also turned, neutral friendly expression. Not a front view."),
    ("view_side", "Ansicht Seite", "Exact side profile view facing left, the screen seen edge-on, antenna visible, neutral pose."),
    ("view_back", "Ansicht hinten", "View from behind: the back of the television head with cross-hatched casing and "
     "small vent lines, no face visible, antenna on the top left as seen from behind, neutral pose."),
    ("expr_happy", "freut sich", "Front view, very happy: both eyes are curved happy arcs, big smile line, both mitten "
     "hands raised in joy."),
    ("expr_amazed", "staunt", "Front view, amazed: eyes very big and round with sparkles, small round 'o' mouth line, "
     "small ink burst lines around the head."),
    ("expr_curious", "neugierig", "Front view, curious: head slightly tilted, eyes looking up to the side, one mitten "
     "hand at the chin."),
    ("expr_thinking", "denkt nach", "Front view, thinking: eyes looking up, one mitten hand touching the side of the head, "
     "a small ink question mark above the antenna."),
    ("expr_worried", "besorgt", "Front view, worried but still cute: eyes looking down, smile line turned into a small "
     "wavy line, a small ink sweat drop on the screen frame, mitten hands held together."),
]


def sheet(names, out, labels):
    from PIL import Image, ImageDraw
    imgs = [Image.open(DIR / f"{n}.png").convert("RGB") for n in names]
    h = 600
    imgs = [im.resize((int(im.width * h / im.height), h)) for im in imgs]
    pad = 24
    w = sum(im.width for im in imgs) + pad * (len(imgs) + 1)
    canvas = Image.new("RGB", (w, h + 2 * pad + 30), (240, 235, 225))
    x = pad
    draw = ImageDraw.Draw(canvas)
    for im, label in zip(imgs, labels):
        canvas.paste(im, (x, pad))
        draw.text((x, h + pad + 6), label, fill=(0, 0, 0))
        x += im.width + pad
    canvas.save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    items = [it for it in ITEMS if not args.only or it[0] in args.only]
    st.load_env()
    if not st.higgsfield_credentials():
        raise SystemExit("Keine Higgsfield-Keys in .env gefunden.")

    url = r2.upload(MASTER)
    est = st.http("POST", f"{r2.API}/estimate/{r2.MODEL}", r2.hf_headers(), r2.body(KEEP + items[0][2], url))
    per_image = float(est.get("usd"))
    total = per_image * len(items)
    print(f"Preis laut Higgsfield: {per_image:.4f} $ pro Bild, {total:.4f} $ für {len(items)} Bilder")
    if args.dry_run:
        return
    if total > BUDGET_USD:
        raise SystemExit(f"Über Budget ({BUDGET_USD} $), nichts erzeugt.")

    shutil.copyfile(MASTER, DIR / "view_front.png")
    ok = []
    for name, label, prompt in items:
        try:
            st.download(r2.generate(KEEP + prompt, url), DIR / f"{name}.png")
            ok.append(name)
            print(f"{name} ok")
        except Exception as e:  # noqa: BLE001
            print(f"{name} FEHLER: {e}")
    print(f"{len(ok)} Bilder, Kosten ca. {per_image * len(ok):.4f} $")

    views = ["view_front", "view_34", "view_side", "view_back"]
    exprs = [n for n, _, _ in ITEMS if n.startswith("expr_")]
    labels = {n: lab for n, lab, _ in ITEMS} | {"view_front": "Ansicht vorne"}
    if all((DIR / f"{n}.png").exists() for n in views):
        sheet(views, DIR / "turnaround.png", [labels[n] for n in views])
    if all((DIR / f"{n}.png").exists() for n in exprs):
        sheet(exprs, DIR / "expressions.png", [labels[n] for n in exprs])

    figs = "".join(
        f"<figure><img src='{n}.png' width='320'><figcaption>{html.escape(labels[n])} ({n})</figcaption></figure>"
        for n in ["view_front", *[n for n, _, _ in ITEMS]] if (DIR / f"{n}.png").exists()
    )
    (DIR / "index.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Funke Referenzbogen</title>"
        "<style>body{font-family:sans-serif;display:flex;flex-wrap:wrap;gap:12px}figure{margin:0}</style>"
        f"<h1 style='width:100%'>Funke Referenzbogen (Entwurf, wartet auf Freigabe 2)</h1>{figs}",
        encoding="utf-8",
    )
    print(f"Übersicht: {DIR / 'index.html'}")


if __name__ == "__main__":
    main()
