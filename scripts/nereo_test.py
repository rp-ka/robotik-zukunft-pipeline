"""Anbietervergleich: ein vorhandener fal.ai-Clip (Muse Video 2) wird bei Nereo nachgedreht.

Plan, Kosten und Bewertungsbogen: channels/fettnapf/tests/nereo/README.md
Vorlage ist F001 Clip 1 (v2, Zugabteil, 12 s): gleicher Prompt, gleiche Referenzbilder, gleiche Stimmproben.

    python scripts/nereo_test.py plan                  # zeigt Prompt, Referenzen, Kosten; kein Netz, kein Key
    python scripts/nereo_test.py estimate              # fragt Nereo nach dem aktuellen Preis, kostenlos
    python scripts/nereo_test.py run --take 1          # KOSTENPFLICHTIG, fragt vorher nach
    python scripts/nereo_test.py resume --take 1       # holt einen schon gestarteten Dreh ab, kostet nichts
    python scripts/nereo_test.py compare --take 1      # Vergleichsvideo und Standbilder, kein Netz

Key: NEREO_API_KEY in .env. Nereo erkennt doppelte Aufträge nicht, deshalb wird ein Auftrag nie
automatisch wiederholt: Die Auftragsnummer liegt in take<N>.json, ab da hilft nur noch resume.
"""
import argparse
import base64
import datetime
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402  (Budgetprüfung, Kostenliste, Bildverkleinerung)

BASE = "https://api.nereo.io/api/v1"
ENDPOINT = "meta/muse-video-2/reference-to-video"
USER_AGENT = "nereo-test/1.0"
USD_PER_SECOND = 0.0171      # Produktseite, Stand 22.12.2026, als Rabatt ohne Enddatum ausgewiesen
MAX_USD_PER_TAKE = 0.30      # darüber bricht run ab: Der Preis ist dann nicht mehr der geprüfte
UPLOAD_PAUSE = 1.1           # höchstens eine Upload-Adresse pro Sekunde
MIME = {".jpg": "image/jpeg", ".png": "image/png", ".mp3": "audio/mpeg", ".wav": "audio/wav"}

F001 = ROOT / "channels" / "fettnapf" / "videos" / "F001-zug-telefonat"
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = ROOT / "channels" / "fettnapf" / "tests" / "nereo"
COSTS = ROOT / "docs" / "costs-nereo.csv"   # docs/costs-*.csv zählt in der Monatsgrenze mit
FAL_CLIP = F001 / "clips" / "v2" / "clip1.mp4"
SECONDS = 12
IMAGES = [CAST / "tim/master.png", CAST / "tim/sheet.png", CAST / "berger/master.png",
          CAST / "berger/sheet.png", CAST / "orte/zugabteil.png"]
AUDIOS = [CAST / "tim/voice.wav", CAST / "berger/el_v3_schwaebisch.mp3"]


# ---------- Auftrag ----------

def clip_prompt():
    """Prompt von F001 Clip 1, genauso zusammengesetzt wie in make_clips_v2.py."""
    text = (F001 / "muse_v2.md").read_text(encoding="utf-8")
    block = re.findall(r"```text\n(.*?)```", text, re.S)[0]
    voices = re.search(r"Sprechweise \(in jeden Prompt\): (.*)", text).group(1).strip()
    return block.strip().replace("VOICES", "Voices: " + voices)


def build_body(image_urls, audio_urls):
    # Kein "resolution": Nereo liefert immer 720p und lehnt unbekannte Felder ab.
    return {"prompt": clip_prompt(), "reference_image_urls": image_urls, "reference_audio_urls": audio_urls,
            "aspect_ratio": "9:16", "duration": SECONDS}


# ---------- Nereo ----------

def nereo_key():
    mv.st.load_env()
    key = os.environ.get("NEREO_API_KEY", "").strip()
    if not key:
        raise SystemExit("Kein NEREO_API_KEY in .env. Anleitung: channels/fettnapf/tests/nereo/README.md")
    return key


