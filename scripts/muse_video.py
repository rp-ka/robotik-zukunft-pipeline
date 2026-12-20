"""Realistische Videoclips mit Muse Video 2 über fal.ai (Akzent im Langvideo, daraus Shorts).

Muse Video 2 ist teuer (offiziell 0,08 $ pro Sekunde, nur 720p, Clips 4 bis 30 s).
Deshalb nur als Akzent: 20 bis 30 Sekunden realistische Szenen pro Langvideo, siehe
config/pipeline.yaml (models.video). Alles andere bleibt im Stil Tusche & Neon.

Zwei Arten aufzurufen:

1. Storyboard: Einstellungen mit "kind": "real_clip" in storyboard.json bekommen assets/NNN.mp4.
     python scripts/muse_video.py videos/003-slug --dry-run        # nur Kosten
     python scripts/muse_video.py videos/003-slug                  # erzeugen (fragt vorher)
     python scripts/muse_video.py videos/003-slug --redo 012       # einen Clip neu
   Felder der Einstellung: "prompt" (englisch, Bewegung und Kamera beschreiben),
   optional "clip_seconds" (sonst Länge der Einstellung, aufgerundet, 4 bis 30),
   optional "first_frame" (Bild als erstes Einzelbild, z. B. "assets/011.png") oder
   "reference_images" (Liste, im Prompt als @Image1, @Image2 ansprechen) und/oder
   "reference_audio" (bis 5 Stimmproben, im Prompt als @Audio1, @Audio2, je höchstens 30 s genutzt).

2. Einzelclip, z. B. als Test:
     python scripts/muse_video.py --prompt "..." --seconds 5 --out tests/muse_test.mp4
     python scripts/muse_video.py --prompt "..." --seconds 5 --aspect 9:16 --out short.mp4
     python scripts/muse_video.py --prompt "..." --image assets/011.png --out clip.mp4
     python scripts/muse_video.py --prompt "... @Image1 ... @Audio1" --reference tim.png --audio tim.wav --out f.mp4

Vor jedem kostenpflichtigen Aufruf: Kosten zum offiziellen Preis schätzen, gegen --budget
(pro Lauf) und budget.stop_eur (Monat, über alle costs.csv) prüfen, dann nachfragen
(--yes überspringt die Frage). Jeder Clip landet in costs.csv. Nur Standardbibliothek.
Key: FAL_KEY in .env.
"""
import argparse
import base64
import csv
import datetime
import io
import json
import math
import mimetypes
import os
import pathlib
import re
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import style_test as st  # noqa: E402  (load_env, http, USER_AGENT)

QUEUE = "https://queue.fal.run"
MODEL = "meta/muse-video-2"
MODES = {"text": "text-to-video", "image": "image-to-video", "reference": "reference-to-video"}
ASPECTS = ("16:9", "9:16", "1:1", "4:3", "3:4", "21:9")
MIN_S, MAX_S = 4, 30
POLL_SECONDS = 5
POLL_LIMIT = 20 * 60  # Videos brauchen mehrere Minuten


# ---------- Konfiguration und Budget ----------

def config_value(key, default=None, path=ROOT / "config" / "pipeline.yaml"):
    """Einfacher Wert aus config/pipeline.yaml (ohne PyYAML), erster Treffer."""
    text = path.read_text(encoding="utf-8")
    m = re.search(rf"^\s*{key}:\s*\"?([^\"#\n]+?)\"?\s*(#.*)?$", text, re.M)
    return m.group(1).strip() if m else default


def usd_per_second():
    return float(config_value("usd_per_second", 0.08))


def promo_factor(today=None):
    """Rabatt laut config (z. B. 0.5 bis 31.12.2026), sonst 1. Nur zur Info, gerechnet wird offiziell."""
    until = config_value("promo_until")
    factor = float(config_value("promo_factor", 1.0))
    today = today or datetime.date.today()
    if until and today <= datetime.date.fromisoformat(until):
        return factor
    return 1.0


def clip_seconds(seconds):
    return min(MAX_S, max(MIN_S, math.ceil(seconds - 0.05)))


def usd_to_eur(usd):
    rate = float(config_value("usd_per_eur", 1.08))
    vat = float(config_value("vat", 0.19))
    return usd / rate * (1 + vat)


