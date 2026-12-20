"""Bilder zum Storyboard erzeugen (Stufe `bebildert`), über die Higgsfield-API.

Liest videos/NNN-slug/storyboard.json und erzeugt für jede Einstellung assets/NNN.png
in 1920×1080:

  scene         Higgsfield Soul 2, nur Text-Prompt
  mascot_scene  Qwen Image 3 Edit mit Funkes Referenzbildern (mascot_refs)
  real_clip     kein Bild, sondern assets/NNN.mp4 über scripts/muse_video.py (Muse Video 2)

Vor dem ersten Bild fragt das Skript den Preis bei Higgsfield ab (/estimate) und bricht ab,
wenn die Summe über --budget liegt. Vorhandene Bilder werden übersprungen, ein Neustart
macht also nur weiter. Jede Abrechnung landet in costs.csv.

Aufruf:
  python scripts/visuals.py videos/001-roboterhaende --dry-run    # nur Preise
  python scripts/visuals.py videos/001-roboterhaende --only 001,016,019   # Stichprobe
  python scripts/visuals.py videos/001-roboterhaende              # alles, Status bebildert
  python scripts/visuals.py videos/001-roboterhaende --redo 007   # ein Bild neu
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
import style_test as st  # noqa: E402  (Env, HTTP, Polling, Download)

API = "https://api.higgsfield.ai"
SCENE_MODEL = "higgsfield-ai/soul/v2/standard"
MASCOT_MODEL = "alibaba/qwen-image-3/edit"
SIZE = (1920, 1080)
FALLBACK_USD = {SCENE_MODEL: 0.004, MASCOT_MODEL: 0.075}  # laut /estimate am 17.12.2026


def headers():
    kid, sec = st.higgsfield_credentials()
    return {"Authorization": f"Key {kid}:{sec}", "Content-Type": "application/json",
            "User-Agent": st.USER_AGENT}


def upload(path):
    meta = st.http("POST", f"{API}/files/generate-upload-url", headers(), {"content_type": "image/png"})
    req = urllib.request.Request(meta["upload_url"], data=path.read_bytes(), method="PUT",
                                 headers={**meta.get("upload_headers", {}), "User-Agent": st.USER_AGENT})
    with urllib.request.urlopen(req, timeout=120):
        pass
    return meta["public_url"]


def request_body(shot, ref_urls):
    if shot["kind"] == "mascot_scene":
        return MASCOT_MODEL, {"prompt": shot["prompt"], "image_urls": ref_urls,
                              "aspect_ratio": "16:9", "resolution": "2k"}
    return SCENE_MODEL, {"prompt": shot["prompt"], "aspect_ratio": "16:9"}


def estimate(model, body):
    try:
        return float(st.http("POST", f"{API}/estimate/{model}", headers(), body).get("usd"))
    except Exception as e:  # noqa: BLE001
        print(f"  Preisabfrage für {model} fehlgeschlagen ({e}), rechne mit {FALLBACK_USD[model]} $")
        return FALLBACK_USD[model]


def generate(model, body):
    sub = st.http("POST", f"{API}/{model}", headers(), body)
    status_url = sub.get("status_url") or f"{API}/requests/{sub['request_id']}/status"
    res = st.poll(status_url, headers(), lambda r: r.get("status") in ("completed", "failed", "nsfw", "canceled"))
    if res.get("status") != "completed":
        raise RuntimeError(f"{res.get('status')} {res.get('error') or ''}".strip())
    return res["images"][0]["url"]


def fit_1080(raw_bytes, target):
    """Auf 1920×1080 bringen: mittig auf 16:9 zuschneiden, dann skalieren."""
    from PIL import Image
    im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    w, h = im.size
    want = SIZE[0] / SIZE[1]
    if abs(w / h - want) > 0.01:
        if w / h > want:
            nw = round(h * want)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = round(w / want)
            im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    src = im.size
    if im.size != SIZE:
        im = im.resize(SIZE, Image.LANCZOS)
    target.parent.mkdir(parents=True, exist_ok=True)
    im.save(target)
    return src


def log_cost(video, item, usd):
    path = video / "costs.csv"
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["datum", "stufe", "posten", "usd"])
        w.writerow([datetime.date.today().isoformat(), "visuals", item, f"{usd:.4f}"])


def ids(values):
    """Einstellungs-Nummern aus "001,016" oder 1 16 (PowerShell macht aus 001,016 eine Zahlenliste)."""
    out = set()
    for v in values or []:
        out |= {p.strip().zfill(3) for p in str(v).replace(" ", ",").split(",") if p.strip()}
    return out


def main():
    ap = argparse.ArgumentParser(description="Bilder zum Storyboard über Higgsfield erzeugen")
    ap.add_argument("video")
    ap.add_argument("--dry-run", action="store_true", help="nur Preise abfragen, nichts erzeugen")
    ap.add_argument("--only", nargs="+", help='nur diese Einstellungen, z. B. "001,016,019" oder 1 16 19')
    ap.add_argument("--redo", nargs="+", help="diese Einstellungen neu erzeugen, auch wenn das Bild existiert")
    ap.add_argument("--budget", type=float, default=1.50, help="Obergrenze in $ für diesen Lauf")
    args = ap.parse_args()

    video = pathlib.Path(args.video)
    video = video if video.is_absolute() else (ROOT / video).resolve()
    status_file = video / "status"
    status = status_file.read_text(encoding="utf-8").strip() if status_file.exists() else ""
    if status not in ("storyboard", "bebildert"):
        raise SystemExit(f"Status ist '{status}', erwartet 'storyboard'.")
    st.load_env()
    if not st.higgsfield_credentials():
        raise SystemExit("Keine Higgsfield-Keys in .env (HF_API_KEY_ID und HF_API_KEY_SECRET).")

    data = json.loads((video / "storyboard.json").read_text(encoding="utf-8"))
    clips = [s for s in data["shots"] if s.get("kind") == "real_clip"]
    shots = [s for s in data["shots"] if s.get("kind") != "real_clip"]
    redo = ids(args.redo)
    only = ids(args.only) | redo if (args.only or redo) else None
    todo = [s for s in shots if (only is None or s["id"] in only)
            and (s["id"] in redo or not (video / s["image"]).exists())]
    if not todo:
        print("Alle Bilder sind schon da.")
    missing = [s["id"] for s in todo if not s.get("prompt")]
    if missing:
        raise SystemExit(f"Ohne Prompt: {', '.join(missing)}. Erst den Skill storyboard abschließen.")

    # Referenzbilder einmal hochladen (nur wenn Maskottchen-Szenen dabei sind)
    refs = {}
    if any(s["kind"] == "mascot_scene" for s in todo) and not args.dry_run:
        for rel in sorted({r for s in todo for r in s.get("mascot_refs", [])}):
            refs[rel] = upload(ROOT / rel)
        print(f"{len(refs)} Referenzbilder hochgeladen.")

    price = {}
    for s in todo:
        model, body = request_body(s, [refs.get(r, "https://example.com/ref.png") for r in s.get("mascot_refs", [])])
        if model not in price:
            price[model] = estimate(model, body)
    total = sum(price[request_body(s, [])[0]] for s in todo)
    n_m = sum(1 for s in todo if s["kind"] == "mascot_scene")
    print(f"{len(todo)} Bilder ({len(todo) - n_m} Szenen, {n_m} mit Funke), ca. {total:.3f} $")
    for model, usd in price.items():
        print(f"  {model}: {usd:.4f} $ pro Bild")
    if args.dry_run:
        return 0
    if total > args.budget:
        raise SystemExit(f"Über dem Budget von {args.budget:.2f} $, nichts erzeugt.")

    failed, small = [], []
    for s in todo:
        model, body = request_body(s, [refs[r] for r in s.get("mascot_refs", [])])
        try:
            url = generate(model, body)
            req = urllib.request.Request(url, headers={"User-Agent": st.USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as r:
                src = fit_1080(r.read(), video / s["image"])
            log_cost(video, f"{s['id']} {model}", price[model])
            if src[0] < SIZE[0]:
                small.append(f"{s['id']} ({src[0]}×{src[1]})")
            print(f"{s['id']} ok ({src[0]}×{src[1]})")
        except Exception as e:  # noqa: BLE001
            failed.append(s["id"])
            print(f"{s['id']} FEHLER: {e}")

    if small:
        print(f"Hochskaliert, im Video auf Schärfe prüfen: {', '.join(small)}")
    complete = all((video / s["image"]).exists() for s in shots)
    no_clip = [s["id"] for s in clips if not (video / (s.get("clip") or f"assets/{s['id']}.mp4")).exists()]
    if complete and no_clip:
        print(f"Bilder da, es fehlen noch Clips: {', '.join(no_clip)} (python scripts/muse_video.py {args.video})")
        complete = False
    if failed:
        print(f"Fehlgeschlagen: {', '.join(failed)}. Nochmal starten, vorhandene Bilder bleiben.")
    if complete and not failed:
        status_file.write_text("bebildert\n", encoding="utf-8")
        print("Alle Bilder da. Status: bebildert. Jetzt jedes Bild nach channel/prompts.md prüfen.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
