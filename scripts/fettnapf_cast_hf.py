#!/usr/bin/env python3
"""Ganzkörperbilder für Kanal 2 (Fettnapf) über Higgsfield Soul 2 statt fal.ai.

Aufruf (im Repo-Ordner, HF_API_KEY_ID/HF_API_KEY_SECRET in .env):
    python scripts/fettnapf_cast_hf.py tim berger            # je 3 Varianten, ca. 0,004 $/Bild
    python scripts/fettnapf_cast_hf.py tim --aspect 3:4      # anderes Hochformat

Ergebnis: channels/fettnapf/cast/<figur>/master_v1..3.png, Kosten in channels/fettnapf/cast/costs.csv.
Vorhandene Dateien werden übersprungen.

Referenzbogen (Ansichten + Gesichtsausdrücke) aus master.png, über qwen-image-3/edit (ca. 0,075 $/Bild):
    python scripts/fettnapf_cast_hf.py tim berger --sheet     # -> <figur>/sheet_try<k>.png
Den gewählten Versuch danach nach <figur>/sheet.png kopieren.
"""
import argparse
import csv
import datetime
import io
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import style_test as st  # noqa: E402
import visuals as vis  # noqa: E402  (headers, estimate, generate)

CAST = ROOT / "channels" / "fettnapf" / "cast"
SPEC = json.loads((CAST / "ensemble.json").read_text(encoding="utf-8"))
MODEL = vis.SCENE_MODEL
SHEET_MODEL = vis.MASCOT_MODEL

# Detailkorrekturen für den Referenzbogen (RP, 20.12.2026)
SHEET_FIXES = {
    "tim": "Make the small gap between his upper front teeth clearly visible when he smiles. "
           "The small silver hoop earring is in his LEFT ear. Plain white t-shirt without any print.",
    "berger": "Her silver bob is clearly asymmetric: chin-length on one side, noticeably shorter on the other. "
              "The red cat-eye reading glasses hang from a thin beaded chain attached to the glasses' arms. "
              "A small silver alpaca brooch is pinned on the turtleneck collar, not a pendant.",
}


def save_png(url, path):
    from PIL import Image
    req = urllib.request.Request(url, headers={"User-Agent": st.USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        im = Image.open(io.BytesIO(r.read())).convert("RGB")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    print(f"  -> {path.relative_to(ROOT)} ({im.size[0]}x{im.size[1]})")


def log_cost(item, n, usd):
    f = CAST / "costs.csv"
    new = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["datum", "posten", "bilder", "kosten_usd"])
        w.writerow([datetime.date.today().isoformat(), item, n, f"{usd:.4f}"])


def make_sheet(cid, aspect, extra="", max_tries=2):
    master = CAST / cid / "master.png"
    if not master.exists():
        sys.exit(f"{master.relative_to(ROOT)} fehlt.")
    tries = sorted((CAST / cid).glob("sheet_try*.png"))
    k = len(tries) + 1
    if k > max_tries:
        print(f"{cid}: schon {len(tries)} Versuche, kein weiterer.")
        return
    prompt = f"{SPEC['sheet_prompt']} {SHEET_FIXES.get(cid, '')} {extra}".strip()
    body = {"prompt": prompt, "image_urls": [vis.upload(master)], "aspect_ratio": aspect, "resolution": "2k"}
    usd = vis.estimate(SHEET_MODEL, body)
    print(f"{SPEC['characters'][cid]['name']}: Bogen Versuch {k}, ca. {usd} $ ({aspect})")
    save_png(vis.generate(SHEET_MODEL, body), CAST / cid / f"sheet_try{k}.png")
    log_cost(f"higgsfield qwen-image-3/edit sheet {cid} try{k} ({aspect})", 1, usd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--sheet", action="store_true", help="Referenzbogen aus master.png statt Master-Varianten")
    ap.add_argument("--extra", default="", help="Zusatz zum Bogen-Prompt (z. B. für einen zweiten Versuch)")
    a = ap.parse_args()
    st.load_env()
    if not st.higgsfield_credentials():
        sys.exit("Keine Higgsfield-Keys in .env (HF_API_KEY_ID und HF_API_KEY_SECRET).")
    if a.sheet:
        for cid in a.ids:
            make_sheet(cid, a.aspect, a.extra)
        return
    for cid in a.ids:
        c = SPEC["characters"][cid]
        body = {"prompt": f"{SPEC['style']} {c['prompt']}", "aspect_ratio": a.aspect}
        usd = vis.estimate(MODEL, body)
        print(f"{c['name']}: {a.n} Bilder, je ca. {usd} $ ({a.aspect})")
        for i in range(1, a.n + 1):
            out = CAST / cid / f"master_v{i}.png"
            if out.exists():
                print(f"  {out.name} vorhanden, übersprungen")
                continue
            save_png(vis.generate(MODEL, body), out)
            log_cost(f"higgsfield soul2 master {cid} v{i} ({a.aspect})", 1, usd)


if __name__ == "__main__":
    main()