def month_spend_usd(month=None):
    """Summe aller costs.csv im Repo für den Monat (JJJJ-MM), letzte Spalte in $."""
    month = month or datetime.date.today().strftime("%Y-%m")
    total = 0.0
    paths = (list(ROOT.glob("videos/*/costs.csv")) + list(ROOT.glob("channels/*/videos/*/costs.csv"))
             + list(ROOT.glob("docs/costs-*.csv")))
    for path in paths:
        with path.open(encoding="utf-8") as f:
            rows = list(csv.reader(f))
        for row in rows[1:]:
            if row and row[0].startswith(month):
                try:
                    total += float(row[-1])
                except ValueError:
                    pass
    return total


def check_budget(usd, run_budget, assume_yes):
    """Bricht ab, wenn Lauf- oder Monatsgrenze überschritten wäre, und fragt sonst nach."""
    factor = promo_factor()
    print(f"Kosten zum offiziellen Preis: {usd:.2f} $ (ca. {usd_to_eur(usd):.2f} € inkl. MwSt.)")
    if factor < 1:
        print(f"  mit Aktionsrabatt bis {config_value('promo_until')}: ca. {usd * factor:.2f} $ "
              f"(ca. {usd_to_eur(usd * factor):.2f} €)")
    if usd > run_budget:
        raise SystemExit(f"Über dem Laufbudget von {run_budget:.2f} $ (--budget), nichts erzeugt.")
    spent = usd_to_eur(month_spend_usd())
    stop = float(config_value("stop_eur", 45))
    after = spent + usd_to_eur(usd)
    print(f"Monat bisher laut costs.csv: {spent:.2f} €, danach {after:.2f} € (Stopp bei {stop:.0f} €)")
    if after > stop:
        raise SystemExit("Würde budget.stop_eur überschreiten, nichts erzeugt. Bitte melden.")
    if not assume_yes:
        if not sys.stdin.isatty():
            raise SystemExit("Kostenpflichtig: zum Bestätigen mit --yes aufrufen.")
        if input("Kostenpflichtig erzeugen? [j/N] ").strip().lower() not in ("j", "ja", "y", "yes"):
            raise SystemExit("Abgebrochen, nichts erzeugt.")


def log_cost(costs_csv, item, usd):
    new = not costs_csv.exists()
    costs_csv.parent.mkdir(parents=True, exist_ok=True)
    with costs_csv.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["datum", "stufe", "posten", "usd"])
        w.writerow([datetime.date.today().isoformat(), "muse-video", item, f"{usd:.4f}"])


# ---------- fal.ai ----------

def fal_key():
    st.load_env()
    key = os.environ.get("FAL_KEY", "").strip()
    if not key:
        raise SystemExit("Kein FAL_KEY in .env. Anleitung: .claude/skills/real-clips/SKILL.md")
    return key


def headers(key):
    return {"Authorization": f"Key {key}", "Content-Type": "application/json"}


