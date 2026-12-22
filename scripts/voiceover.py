"""Vertonung eines Videos mit ElevenLabs (Stufe `vertont`).

Liest den gesprochenen Teil aus videos/NNN-slug/script.md (Hook bis Fazit),
entfernt Regieanweisungen und Quellenverweise und vertont Kapitel für Kapitel
über den Endpunkt /v1/text-to-speech/{voice_id}/with-timestamps.

Ergebnis im Videoordner:
  voice.mp3          komplette Sprachspur (nicht im Repo, siehe .gitignore)
  timestamps.json    Wörter und Kapitel mit Start-/Endzeit in Sekunden
  voice_text.md      genau der Text, der an ElevenLabs ging (zum Gegenlesen)

Aufrufe:
  python scripts/voiceover.py videos/001-roboterhaende --dry-run
  python scripts/voiceover.py videos/001-roboterhaende
  python scripts/voiceover.py videos/001-roboterhaende --test --voice-id ID --max-chars 400

--dry-run  zeigt Text, Zeichenzahl und Kosten, ruft nichts auf.
--test     erlaubt die Vertonung vor Freigabe 2, schreibt nach voice-test/
           und ändert den Status nicht.

Nur Python-Standardbibliothek. Keys kommen ausschließlich aus .env.
"""
import argparse
import base64
import csv
import datetime
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
USER_AGENT = "robotik-zukunft-pipeline/0.1"

# Starter-Plan: 6 $ für 75.000 Zeichen im Monat (config/pipeline.yaml).
USD_PER_CHAR = 6 / 75_000

SPOKEN_END = re.compile(r"^##\s+(Alternative Hooks|Titelvorschl|Thumbnail|Kapitelmarken|Faktencheck|Varianzcheck|Offene Punkte)", re.I)
PAUSE_TAG = '<break time="0.8s" />'


# ---------------------------------------------------------------- Hilfsfunktionen

def load_env():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line.startswith("export "):
                line = line[7:].strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                v = v.strip().strip('"').strip("'")
                if v:
                    os.environ.setdefault(k.strip(), v)


def clean_line(line):
    """Entfernt Quellenverweise [Q1] und Inline-Regieanweisungen [TEXT: ...]."""
    line = re.sub(r"\s*\[Q\d+\]", "", line)
    line = re.sub(r"\[(BILD|NEON|FUNKE|FUNKE-SZENE|TEXT|ZAHL|KAMERA|SFX|MUSIK)[^\]]*\]", "", line)
    line = line.replace("[PAUSE]", PAUSE_TAG)
    line = re.sub(r"\*\*|__|\*|_", "", line)          # Markdown-Betonung
    return re.sub(r"\s{2,}", " ", line).strip()


def parse_script(path):
    """Liefert [(Kapiteltitel, gesprochener Text), ...] von Hook bis Fazit."""
    chapters, title, buf, started = [], None, [], False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if SPOKEN_END.match(line):
            break
        if line.startswith("## "):
            if title is not None:
                chapters.append((title, buf))
            title, buf, started = line[3:].strip(), [], True
            continue
        if not started or not line or line.startswith("#") or line == "---":
            continue
        if re.fullmatch(r"\[[^\]]*\]", line):        # reine Regiezeile
            if line == "[PAUSE]":
                buf.append(PAUSE_TAG)
            continue
        text = clean_line(line)
        if text:
            buf.append(text)
    if title is not None:
        chapters.append((title, buf))
    out = []
    for t, parts in chapters:
        text = " ".join(parts).strip()
        text = re.sub(rf"^(?:{re.escape(PAUSE_TAG)}\s*)+", "", text)     # keine Pause am Anfang
        text = re.sub(rf"(?:\s*{re.escape(PAUSE_TAG)})+$", "", text)     # keine Pause am Ende
        if text:
            out.append((t, text))
    return out


def spoken_chars(text):
    return len(text.replace(PAUSE_TAG, ""))


def mp3_duration(data):
    """Dauer einer MP3 in Sekunden durch Zählen der MPEG-Frames (CBR und VBR)."""
    bitrates = {  # MPEG-1 Layer III, kbit/s
        1: 32, 2: 40, 3: 48, 4: 56, 5: 64, 6: 80, 7: 96, 8: 112,
        9: 128, 10: 160, 11: 192, 12: 224, 13: 256, 14: 320}
    rates = {0: 44100, 1: 48000, 2: 32000}
    i, seconds = 0, 0.0
    if data[:3] == b"ID3":
        size = (data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9]
        i = 10 + size
    while i + 4 <= len(data):
        if data[i] == 0xFF and (data[i + 1] & 0xE0) == 0xE0:
            version = (data[i + 1] >> 3) & 0x03
            layer = (data[i + 1] >> 1) & 0x03
            br = (data[i + 2] >> 4) & 0x0F
            sr = (data[i + 2] >> 2) & 0x03
            pad = (data[i + 2] >> 1) & 0x01
            if version == 3 and layer == 1 and br in bitrates and sr in rates:
                length = 144 * bitrates[br] * 1000 // rates[sr] + pad
                seconds += 1152 / rates[sr]
                i += length
                continue
        i += 1
    return seconds