def api(method, url, key, body=None, timeout=60):
    """Aufruf mit Key. Der Key geht nur an den Nereo-Host, nie an eine fremde Adresse aus einer Antwort."""
    url = urllib.parse.urljoin(BASE + "/", url)
    if urllib.parse.urlsplit(url)[:2] != urllib.parse.urlsplit(BASE)[:2]:
        raise RuntimeError(f"Unerwartete Adresse, Key nicht gesendet: {url}")
    return mv.st.http(method, url, {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                    "User-Agent": USER_AGENT}, body, timeout)


def estimate(key):
    """Aktueller Preis laut Nereo in $. Startet nichts; die Referenzen sind hier nur Platzhalter."""
    body = build_body([f"https://example.com/{i}.jpg" for i in range(len(IMAGES))],
                      [f"https://example.com/{i}.mp3" for i in range(len(AUDIOS))])
    res = api("POST", f"{BASE}/estimate/{ENDPOINT}", key, body)
    if str(res.get("currency", "")).lower() != "usd":
        raise RuntimeError(f"Unerwartete Preisantwort: {json.dumps(res)[:300]}")
    usd = float(res["cost"])
    if not (math.isfinite(usd) and usd > 0):
        raise RuntimeError(f"Unerwarteter Preis: {res['cost']}")
    return usd