def data_uri(path, max_side=1280):
    """Bild als Data-URI (fal akzeptiert sie statt einer öffentlichen URL), verkleinert auf 720p-Maß."""
    try:
        from PIL import Image
        im = Image.open(path).convert("RGB")
        im.thumbnail((max_side, max_side))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=92)
        raw, mime = buf.getvalue(), "image/jpeg"
    except ImportError:
        raw, mime = path.read_bytes(), mimetypes.guess_type(path.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


def audio_uri(path):
    mime = mimetypes.guess_type(path.name)[0] or "audio/wav"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build_request(prompt, seconds, aspect="16:9", image=None, references=None, audios=None):
    """Endpunkt und Eingabe für Muse Video 2. image = Pfad zum ersten Einzelbild."""
    if not prompt or not prompt.strip():
        raise ValueError("Prompt fehlt")
    if aspect not in ASPECTS:
        raise ValueError(f"Seitenverhältnis {aspect} nicht erlaubt ({', '.join(ASPECTS)})")
    if not MIN_S <= seconds <= MAX_S:
        raise ValueError(f"Länge {seconds} s, erlaubt {MIN_S} bis {MAX_S}")
    body = {"prompt": prompt.strip(), "duration": int(seconds), "resolution": "720p", "aspect_ratio": aspect}
    if image and (references or audios):
        raise ValueError("Entweder erstes Einzelbild oder Referenzen, nicht beides")
    if image:
        body["image_url"] = data_uri(pathlib.Path(image))
        return f"{MODEL}/{MODES['image']}", body
    if references or audios:
        if len(references or []) > 20:
            raise ValueError("Höchstens 20 Referenzbilder")
        if len(audios or []) > 5:
            raise ValueError("Höchstens 5 Audio-Referenzen")
        if references:
            body["reference_image_urls"] = [data_uri(pathlib.Path(r)) for r in references]
        if audios:
            body["reference_audio_urls"] = [audio_uri(pathlib.Path(a)) for a in audios]
        return f"{MODEL}/{MODES['reference']}", body
    return f"{MODEL}/{MODES['text']}", body


def generate(key, endpoint, body):
    """Über die Warteschlange schicken, abwarten, Video-URL zurückgeben."""
    sub = st.http("POST", f"{QUEUE}/{endpoint}", headers(key), body, timeout=120)
    rid = sub.get("request_id")
    status_url = sub.get("status_url") or f"{QUEUE}/{MODEL}/requests/{rid}/status"
    response_url = sub.get("response_url") or f"{QUEUE}/{MODEL}/requests/{rid}"
    print(f"  in der Warteschlange ({rid})", flush=True)
    waited, last = 0, None
    while waited < POLL_LIMIT:
        res = st.http("GET", status_url, headers(key))
        state = res.get("status")
        if state != last:
            print(f"  {state}", flush=True)
            last = state
        if state == "COMPLETED":
            if res.get("error"):
                raise RuntimeError(f"fal.ai: {res['error']}")
            break
        time.sleep(POLL_SECONDS)
        waited += POLL_SECONDS
    else:
        raise TimeoutError(f"Nach {POLL_LIMIT // 60} min nicht fertig: {status_url}")
    out = st.http("GET", response_url, headers(key), timeout=120)
    video = out.get("video") or {}
    if not video.get("url"):
        raise RuntimeError(f"Keine Video-URL in der Antwort: {json.dumps(out)[:300]}")
    return video["url"], rid


def download(url, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": st.USER_AGENT})
    with urllib.request.urlopen(req, timeout=300) as r:
        target.write_bytes(r.read())


# ---------- Storyboard ----------

def clip_jobs(video, shots, only=None, redo=None):
    """Einstellungen vom Typ real_clip, die noch keinen Clip haben (oder neu sollen)."""
    jobs = []
    for s in shots:
        if s.get("kind") != "real_clip":
            continue
        if only is not None and s["id"] not in only:
            continue
        clip = s.get("clip") or f"assets/{s['id']}.mp4"
        if (video / clip).exists() and s["id"] not in (redo or set()):
            continue
        secs = int(s.get("clip_seconds") or clip_seconds(s["end"] - s["start"]))
        jobs.append((s, clip, secs))
    return jobs


def ids(values):
    out = set()
    for v in values or []:
        out |= {p.strip().zfill(3) for p in str(v).replace(" ", ",").split(",") if p.strip()}
    return out


def run_storyboard(args):
    video = pathlib.Path(args.video)
    video = video if video.is_absolute() else (ROOT / video).resolve()
    status = (video / "status").read_text(encoding="utf-8").strip() if (video / "status").exists() else ""
    if status not in ("storyboard", "bebildert"):
        raise SystemExit(f"Status ist '{status}', erwartet 'storyboard'.")
    data = json.loads((video / "storyboard.json").read_text(encoding="utf-8"))
    redo = ids(args.redo)
    only = (ids(args.only) | redo) if (args.only or redo) else None
    jobs = clip_jobs(video, data["shots"], only, redo)
    real_total = sum(s["end"] - s["start"] for s in data["shots"] if s.get("kind") == "real_clip")
    print(f"Realistische Einstellungen im Video: {real_total:.1f} s "
          f"(Ziel {config_value('real_seconds_per_longform', '[20, 30]')} s)")
    if not jobs:
        print("Keine Clips zu erzeugen.")
        return 0
    missing = [s["id"] for s, _, _ in jobs if not s.get("prompt")]
    if missing:
        raise SystemExit(f"Ohne Prompt: {', '.join(missing)}. Erst den Skill storyboard abschließen.")
    seconds = sum(secs for _, _, secs in jobs)
    usd = seconds * usd_per_second()
    for s, clip, secs in jobs:
        mode = ("Bild→Video" if s.get("first_frame") else
                "Referenz" if s.get("reference_images") or s.get("reference_audio") else "Text→Video")
        print(f"  {s['id']}  {secs:>2} s  {mode:<10} → {clip}")
    if args.dry_run:
        print(f"{len(jobs)} Clips, {seconds} s, {usd:.2f} $ zum offiziellen Preis.")
        return 0
    check_budget(usd, args.budget, args.yes)
    key = fal_key()
    failed = []
    for s, clip, secs in jobs:
        try:
            image = video / s["first_frame"] if s.get("first_frame") else None
            def where(r):
                return video / r if (video / r).exists() else ROOT / r
            refs = [where(r) for r in s.get("reference_images", [])]
            auds = [where(a) for a in s.get("reference_audio", [])]
            endpoint, body = build_request(s["prompt"], secs, args.aspect, image, refs or None, auds or None)
            url, rid = generate(key, endpoint, body)
            download(url, video / clip)
            log_cost(video / "costs.csv", f"{s['id']} {endpoint} {secs}s ({rid})", secs * usd_per_second())
            print(f"{s['id']} ok → {clip}")
        except Exception as e:  # noqa: BLE001
            failed.append(s["id"])
            print(f"{s['id']} FEHLER: {e}")
    if failed:
        print(f"Fehlgeschlagen: {', '.join(failed)}. Nochmal starten, fertige Clips bleiben.")
        return 1
    print("Clips fertig. Ansehen (Hände, Gesichter, Physik), dann visuals bzw. render.")
    return 0


def run_single(args):
    secs = args.seconds
    if not MIN_S <= secs <= MAX_S:
        raise SystemExit(f"--seconds muss zwischen {MIN_S} und {MAX_S} liegen.")
    out = pathlib.Path(args.out)
    out = out if out.is_absolute() else (ROOT / out)
    endpoint, body = build_request(args.prompt, secs, args.aspect, args.image, args.reference, args.audio)
    usd = secs * usd_per_second()
    print(f"{endpoint}: {secs} s, {args.aspect}, 720p → {out}")
    if args.dry_run:
        print(f"{usd:.2f} $ zum offiziellen Preis.")
        return 0
    check_budget(usd, args.budget, args.yes)
    key = fal_key()
    url, rid = generate(key, endpoint, body)
    download(url, out)
    costs = pathlib.Path(args.costs) if args.costs else ROOT / "docs" / "costs-tests.csv"
    log_cost(costs if costs.is_absolute() else ROOT / costs, f"{endpoint} {secs}s ({rid})", usd)
    print(f"Fertig: {out}")
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # Windows-Konsole (cp1252) kann „→“ nicht ausgeben
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Realistische Clips mit Muse Video 2 über fal.ai")
    ap.add_argument("video", nargs="?", help="Videoordner mit storyboard.json")
    ap.add_argument("--prompt", help="Einzelclip: englischer Prompt")
    ap.add_argument("--seconds", type=int, default=5, help="Einzelclip: Länge 4 bis 30 s (Standard 5)")
    ap.add_argument("--image", help="Einzelclip: Bild als erstes Einzelbild")
    ap.add_argument("--reference", nargs="+", help="Einzelclip: Referenzbilder (@Image1 …)")
    ap.add_argument("--audio", nargs="+", help="Einzelclip: Stimmproben als Audio-Referenz (@Audio1 …), bis 5")
    ap.add_argument("--out", default="tests/muse_test.mp4", help="Einzelclip: Zieldatei")
    ap.add_argument("--costs", help="Einzelclip: costs.csv für den Eintrag (Standard docs/costs-tests.csv)")
    ap.add_argument("--aspect", default="16:9", choices=ASPECTS)
    ap.add_argument("--only", nargs="+", help='nur diese Einstellungen, z. B. "012,018"')
    ap.add_argument("--redo", nargs="+", help="diese Clips neu erzeugen")
    ap.add_argument("--budget", type=float, default=float(config_value("max_usd_per_run", 3.0)),
                    help="Obergrenze in $ für diesen Lauf (offizieller Preis)")
    ap.add_argument("--dry-run", action="store_true", help="nur Kosten zeigen")
    ap.add_argument("--yes", action="store_true", help="ohne Rückfrage erzeugen (Budgetprüfung bleibt)")
    args = ap.parse_args(argv)
    if bool(args.video) == bool(args.prompt):
        ap.error("Entweder einen Videoordner oder --prompt angeben.")
    return run_storyboard(args) if args.video else run_single(args)


if __name__ == "__main__":
    sys.exit(main())
