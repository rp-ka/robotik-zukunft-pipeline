#!/usr/bin/env python3
"""Funke Runde 2: Entwurf 04 per Qwen Image 3 Edit (Higgsfield) überarbeiten.

Soul 2 hat keinen Bild-Eingang, deshalb Qwen Image 3 Edit mit drafts/04.png als Referenz.
Vorher Preis über den Estimate-Endpunkt abfragen; über BUDGET_USD wird nichts erzeugt.

Aufruf: python scripts/mascot_round2.py [--dry-run]
Ergebnis: channel/mascot/drafts/round2/NN.png und index.html.
"""
import argparse
import html
import json
import sys
import urllib.request

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import style_test as st  # noqa: E402

SRC = st.ROOT / "channel" / "mascot" / "drafts" / "04.png"
OUT = st.ROOT / "channel" / "mascot" / "drafts" / "round2"
API = "https://api.higgsfield.ai"
MODEL = "alibaba/qwen-image-3/edit"
BUDGET_USD = 0.10

KEEP = (
    "Redraw this exact robot character from the reference image: same old CRT television head with a "
    "cross-hatched black ink frame, whole screen glowing neon cyan (#00E5FF), antenna on the top right with a "
    "neon cyan ball, ribbed boxy body, round mitten hands, short legs. Same hand-drawn black ink and "
    "cross-hatching style on plain warm off-white paper, full body, front view, centered, nothing else in the image. "
    "Neon cyan only on the screen and the antenna ball. Make it cuter and more huggable: "
)
VARIANTS = [
    ("1 Auge, groß und mittig, Kindchenschema",
     "head a bit bigger and rounder, softer rounded corners, shorter arms and legs; one big round friendly eye "
     "centered in the upper half of the screen with a large black pupil and two white highlights, small gentle smile line."),
    ("2 Augen, groß und rund, Kindchenschema",
     "head a bit bigger and rounder, softer rounded corners, shorter arms and legs; two big round friendly eyes side "
     "by side in the upper half of the screen, large black pupils with two white highlights each, small gentle smile line."),
]


def hf_headers():
    kid, sec = st.higgsfield_credentials()
    return {"Authorization": f"Key {kid}:{sec}", "Content-Type": "application/json"}


def upload(path):
    meta = st.http("POST", f"{API}/files/generate-upload-url", hf_headers(), {"content_type": "image/png"})
    req = urllib.request.Request(meta["upload_url"], data=path.read_bytes(), method="PUT",
                                 headers={**meta.get("upload_headers", {}), "User-Agent": st.USER_AGENT})
    with urllib.request.urlopen(req, timeout=120):
        pass
    return meta["public_url"]


def body(prompt, url):
    return {"prompt": prompt, "image_urls": [url], "aspect_ratio": "4:3", "resolution": "1k"}


def generate(prompt, url):
    sub = st.http("POST", f"{API}/{MODEL}", hf_headers(), body(prompt, url))
    status_url = sub.get("status_url") or f"{API}/requests/{sub['request_id']}/status"
    res = st.poll(status_url, hf_headers(), lambda r: r.get("status") in ("completed", "failed", "nsfw", "canceled"))
    if res.get("status") != "completed":
        raise RuntimeError(f"Higgsfield: {res.get('status')} {res.get('error') or ''}")
    return res["images"][0]["url"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="nur Preis abfragen")
    args = ap.parse_args()
    st.load_env()
    if not st.higgsfield_credentials():
        raise SystemExit("Keine Higgsfield-Keys in .env gefunden.")

    url = upload(SRC)
    print("Referenz hochgeladen.")
    try:
        est = st.http("POST", f"{API}/estimate/{MODEL}", hf_headers(), body(KEEP + VARIANTS[0][1], url))
        per_image = float(est.get("usd"))
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"Preis nicht ermittelbar, breche ab: {e}")
    total = per_image * len(VARIANTS)
    print(f"Preis laut Higgsfield: {per_image:.4f} $ pro Bild, {total:.4f} $ für {len(VARIANTS)} Bilder")
    if args.dry_run:
        return
    if total > BUDGET_USD:
        raise SystemExit(f"Über Budget ({BUDGET_USD} $), nichts erzeugt.")

    ok = []
    for i, (label, variant) in enumerate(VARIANTS, 1):
        try:
            st.download(generate(KEEP + variant, url), OUT / f"{i:02d}.png")
            ok.append(i)
            print(f"Runde 2, Variante {i:02d} ok")
        except Exception as e:  # noqa: BLE001
            print(f"Runde 2, Variante {i:02d} FEHLER: {e}")
    cells = "".join(
        f"<figure><img src='{i:02d}.png' width='380'><figcaption><b>R2-{i:02d}</b> {html.escape(label)}</figcaption></figure>"
        for i, (label, _) in enumerate(VARIANTS, 1) if i in ok
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Funke Runde 2</title>"
        "<style>body{font-family:sans-serif;display:flex;flex-wrap:wrap;gap:12px}figure{margin:0}</style>"
        "<h1 style='width:100%'>Funke Runde 2 (Basis: Entwurf 04)</h1>"
        f"<figure><img src='../04.png' width='380'><figcaption><b>Basis 04</b></figcaption></figure>{cells}",
        encoding="utf-8",
    )
    print(f"{len(ok)} Varianten, Kosten ca. {per_image * len(ok):.4f} $, Übersicht: {OUT / 'index.html'}")
    print(json.dumps({"ok": len(ok)}))


if __name__ == "__main__":
    main()
