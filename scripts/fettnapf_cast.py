#!/usr/bin/env python3
"""Figuren-Ensemble für Kanal 2 (Fettnapf) mit Muse Image 2 über fal.ai erzeugen.

Aufruf (im Repo-Ordner, FAL_KEY in .env):
    python scripts/fettnapf_cast.py master tim berger     # je 3 Ganzkörper-Varianten (0,01 $/Bild)
    python scripts/fettnapf_cast.py pick tim 2            # Variante 2 wird master.png
    python scripts/fettnapf_cast.py sheet tim berger      # Referenzbogen aus master.png (0,01 $/Bild)
    python scripts/fettnapf_cast.py sheets-all tim berger # Referenzbogen je Variante (sheet_v1..3.png)

Ergebnis: channels/fettnapf/cast/<figur>/master_v1..3.png, master.png, sheet.png
Kosten landen in channels/fettnapf/cast/costs.csv. Nur Standardbibliothek.
"""
import base64
import datetime
import json
import os
import pathlib
import shutil
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAST = ROOT / "channels" / "fettnapf" / "cast"
SPEC = json.loads((CAST / "ensemble.json").read_text(encoding="utf-8"))
SIZE = {"width": 1152, "height": 2048}   # 9:16, Vielfache von 16
PRICE = 0.01


def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    if not os.environ.get("FAL_KEY"):
        sys.exit("FAL_KEY fehlt in .env")


def call(endpoint, body):
    req = urllib.request.Request(
        f"https://fal.run/{endpoint}", data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Key {os.environ['FAL_KEY']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def save(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if url.startswith("data:"):
        path.write_bytes(base64.b64decode(url.split(",", 1)[1]))
    else:
        with urllib.request.urlopen(url, timeout=120) as r:
            path.write_bytes(r.read())
    print("  ->", path.relative_to(ROOT))


def log_cost(what, n):
    f = CAST / "costs.csv"
    new = not f.exists()
    with f.open("a", encoding="utf-8") as fh:
        if new:
            fh.write("datum,posten,bilder,kosten_usd\n")
        fh.write(f"{datetime.date.today()},{what},{n},{n * PRICE:.2f}\n")


def data_url(path):
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def master(cid, n=3):
    c = SPEC["characters"][cid]
    print(f"{c['name']}: {n} Varianten, ca. {n * PRICE:.2f} $")
    res = call("meta/muse-image-2", {"prompt": f"{SPEC['style']} {c['prompt']}", "image_size": SIZE,
                                     "num_images": n, "output_format": "png"})
    for i, img in enumerate(res["images"], 1):
        save(img["url"], CAST / cid / f"master_v{i}.png")
    log_cost(f"master {cid}", len(res["images"]))


def pick(cid, v):
    shutil.copyfile(CAST / cid / f"master_v{v}.png", CAST / cid / "master.png")
    print(f"{cid}: Variante {v} ist jetzt master.png")


def sheet(cid, variant=None):
    c = SPEC["characters"][cid]
    suffix = f"_v{variant}" if variant else ""
    m = CAST / cid / f"master{suffix}.png"
    if not m.exists():
        sys.exit(f"{cid}: {m.name} fehlt (zuerst master bzw. pick)")
    print(f"{c['name']}: Referenzbogen aus {m.name}, ca. {PRICE:.2f} $")
    res = call("meta/muse-image-2/edit", {"prompt": SPEC["sheet_prompt"], "image_urls": [data_url(m)],
                                          "image_size": SIZE, "num_images": 1, "output_format": "png"})
    save(res["images"][0]["url"], CAST / cid / f"sheet{suffix}.png")
    log_cost(f"sheet {cid}{suffix}", 1)


if __name__ == "__main__":
    load_env()
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "master":
        for cid in args:
            master(cid)
    elif cmd == "pick":
        pick(args[0], int(args[1]))
    elif cmd == "sheet":
        for cid in args:
            sheet(cid)
    elif cmd == "sheets-all":          # Referenzbogen für jede Variante, zum Vergleichen
        for cid in args:
            for v in sorted(p.stem[-1] for p in (CAST / cid).glob("master_v*.png")):
                sheet(cid, int(v))
    else:
        sys.exit(__doc__)