def words_from_alignment(alignment, offset):
    """Gruppiert die Zeichen-Zeitstempel zu Wörtern."""
    words, cur, start, end = [], "", None, None
    chars = alignment.get("characters", [])
    starts = alignment.get("character_start_times_seconds", [])
    ends = alignment.get("character_end_times_seconds", [])
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"word": cur, "start": round(start + offset, 3), "end": round(end + offset, 3)})
            cur, start, end = "", None, None
            continue
        if start is None:
            start = s
        cur += ch
        end = e
    if cur:
        words.append({"word": cur, "start": round(start + offset, 3), "end": round(end + offset, 3)})
    # Reste von Break-Tags herausfiltern, falls die API sie mit ausrichtet
    return [w for w in words if not re.fullmatch(r'<break|time="[\d.]+s"|/>', w["word"])]


def tts(text, voice_id, model, prev_text, next_text):
    body = {"text": text, "model_id": model, "previous_text": prev_text or None, "next_text": next_text or None}
    req = urllib.request.Request(
        API.format(voice=voice_id),
        data=json.dumps(body).encode(),
        method="POST",
        headers={
            "xi-api-key": os.environ["ELEVENLABS_API_KEY"],
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise SystemExit(f"ElevenLabs HTTP {e.code}: {detail}") from None


def log_cost(video, usd, note):
    path = video / "costs.csv"
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["datum", "stufe", "posten", "kosten_usd"])
        w.writerow([datetime.date.today().isoformat(), "vertonung", note, f"{usd:.4f}"])


# ---------------------------------------------------------------- Hauptprogramm

def main():
    ap = argparse.ArgumentParser(description="Vertonung mit ElevenLabs")
    ap.add_argument("video", help="Videoordner, z. B. videos/001-roboterhaende")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--test", action="store_true", help="vor Freigabe 2 erlaubt, Ausgabe nach voice-test/")
    ap.add_argument("--voice-id", help="überschreibt ELEVENLABS_VOICE_ID")
    ap.add_argument("--model", default="eleven_multilingual_v2")
    ap.add_argument("--max-chars", type=int, help="nur die ersten N Zeichen vertonen (Test)")
    args = ap.parse_args()

    video = (ROOT / args.video).resolve() if not pathlib.Path(args.video).is_absolute() else pathlib.Path(args.video)
    script = video / "script.md"
    status = (video / "status").read_text(encoding="utf-8").strip() if (video / "status").exists() else ""
    chapters = parse_script(script)
    if not chapters:
        raise SystemExit(f"Kein gesprochener Text in {script} gefunden.")

    if args.max_chars:
        limited, used = [], 0
        for title, text in chapters:
            if used >= args.max_chars:
                break
            cut = text[: args.max_chars - used]
            if len(cut) < len(text):
                if ". " not in cut:
                    break
                cut = cut.rsplit(". ", 1)[0] + "."
            limited.append((title, cut))
            used += len(cut)
        chapters = limited

    total = sum(spoken_chars(t) for _, t in chapters)
    usd = total * USD_PER_CHAR
    print(f"{len(chapters)} Abschnitte, {total} Zeichen, ca. {usd:.3f} $ (Starter-Kontingent: {total / 75_000:.1%})")

    out_dir = video / "voice-test" if args.test else video
    if args.dry_run:
        for title, text in chapters:
            print(f"\n## {title}\n{text}")
        return

    if not args.test and status != "skript-freigegeben":
        raise SystemExit(f"Status ist '{status}', erwartet 'skript-freigegeben'. Für einen Probelauf --test nutzen.")

    load_env()
    voice_id = args.voice_id or os.environ.get("ELEVENLABS_VOICE_ID")
    if not os.environ.get("ELEVENLABS_API_KEY") or not voice_id:
        raise SystemExit("ELEVENLABS_API_KEY und ELEVENLABS_VOICE_ID (oder --voice-id) in .env eintragen.")

    out_dir.mkdir(parents=True, exist_ok=True)
    audio, words, marks, offset = bytearray(), [], [], 0.0
    for i, (title, text) in enumerate(chapters):
        prev_text = chapters[i - 1][1][-400:] if i > 0 else None
        next_text = chapters[i + 1][1][:400] if i + 1 < len(chapters) else None
        print(f"Vertone: {title} ({spoken_chars(text)} Zeichen)")
        res = tts(text, voice_id, args.model, prev_text, next_text)
        chunk = base64.b64decode(res["audio_base64"])
        duration = mp3_duration(chunk)
        marks.append({"title": title, "start": round(offset, 3), "end": round(offset + duration, 3)})
        words += words_from_alignment(res.get("alignment") or {}, offset)
        audio += chunk
        offset += duration

    suffix = "" if not args.test else f"-{voice_id[:8]}"
    (out_dir / f"voice{suffix}.mp3").write_bytes(bytes(audio))
    (out_dir / f"timestamps{suffix}.json").write_text(json.dumps({
        "voice_id": voice_id, "model": args.model, "duration": round(offset, 3),
        "chapters": marks, "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / f"voice_text{suffix}.md").write_text(
        "\n\n".join(f"## {t}\n{x}" for t, x in chapters), encoding="utf-8")
    log_cost(video, usd, f"{total} Zeichen, Stimme {voice_id}{' (Test)' if args.test else ''}")
    print(f"Fertig: {offset / 60:.1f} min Audio in {out_dir}")

    if not args.test:
        (video / "status").write_text("vertont\n", encoding="utf-8")
        print("Status: vertont")


if __name__ == "__main__":
    sys.exit(main())
