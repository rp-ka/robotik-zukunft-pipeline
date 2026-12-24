"""G003: Dr. Berger neu gesprochen (ElevenLabs eleven_v4), drei Stimmen mit je zwei Aufnahmen, Satz für Satz geschnitten.
    python stimme.py --env C:/.../robotik-zukunft-pipeline/.env [--nur viktoria] [--dry-run]
Schreibt stimme/<name><take>/voll.mp3 und z0.wav bis z6.wav. Der Schlüssel kommt nur aus der .env und wird nie ausgegeben.
"""
import argparse, base64, csv, datetime, json, pathlib, subprocess, urllib.error, urllib.request
HERE = pathlib.Path(__file__).resolve().parent
MODEL, USD_PER_CHAR = "eleven_v4", 6 / 75_000
# Regie: (Anweisung, Text). Großbuchstaben tragen die Betonung.
HOCHDEUTSCH = [
    ("[exhales] [dry]", "So."),                                                      # Routine: nächster Falschparker
    ("[slowly, disapproving, unimpressed]", "Quer ... auf ZWEI Plätzen."),           # zählt es ihm vor
    ("[smug, with relish, voice falling at the end]", "Und KEIN Parkschein."),       # das ist für sie der eigentliche Skandal
    ("[completely calm, deadpan, almost friendly]", "Davon wird's auch nicht BILLIGER."),  # leise nach dem Brüllen, Pointe ganz am Ende
    ("[surprised, realizing, warm and soft]", "Ach sooo ..."),                       # echtes Mitgefühl, langes o
    ("[strict and brisk again]", "Und jetzt NOCH mal."),                             # Kippen zurück ins Amt
    ("[sly, amused, matter-of-fact]", "Sind ja immerhin ZWEI Plätze."),              # genießt es
]
SCHWAEBISCH = ["So.", "Quer ... auf ZWOI Plätz.", "Und KOIN Parkschein.", "Davon wird's au net BILLIGER.", "Ach sooo ...", "Und jetzt NO mal.", "Sind ja immerhin ZWOI Plätz."]
STIMMEN = {"viktoria": ("jhIIBq3by2TfwALvg97s", None), "kerstin": ("P2ygBICzuOljdRNfs7RT", None), "melanie": ("N31pnr41TU5TRfMiGOSR", SCHWAEBISCH)}


def key(env):
    for line in pathlib.Path(env).read_text(encoding="utf-8-sig").splitlines():
        k, _, v = line.strip().removeprefix("export ").partition("=")
        if k.strip() == "ELEVENLABS_API_KEY" and v.strip():
            return v.strip().strip("\"'")
    raise SystemExit("ELEVENLABS_API_KEY fehlt in der .env")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--env"); ap.add_argument("--nur", nargs="*"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(); zeichen = 0
    for name, (vid, dialekt) in STIMMEN.items():
        if a.nur and name not in a.nur:
            continue
        text, bereiche = "", []
        for i, (regie, satz) in enumerate(HOCHDEUTSCH):
            satz = dialekt[i] if dialekt else satz
            text += regie + " "; bereiche.append((len(text), len(text) + len(satz))); text += satz + "\n\n"
        text = text.rstrip()
        for take in (1, 2):
            d = HERE / "stimme" / f"{name}{take}"
            if (d / "voll.mp3").exists():
                print("vorhanden", d.name); continue
            zeichen += len(text)
            if a.dry_run:
                continue
            body = {"text": text, "model_id": MODEL, "language_code": "de", "voice_settings": {"stability": 0.3 if take == 1 else 0.5, "similarity_boost": 0.75}}
            req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",
                                         data=json.dumps(body).encode(), method="POST", headers={"xi-api-key": key(a.env), "Content-Type": "application/json"})
            try:
                r = json.loads(urllib.request.urlopen(req, timeout=300).read())
            except urllib.error.HTTPError as e:
                raise SystemExit(f"ElevenLabs HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None
            d.mkdir(parents=True, exist_ok=True); (d / "voll.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
            al = r["alignment"]; (d / "zeiten.json").write_text(json.dumps(al, ensure_ascii=False), encoding="utf-8")
            if len(al["characters"]) != len(text):
                print("Achtung: Zeitstempel passen nicht zum Text, bitte mit Whisper schneiden:", d.name); continue
            for i, (x, y) in enumerate(bereiche):
                s, e = max(0, al["character_start_times_seconds"][x] - 0.04), al["character_end_times_seconds"][y - 1] + 0.12
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(d / "voll.mp3"), "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-af",
                                "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                                "-ar", "48000", "-ac", "1", str(d / f"z{i}.wav")], check=True)
            print("ok", d.name)
    print(f"{zeichen} Zeichen, ca. {zeichen * USD_PER_CHAR:.2f} $ (im Abo)")
    if zeichen and not a.dry_run:
        with (HERE / "costs.csv").open("a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([datetime.date.today().isoformat(), "vertonung", f"{zeichen} Zeichen Berger {MODEL}", f"{zeichen * USD_PER_CHAR:.4f}"])


main()