def upload(key, path):
    """Datei zu Nereo laden, öffentliche Adresse zurückgeben. Bilder wie bei fal.ai auf 1280 px verkleinert."""
    if path.suffix == ".png":
        head, data = mv.data_uri(path).split(",", 1)
        raw, mime = base64.b64decode(data), head[len("data:"):].split(";")[0]
    else:
        raw, mime = path.read_bytes(), MIME[path.suffix]
    slot = api("POST", f"{BASE}/storage/upload", key, {"content_type": mime})
    req = urllib.request.Request(slot["upload_url"], data=raw, method="PUT",
                                 headers={"Content-Type": mime, "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=180):
        pass
    print(f"  hochgeladen: {path.relative_to(ROOT)} ({len(raw) // 1024} KB)", flush=True)
    return slot["public_url"]


def fetch(url, target):
    """Erst in eine Nebendatei, damit ein abgebrochener Download nicht als fertiger Clip gilt."""
    part = target.with_suffix(".part")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=300) as r:
        part.write_bytes(r.read())
    part.replace(target)


def files(take):
    return OUT / f"take{take}.mp4", OUT / f"take{take}.json"


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def collect(key, take):
    """Wartet auf einen gestarteten Auftrag und lädt den Clip herunter."""
    clip, note = files(take)
    job = json.loads(note.read_text(encoding="utf-8"))
    began, last = time.time(), None
    while True:
        try:
            res = api("GET", job["status_url"], key)
        except (urllib.error.URLError, TimeoutError) as e:
            res = {"status": f"Verbindung gestört ({e})"}
        state = res.get("status")
        if state != last:
            print(f"  {state}", flush=True)
            last = state
        if state in ("completed", "failed", "nsfw"):
            break
        if time.time() - began > mv.POLL_LIMIT:
            raise SystemExit(f"Nach {mv.POLL_LIMIT // 60} min nicht fertig. Später: resume --take {take}")
        time.sleep(mv.POLL_SECONDS)
    job["status"], job["finished_at"] = state, res.get("finished_at")
    if state != "completed":
        job["error"] = res.get("error")
        save(note, job)
        if not job.get("refund_logged"):
            mv.log_cost(COSTS, f"Nereo Take {take} erstattet laut Doku ({job['request_id']})", -job["usd"])
            job["refund_logged"] = True
            save(note, job)
        raise SystemExit(f"Dreh fehlgeschlagen: {json.dumps(res.get('error'), ensure_ascii=False)}. "
                         "Erstattung im Nereo-Konto prüfen.")
    save(note, job)
    fetch(res["outputs"][0]["url"], clip)
    print(f"Fertig: {clip.relative_to(ROOT)}")


# ---------- Befehle ----------

def cmd_plan(_args):
    missing = [p for p in IMAGES + AUDIOS if not p.exists()]
    print(clip_prompt())
    print("\nReferenzen:")
    for tag, paths in (("Image", IMAGES), ("Audio", AUDIOS)):
        for i, p in enumerate(paths, 1):
            print(f"  @{tag}{i}  {p.relative_to(ROOT)}{'  FEHLT' if p in missing else ''}")
    usd = SECONDS * USD_PER_SECOND
    print(f"\nPOST {BASE}/{ENDPOINT}  9:16, {SECONDS} s")
    print(f"Nereo: {usd:.4f} $ pro Dreh. fal.ai Listenpreis: {SECONDS * mv.usd_per_second():.2f} $.")
    print(f"fal.ai-Vorlage: {FAL_CLIP.relative_to(ROOT)}"
          f"{'' if FAL_CLIP.exists() else '  (liegt nur auf dem PC, für compare nötig)'}")
    if missing:
        raise SystemExit("Referenzen fehlen, der Dreh wäre nicht vergleichbar.")


def cmd_estimate(_args):
    usd = estimate(nereo_key())
    print(f"Nereo verlangt jetzt {usd:.4f} $ für {SECONDS} s ({usd / SECONDS:.4f} $/s, "
          f"geprüft am 22.12.2026: {USD_PER_SECOND} $/s).")


def cmd_run(args):
    clip, note = files(args.take)
    if clip.exists() or note.exists():
        raise SystemExit(f"Take {args.take} ist schon gestartet. Abholen: resume --take {args.take}, "
                         "neuer Dreh: andere Nummer.")
    cmd_plan(args)
    key = nereo_key()
    usd = estimate(key)
    print(f"\nAktueller Nereo-Preis: {usd:.4f} $")
    if usd > MAX_USD_PER_TAKE:
        raise SystemExit(f"Teurer als {MAX_USD_PER_TAKE:.2f} $ pro Dreh, nichts erzeugt. Preis neu bewerten.")
    confirm(usd, args.yes)
    OUT.mkdir(parents=True, exist_ok=True)
    urls = []
    for path in IMAGES + AUDIOS:
        urls.append(upload(key, path))
        time.sleep(UPLOAD_PAUSE)
    body = build_body(urls[:len(IMAGES)], urls[len(IMAGES):])
    # Vor dem Absenden notieren: Bricht die Verbindung ab, sperrt die Datei einen zweiten, doppelt bezahlten Auftrag.
    job = {"take": args.take, "endpoint": ENDPOINT, "seconds": SECONDS, "usd": usd, "status": "wird gesendet",
           "submitted_at": datetime.datetime.now().isoformat(timespec="seconds")}
    save(note, job)
    try:
        res = api("POST", f"{BASE}/{ENDPOINT}", key, body, timeout=120)
        job.update(request_id=res["request_id"], status_url=res["status_url"], status=res.get("status"))
    except Exception as e:
        raise SystemExit(f"Absenden unklar: {e}\nErst im Nereo-Konto unter Logs nachsehen, ob der Auftrag läuft. "
                         f"Nur wenn nicht: {note.relative_to(ROOT)} löschen und neu starten.") from None
    save(note, job)
    mv.log_cost(COSTS, f"Nereo {ENDPOINT} {SECONDS}s Take {args.take} ({job['request_id']})", usd)
    collect(key, args.take)


def confirm(usd, assume_yes):
    """Monatsgrenze wie bei fal.ai, danach Rückfrage."""
    spent = mv.usd_to_eur(mv.month_spend_usd())
    after, stop = spent + mv.usd_to_eur(usd), float(mv.config_value("stop_eur", 45))
    print(f"Monat bisher laut costs.csv: {spent:.2f} €, danach {after:.2f} € (Stopp bei {stop:.0f} €)")
    if after > stop:
        raise SystemExit("Würde budget.stop_eur überschreiten, nichts erzeugt. Bitte melden.")
    if assume_yes:
        return
    if not sys.stdin.isatty():
        raise SystemExit("Kostenpflichtig: zum Bestätigen mit --yes aufrufen.")
    if input("Kostenpflichtig erzeugen? [j/N] ").strip().lower() not in ("j", "ja", "y", "yes"):
        raise SystemExit("Abgebrochen, nichts erzeugt.")


def cmd_resume(args):
    clip, note = files(args.take)
    if clip.exists():
        raise SystemExit(f"Schon da: {clip.relative_to(ROOT)}")
    if not note.exists() or not json.loads(note.read_text(encoding="utf-8")).get("status_url"):
        raise SystemExit(f"Für Take {args.take} ist keine Auftragsnummer gespeichert. Im Nereo-Konto unter Logs nachsehen.")
    collect(nereo_key(), args.take)


# ---------- Vergleich ----------

def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate",
                          "-of", "json", str(path)], check=True, capture_output=True, text=True).stdout
    data = json.loads(out)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    return {"dauer": float(data["format"]["duration"]), "groesse": f"{video['width']}x{video['height']}",
            "fps": video["r_frame_rate"], "mbit": int(data["format"]["bit_rate"]) / 1e6,
            "ton": audio["codec_name"] if audio else "KEIN TON"}


