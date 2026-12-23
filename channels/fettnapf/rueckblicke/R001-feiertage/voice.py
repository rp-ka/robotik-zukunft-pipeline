"""Sophies Erzählung für R001 vertonen (ElevenLabs eleven_v3, Bettina, mit Zeitstempeln).

    python voice.py --env C:/.../robotik-zukunft-pipeline/.env --out voice            # alle Blöcke, vorhandene werden übersprungen
    python voice.py --env ... --out voice --only n2 --force                           # einen Block neu sprechen
    python voice.py --dry-run                                                         # nur Zeichen und Kosten

Schreibt je Block <id>.mp3 und <id>.json (Zeichen-Zeitstempel). Der Schlüssel kommt nur aus der .env und wird nie ausgegeben.
Nur Standardbibliothek. blocks.json enthält Text (Lautschrift) und Untertitel (Hochdeutsch) Satz für Satz.
"""
import argparse, base64, csv, datetime, json, pathlib, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
VOICE, MODEL = "1kRkkTk6CySAmbtAq5Qe", "eleven_v3"
URL = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128"
USD_PER_CHAR = 6 / 75_000


def key(env):
    for line in pathlib.Path(env).read_text(encoding="utf-8-sig").splitlines():
        k, _, v = line.strip().removeprefix("export ").partition("=")
        if k.strip() == "ELEVENLABS_API_KEY" and v.strip():
            return v.strip().strip("\"'")
    raise SystemExit("ELEVENLABS_API_KEY fehlt in der .env")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env"); ap.add_argument("--out", default="voice"); ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    data = json.loads((HERE / "blocks.json").read_text(encoding="utf-8"))
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    todo = [b for b in data["blocks"] if (not a.only or b["id"] in a.only) and (a.force or not (out / f"{b['id']}.mp3").exists())]
    texts = {b["id"]: (b.get("tag", data["tag"]) + " " + " ".join(s[0] for s in b["saetze"])).strip() for b in todo}
    n = sum(map(len, texts.values()))
    print(f"{len(todo)} Blöcke, {n} Zeichen, ca. {n * USD_PER_CHAR:.2f} $ (im Abo)")
    if a.dry_run or not todo:
        return
    k = key(a.env)
    for b in todo:
        body = {"text": texts[b["id"]], "model_id": MODEL, "language_code": "de", "voice_settings": {"stability": 0.5}}
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": k, "Content-Type": "application/json"})
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=300).read())
        except urllib.error.HTTPError as e:
            raise SystemExit(f"ElevenLabs HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None
        (out / f"{b['id']}.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
        (out / f"{b['id']}.json").write_text(json.dumps({"text": texts[b["id"]], "alignment": r["alignment"]}, ensure_ascii=False), encoding="utf-8")
        print("ok", b["id"])
    log = out.parent / "costs.csv"; new = not log.exists()
    with log.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["datum", "stufe", "posten", "kosten_usd"])
        w.writerow([datetime.date.today().isoformat(), "vertonung", f"{n} Zeichen Sophie eleven_v3 ({' '.join(texts)})", f"{n * USD_PER_CHAR:.4f}"])


main()
