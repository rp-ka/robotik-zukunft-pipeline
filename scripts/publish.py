"""Upload eines fertigen Videos auf YouTube (Stufe `hochgeladen`).

Lädt videos/NNN-slug/render.mp4 immer als *privat* hoch, optional mit
geplanter Veröffentlichung (publishAt), setzt das Thumbnail und schreibt
youtube.json in den Videoordner. Freigabe 3 bleibt beim Menschen: Das Video
wird nur zum geplanten Zeitpunkt öffentlich, und bis dahin kann man es in
YouTube Studio ansehen, ändern oder die Planung entfernen.

Erwartet videos/NNN-slug/metadata.json, z. B.:
{
  "title": "Warum Roboterhände so schwer zu bauen sind",
  "description": "…",            # KI-Hinweis wird ergänzt, falls er fehlt
  "tags": ["Robotik", "Roboterhand"],
  "publish_at": "2026-12-20T17:00:00+01:00",   # optional
  "contains_synthetic_media": false,
  "thumbnail": "thumb_a.png",    # optional, relativ zum Videoordner
  "video": "render.mp4"          # optional, Standard render.mp4
}
Kapitelmarken (0:00 …) werden aus timestamps.json ergänzt, wenn die
Beschreibung noch keine enthält.

Einmalige Einrichtung:
  1. Google Cloud: OAuth-Client vom Typ „Desktop-App“ im Projekt
     robotik-zukunft-pipeline anlegen, JSON als secrets/client_secret.json
     speichern (Pfad über YOUTUBE_CLIENT_SECRETS änderbar).
  2. pip install -r requirements.txt
  3. Erster Lauf öffnet den Browser für die Anmeldung beim Kanal
     Maschinenmorgen. Das Token landet in secrets/youtube_token.json.

Aufrufe:
  python scripts/publish.py videos/001-roboterhaende --dry-run
  python scripts/publish.py videos/001-roboterhaende
  python scripts/publish.py videos/001-roboterhaende --test   # privat, ohne Planung, Status bleibt

Kanal 2 (Fettnapf): Videopfad unter channels/fettnapf/videos/ genügt, sonst --channel fettnapf.
Eigenes Token secrets/youtube_token_fettnapf.json, channel_id aus channels/fettnapf/pipeline.yaml,
Hinweistext aus channels/fettnapf/bible.md, Kategorie Comedy. Erstes Mal:
  python scripts/publish.py channels/fettnapf/videos/F001-zug-telefonat --auth-only
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
CATEGORY_SCIENCE_TECH = "28"
CATEGORY_COMEDY = "23"
AI_NOTE_START = "Dieses Video wurde mit KI-Unterstützung produziert"
FETTNAPF_NOTE_START = "mit KI erstellt"  # steht in beiden Hinweistexten der Fettnapf-Bibel

# Kanal 2 (Fettnapf): eigene Konfiguration, eigenes Token, eigener Hinweistext.
# Erkannt am Videopfad unter channels/fettnapf/ oder über --channel fettnapf.
CHANNEL = "maschinenmorgen"


def is_fettnapf():
    return CHANNEL == "fettnapf"


def config_path():
    if is_fettnapf():
        return ROOT / "channels" / "fettnapf" / "pipeline.yaml"
    return ROOT / "config" / "pipeline.yaml"


def token_path():
    name = "youtube_token_fettnapf.json" if is_fettnapf() else "youtube_token.json"
    return ROOT / "secrets" / name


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


def config_value(key):
    """Liest einen einfachen Wert aus der pipeline.yaml des Kanals (ohne PyYAML)."""
    text = config_path().read_text(encoding="utf-8")
    m = re.search(rf"^\s*{key}:\s*\"?([^\"#\n]+?)\"?\s*(#.*)?$", text, re.M)
    value = m.group(1).strip() if m else None
    return None if value in (None, "", "null", "~") else value


def ai_note():
    """Hinweistext aus der Kanal-Bibel (Zitatblock unter der jeweiligen Überschrift)."""
    if is_fettnapf():
        bible = (ROOT / "channels" / "fettnapf" / "bible.md").read_text(encoding="utf-8")
        m = re.search(r"Standardtext für jede Beschreibung.*?\n\s*\n>\s*(.+)", bible)
        if not m:
            raise SystemExit("Hinweistext in channels/fettnapf/bible.md nicht gefunden.")
        return m.group(1).strip()
    bible = (ROOT / "channel" / "bible.md").read_text(encoding="utf-8")
    m = re.search(r"Hinweis in jeder Videobeschreibung.*?\n\s*\n>\s*(.+)", bible)
    return m.group(1).strip() if m else AI_NOTE_START + "."


def fmt_time(seconds):
    seconds = int(seconds)
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def chapter_block(video):
    ts = video / "timestamps.json"
    if not ts.exists():
        return ""
    chapters = json.loads(ts.read_text(encoding="utf-8")).get("chapters", [])
    if len(chapters) < 3:                      # YouTube verlangt mindestens 3 Kapitel
        return ""
    lines = []
    for i, ch in enumerate(chapters):
        title = re.sub(r"^Kapitel \d+:\s*", "", ch["title"])
        lines.append(f"{fmt_time(0 if i == 0 else ch['start'])} {title}")
    return "Kapitel:\n" + "\n".join(lines)


def sources_block(video):
    """Quellenliste "Q1: Titel – URL" aus sources.md."""
    src = video / "sources.md"
    if not src.exists():
        return ""
    lines, text = [], src.read_text(encoding="utf-8")
    for m in re.finditer(r"^##\s+(Q\d+):\s*(.+)\n\[[^\]]*\]\((https?://[^)]+)\)", text, re.M):
        lines.append(f"{m.group(1)}: {m.group(2).strip()} – {m.group(3)}")
    return "Quellen:\n" + "\n".join(lines) if lines else ""


def has_real_clips(video):
    """True, wenn das Storyboard realistische Clips (Muse Video 2) enthält."""
    path = video / "storyboard.json"
    if not path.exists():
        return False
    shots = json.loads(path.read_text(encoding="utf-8")).get("shots", [])
    return any(s.get("kind") == "real_clip" for s in shots)


def build_body(video, meta, test):
    desc = meta.get("description", "").strip()
    if "0:00" not in desc:
        block = chapter_block(video)
        if block:
            desc = f"{desc}\n\n{block}".strip()
    if (FETTNAPF_NOTE_START if is_fettnapf() else AI_NOTE_START) not in desc:
        desc = f"{desc}\n\n{ai_note()}".strip()
    if "Quellen:" not in desc:
        block = sources_block(video)
        if block:
            desc = f"{desc}\n\n{block}"
    if len(meta["title"]) > 100:
        raise SystemExit("Titel ist länger als 100 Zeichen.")
    if len(desc.encode("utf-8")) > 5000:
        raise SystemExit("Beschreibung ist länger als 5000 Byte.")

    status = {
        "privacyStatus": "private",
        "selfDeclaredMadeForKids": bool(meta.get("made_for_kids", False)),
        # Realistische Clips im Video: immer als KI-Inhalt kennzeichnen (CLAUDE.md, Regel 5)
        "containsSyntheticMedia": bool(meta.get("contains_synthetic_media", False))
        or (not meta.get("is_short") and has_real_clips(video)),  # Shorts prüft distribute.py je Clip
        "embeddable": True,
        "license": "youtube",
    }
    publish_at = meta.get("publish_at")
    if publish_at and not test:
        when = datetime.datetime.fromisoformat(publish_at)
        if when.tzinfo is None:
            raise SystemExit("publish_at braucht eine Zeitzone, z. B. 2026-12-20T17:00:00+01:00")
        if when <= datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=30):
            raise SystemExit("publish_at muss mindestens 30 Minuten in der Zukunft liegen.")
        status["publishAt"] = when.astimezone(datetime.timezone.utc).isoformat().replace("+00:00", "Z")

    return {
        "snippet": {
            "title": meta["title"],
            "description": desc,
            "tags": meta.get("tags", []),
            "categoryId": meta.get("category_id", CATEGORY_COMEDY if is_fettnapf() else CATEGORY_SCIENCE_TECH),
            "defaultLanguage": "de",
            "defaultAudioLanguage": "de",
        },
        "status": status,
    }


def youtube_client():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        raise SystemExit("Bitte zuerst installieren: pip install -r requirements.txt") from None

    secrets = pathlib.Path(os.environ.get("YOUTUBE_CLIENT_SECRETS", ROOT / "secrets" / "client_secret.json"))
    token = token_path()
    creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not secrets.exists():
            raise SystemExit(f"OAuth-Client fehlt: {secrets} (siehe Kopf dieser Datei).")
        flow = InstalledAppFlow.from_client_secrets_file(str(secrets), SCOPES)
        creds = flow.run_local_server(port=0)
        token.parent.mkdir(parents=True, exist_ok=True)
        token.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def check_channel(yt):
    expected = config_value("channel_id")
    if is_fettnapf() and not expected:
        # Ohne feste ID könnte ein Upload im falschen Kanal landen: Kanal-ID nur anzeigen, nichts hochladen.
        mine = yt.channels().list(part="id,snippet", mine=True).execute().get("items", [])
        found = f"{mine[0]['snippet']['title']} ({mine[0]['id']})" if mine else "kein Kanal"
        raise SystemExit(f"channel_id fehlt in channels/fettnapf/pipeline.yaml. Angemeldet: {found}. "
                         "ID prüfen und eintragen, dann erneut starten.")
    mine = yt.channels().list(part="id,snippet", mine=True).execute().get("items", [])
    if not mine:
        raise SystemExit("Das angemeldete Konto hat keinen YouTube-Kanal.")
    if expected and mine[0]["id"] != expected:
        raise SystemExit(f"Falscher Kanal angemeldet: {mine[0]['snippet']['title']} ({mine[0]['id']}), "
                         f"erwartet {expected}. {token_path().relative_to(ROOT)} löschen und neu anmelden.")
    print(f"Angemeldet als Kanal {mine[0]['snippet']['title']} ({mine[0]['id']})")


def schedule(video, publish_at):
    """Planung nachträglich setzen: bleibt privat bis publish_at."""
    info_path = video / "youtube.json"
    if not info_path.exists():
        raise SystemExit("youtube.json fehlt: Video ist noch nicht hochgeladen.")
    info = json.loads(info_path.read_text(encoding="utf-8"))
    load_env()
    yt = youtube_client()
    check_channel(yt)
    current = yt.videos().list(part="status", id=info["video_id"]).execute()["items"][0]["status"]
    current.update({"privacyStatus": "private", "publishAt": publish_at})
    yt.videos().update(part="status", body={"id": info["video_id"], "status": current}).execute()
    info["publish_at"] = publish_at
    info_path.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Geplant für {publish_at}. Bis dahin privat, in YouTube Studio änderbar.")


def main():
    ap = argparse.ArgumentParser(description="Upload auf YouTube (immer privat)")
    ap.add_argument("video", help="Videoordner, z. B. videos/001-roboterhaende")
    ap.add_argument("--dry-run", action="store_true", help="nur Metadaten prüfen und anzeigen")
    ap.add_argument("--test", action="store_true", help="privat ohne Planung, Status bleibt unverändert")
    ap.add_argument("--auth-only", action="store_true", help="nur anmelden und den Kanal prüfen")
    ap.add_argument("--channel", choices=["maschinenmorgen", "fettnapf"],
                    help="Kanal; Standard: aus dem Videopfad erkannt (channels/fettnapf/ = fettnapf)")
    ap.add_argument("--schedule", metavar="ISO",
                    help="Termin eines schon hochgeladenen Videos setzen, z. B. 2026-12-22T17:00:00+01:00")
    args = ap.parse_args()
    global CHANNEL
    CHANNEL = args.channel or ("fettnapf" if "channels/fettnapf/" in pathlib.Path(args.video).as_posix() + "/"
                               or "channels\\fettnapf\\" in args.video else "maschinenmorgen")
    if args.auth_only:
        load_env()
        check_channel(youtube_client())
        return

    video = pathlib.Path(args.video)
    video = video if video.is_absolute() else (ROOT / video).resolve()
    status = (video / "status").read_text(encoding="utf-8").strip() if (video / "status").exists() else ""
    meta_path = video / "metadata.json"
    if not meta_path.exists():
        raise SystemExit(f"{meta_path} fehlt.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    body = build_body(video, meta, args.test)
    media = video / meta.get("video", "render.mp4")
    thumb = video / meta["thumbnail"] if meta.get("thumbnail") else None

    print(json.dumps(body, ensure_ascii=False, indent=2))
    print(f"Datei: {media} ({'vorhanden' if media.exists() else 'FEHLT'})")
    if thumb:
        print(f"Thumbnail: {thumb} ({'vorhanden' if thumb.exists() else 'FEHLT'})")
    if args.dry_run:
        return
    if args.schedule:
        return schedule(video, args.schedule)

    if not args.test and status != "gerendert":
        raise SystemExit(f"Status ist '{status}', erwartet 'gerendert'. Für einen Probelauf --test nutzen.")
    if (video / "youtube.json").exists() and not args.test:
        raise SystemExit("youtube.json existiert schon: Video wurde bereits hochgeladen.")
    if not media.exists():
        raise SystemExit(f"Videodatei fehlt: {media}")

    load_env()
    from googleapiclient.http import MediaFileUpload

    yt = youtube_client()
    check_channel(yt)

    request = yt.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(media), chunksize=8 * 1024 * 1024, resumable=True),
    )
    response = None
    while response is None:
        progress, response = request.next_chunk()
        if progress:
            print(f"Upload {progress.progress():.0%}")
    video_id = response["id"]
    print(f"Hochgeladen: https://youtu.be/{video_id} (privat)")

    if thumb and thumb.exists():
        yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(thumb))).execute()
        print("Thumbnail gesetzt.")
    captions = video / meta["captions"] if meta.get("captions") else None
    if captions and captions.exists():
        yt.captions().insert(
            part="snippet",
            body={"snippet": {"videoId": video_id, "language": "de", "name": "Deutsch", "isDraft": False}},
            media_body=MediaFileUpload(str(captions), mimetype="application/octet-stream"),
        ).execute()
        print("Untertitel hochgeladen.")

    result = {
        "video_id": video_id,
        "url": f"https://youtu.be/{video_id}",
        "studio": f"https://studio.youtube.com/video/{video_id}/edit",
        "uploaded_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "publish_at": body["status"].get("publishAt"),
        "test": args.test,
    }
    out = video / ("youtube-test.json" if args.test else "youtube.json")
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    if not args.test:
        (video / "status").write_text("hochgeladen\n", encoding="utf-8")
        print("Status: hochgeladen. Freigabe 3: Video in YouTube Studio ansehen.")


if __name__ == "__main__":
    sys.exit(main())