def label(text, width, path):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (width, 64), "black")
    ImageDraw.Draw(im).text((width / 2, 32), text, fill="white", font=ImageFont.load_default(32), anchor="mm")
    im.save(path)


def cmd_compare(args):
    """Beide Clips nebeneinander, zweimal hintereinander: erst mit dem Ton von fal.ai, dann mit dem von Nereo."""
    left = pathlib.Path(args.fal) if args.fal else FAL_CLIP
    right = files(args.take)[0]
    for p in (left, right):
        if not p.exists():
            raise SystemExit(f"Fehlt: {p}")
    info = {"fal.ai": probe(left), "Nereo": probe(right)}
    for name, i in info.items():
        print(f"{name:<7} {i['groesse']}  {i['fps']} fps  {i['dauer']:.2f} s  {i['mbit']:.1f} Mbit/s  Ton: {i['ton']}")
    if any(i["ton"] == "KEIN TON" for i in info.values()):
        raise SystemExit("Ein Clip hat keinen Ton, damit ist der Vergleich schon entschieden.")
    secs = min(i["dauer"] for i in info.values())
    tmp = OUT / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    rounds = []
    for n, heard in enumerate(("fal.ai", "Nereo")):
        bars = []
        for name in ("fal.ai", "Nereo"):
            bars.append(tmp / f"label{n}_{name}.png")
            label(f"{name}{' (Ton)' if name == heard else ''}", 720, bars[-1])
        out = tmp / f"round{n}.mp4"
        side = "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:-1:-1,setsar=1,fps=24"
        ffmpeg("-i", left, "-i", right, "-i", bars[0], "-i", bars[1], "-filter_complex",
               f"[0:v]{side}[a];[1:v]{side}[b];[2:v][a]vstack[l];[3:v][b]vstack[r];[l][r]hstack[v]",
               "-map", "[v]", "-map", f"{n}:a", "-t", f"{secs:.3f}", "-c:v", "libx264", "-crf", "16",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out)
        rounds.append(out)
    listing = tmp / "rounds.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in rounds), encoding="utf-8")
    video = OUT / f"vergleich_take{args.take}.mp4"
    ffmpeg("-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", "-movflags", "+faststart", video)
    sheet = OUT / f"vergleich_take{args.take}.jpg"
    ffmpeg("-i", rounds[0], "-vf", f"fps=6/{secs:.3f},scale=720:-2,tile=3x2", "-frames:v", "1", "-q:v", "3", sheet)
    print(f"Vergleichsvideo: {video}\nStandbilder: {sheet}")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Muse Video 2: Nereo gegen fal.ai testen")
    sub = ap.add_subparsers(dest="cmd", required=True)
    commands = {"plan": cmd_plan, "estimate": cmd_estimate, "run": cmd_run, "resume": cmd_resume,
                "compare": cmd_compare}
    for name in commands:
        p = sub.add_parser(name)
        if name in ("run", "resume", "compare"):
            p.add_argument("--take", type=int, default=1, help="Nummer des Drehs (Standard 1)")
        if name == "run":
            p.add_argument("--yes", action="store_true", help="ohne Rückfrage, nur nach RPs Zustimmung")
        if name == "compare":
            p.add_argument("--fal", help="anderer Pfad zum fal.ai-Clip")
    args = ap.parse_args(argv)
    commands[args.cmd](args)


if __name__ == "__main__":
    main()
