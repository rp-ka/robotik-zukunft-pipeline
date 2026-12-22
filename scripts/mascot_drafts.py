#!/usr/bin/env python3
"""Funke-Entwürfe für das Master-Bild (channel/mascot.md, Abschnitt 2, Schritt 1).

Aufruf: python scripts/mascot_drafts.py
Ergebnis: channel/mascot/drafts/NN.png und channel/mascot/drafts/index.html.
Kosten: 10 Bilder Higgsfield Soul 2, ca. 0,0032 $ pro Bild.
"""
import html
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import style_test as st  # noqa: E402

OUT = st.ROOT / "channel" / "mascot" / "drafts"

BASE = (
    "Character design sheet of a single small friendly robot mascot, full body, standing, "
    "centered on plain empty warm off-white paper, nothing else in the image. "
    "Cross-hatched head, one thin straight antenna on the top right of the head with a glowing neon cyan ball tip, "
    "thin stick arms with round mitten hands, short straight stick legs with small flat feet, no mouth, "
    "neon cyan only on the visor and the antenna tip. "
)

VARIANTS = [
    ("vorne, breiter Kopf 4:3, Visier über ganze Breite",
     "Front view. Wide rounded-rectangle head (4:3), a horizontal neon cyan visor across almost the full head width with exactly one round eye inside, small boxy body narrower than the head."),
    ("¾-Ansicht, breiter Kopf 4:3, Visier über ganze Breite",
     "Three-quarter view. Wide rounded-rectangle head (4:3), a horizontal neon cyan visor across almost the full head width with exactly one round eye inside, small boxy body narrower than the head."),
    ("vorne, sehr großer Kopf (Kopf = halbe Höhe)",
     "Front view. Very large wide rounded-rectangle head taking half of the total height, horizontal neon cyan visor with exactly one big round eye, tiny boxy body, very short legs."),
    ("vorne, Röhrenfernseher-Kopf, rundes Visier",
     "Front view. Head shaped like a small old CRT television with rounded corners, a round neon cyan screen with exactly one round eye inside, small boxy body."),
    ("vorne, schmales Schlitz-Visier",
     "Front view. Wide rounded-rectangle head, a narrow horizontal neon cyan slit visor with exactly one round eye inside that slightly overlaps the slit, small boxy body."),
    ("¾-Ansicht, kissenförmiger Kopf, großes Auge",
     "Three-quarter view. Soft pillow-shaped rounded head, horizontal neon cyan visor with exactly one large round eye, small rounded boxy body."),
    ("vorne, Kopf und Körper gleich breit, kompakt",
     "Front view. Compact robot, rounded-rectangle head and boxy body of almost the same width, horizontal neon cyan visor with exactly one round eye, short legs."),
    ("vorne, längere Beine, schlanker",
     "Front view. Wide rounded-rectangle head, horizontal neon cyan visor with exactly one round eye, slim small body, slightly longer stick legs, curious posture."),
    ("¾-Ansicht, Visier mit dickem Tuscherahmen",
     "Three-quarter view. Wide rounded-rectangle head, horizontal neon cyan visor framed by a thick black ink border with exactly one round eye inside, small boxy body."),
    ("vorne, winkt, breiter Kopf",
     "Front view, waving with one mitten hand. Wide rounded-rectangle head (4:3), horizontal neon cyan visor with exactly one round eye, small boxy body narrower than the head."),
]


def main():
    st.load_env()
    if not st.higgsfield_credentials():
        raise SystemExit("Keine Higgsfield-Keys in .env gefunden.")
    ok = []
    for i, (label, variant) in enumerate(VARIANTS, 1):
        prompt = f"{st.STYLE} {BASE}{variant} {st.AVOID}"
        path = OUT / f"{i:02d}.png"
        try:
            st.download(st.run_higgsfield(prompt), path)
            ok.append(i)
            print(f"Entwurf {i:02d} ok")
        except Exception as e:  # noqa: BLE001
            print(f"Entwurf {i:02d} FEHLER: {e}")
    cells = "".join(
        f"<figure><img src='{i:02d}.png' width='360'><figcaption><b>{i:02d}</b> {html.escape(label)}</figcaption></figure>"
        for i, (label, _) in enumerate(VARIANTS, 1) if i in ok
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Funke-Entwürfe</title>"
        "<style>body{font-family:sans-serif;display:flex;flex-wrap:wrap;gap:12px}figure{margin:0}</style>"
        f"<h1 style='width:100%'>Funke-Entwürfe: Nummer für master.png wählen</h1>{cells}",
        encoding="utf-8",
    )
    print(f"{len(ok)} Entwürfe, Übersicht: {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
