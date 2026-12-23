"""Zahlen aus YouTube abrufen: aktuelle Aufrufe, Wiedergabedauer, Zuschauerbindung, Zugriffsquellen.

Nur lesend. Eigenes Token mit reinem Lesezugriff, getrennt vom Upload-Token:
  secrets/youtube_stats_token.json            (Maschinenmorgen)
  secrets/youtube_stats_token_fettnapf.json   (Fettnapf)

Einmalige Einrichtung (macht der Mensch):
  1. „YouTube Analytics API“ im selben Google-Cloud-Projekt wie der OAuth-Client aktivieren:
     https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com
  2. python scripts/stats.py --channel fettnapf --auth-only
     Im Browser das Google-Konto und dann den richtigen Kanal wählen, Lesezugriff zulassen.
  Steht der OAuth-Zustimmungsbildschirm auf „Testing“, läuft die Anmeldung nach 7 Tagen ab.

Aufrufe:
  python scripts/stats.py --channel fettnapf                 # alle Videos mit youtube.json
  python scripts/stats.py --channel fettnapf F005            # nur dieses Video
  python scripts/stats.py --channel fettnapf F005 --json     # vollständig, mit Bindungskurve

Grenzen: Aufrufe, Likes und Kommentare sind aktuell. Alles unter „analytics“ kommt verzögert und
fehlt bei neuen Videos zunächst. „Weggewischt“ gibt es in der API nicht, nur in YouTube Studio.
"""
import argparse
import datetime
import json
import os
import sys

import publish

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
METRICS = ["views", "engagedViews", "averageViewDuration", "averageViewPercentage",
           "likes", "comments", "shares", "subscribersGained"]


def token_path():
    name = "youtube_stats_token_fettnapf.json" if publish.is_fettnapf() else "youtube_stats_token.json"
    return publish.ROOT / "secrets" / name


def clients(allow_login):
    """Liefert (Data API, Analytics API). Anmelden nur mit --auth-only, sonst klare Fehlermeldung."""
    try:
        from google.auth.exceptions import RefreshError
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        raise SystemExit("Bitte zuerst installieren: pip install -r requirements.txt") from None

    token = token_path()
    creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
    if creds and not creds.valid and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            creds = None  # abgelaufen oder widerrufen: neu anmelden
    if not creds or not creds.valid:
        if not allow_login:
            raise SystemExit("Kein gültiger Lesezugriff. Einmal mit --auth-only anmelden.")
        # Relativer Pfad aus .env gilt ab Repo-Ordner, egal von wo das Skript startet.
        secrets = publish.ROOT / os.environ.get("YOUTUBE_CLIENT_SECRETS", "secrets/client_secret.json")
        if not secrets.exists():
            raise SystemExit(f"OAuth-Client fehlt: {secrets} (siehe Kopf von publish.py).")
        creds = InstalledAppFlow.from_client_secrets_file(str(secrets), SCOPES).run_local_server(port=0)
    return creds, build("youtube", "v3", credentials=creds), build("youtubeAnalytics", "v2", credentials=creds)


def check_channel(yt):
    expected = publish.config_value("channel_id")
    mine = yt.channels().list(part="id,snippet", mine=True).execute().get("items", [])
    found = f"{mine[0]['snippet']['title']} ({mine[0]['id']})" if mine else "kein Kanal"
    if not mine or (expected and mine[0]["id"] != expected):
        raise SystemExit(f"Falscher Kanal angemeldet: {found}, erwartet {expected}. Neu anmelden mit --auth-only.")
    print(f"Angemeldet als Kanal {found}", file=sys.stderr)


def video_ids(names):
    """{Video-ID: Ordnername} aus den youtube.json des Kanals, gefiltert nach Anfang des Ordnernamens."""
    base = publish.ROOT / "channels" / "fettnapf" / "videos" if publish.is_fettnapf() else publish.ROOT / "videos"
    found = {json.loads(p.read_text(encoding="utf-8"))["video_id"]: p.parent.name
             for p in sorted(base.glob("*/youtube.json"))}
    if not names:
        return found
    chosen = {}
    for name in names:
        hits = {vid: folder for vid, folder in found.items() if vid == name or folder.startswith(name)}
        if not hits:
            raise SystemExit(f"Kein hochgeladenes Video zu „{name}“ gefunden.")
        chosen.update(hits)
    return chosen


def report(analytics, start, video_id, **query):
    """Eine Analytics-Abfrage als Liste von Dicts, leer solange noch keine Daten vorliegen."""
    result = analytics.reports().query(
        ids="channel==MINE", startDate=start, endDate=datetime.date.today().isoformat(),
        filters=f"video=={video_id}", **query).execute()
    names = [h["name"] for h in result.get("columnHeaders", [])]
    return [dict(zip(names, row)) for row in result.get("rows") or []]


def collect(yt, analytics, ids):
    items = {}
    wanted = list(ids)
    for i in range(0, len(wanted), 50):  # videos.list nimmt höchstens 50 IDs
        found = yt.videos().list(part="snippet,status,statistics", id=",".join(wanted[i:i + 50])).execute()
        items.update({item["id"]: item for item in found.get("items", [])})
    out = []
    for vid, folder in ids.items():
        item = items.get(vid)
        entry = {"ordner": folder, "video_id": vid}
        out.append(entry)
        if not item:
            entry["sichtbarkeit"] = "nicht gefunden"
            continue
        entry["sichtbarkeit"] = item["status"]["privacyStatus"]
        if entry["sichtbarkeit"] == "private":
            continue
        start = item["snippet"]["publishedAt"][:10]
        entry["veroeffentlicht"] = item["snippet"]["publishedAt"]
        entry["aktuell"] = {k: int(item["statistics"][k]) for k in ("viewCount", "likeCount", "commentCount")
                            if k in item["statistics"]}
        totals = report(analytics, start, vid, metrics=",".join(METRICS))
        # Ohne Daten liefert die API je nach Alter keine Zeile oder eine Zeile voller Nullen.
        entry["analytics"] = totals[0] if totals and totals[0].get("views") else None
        entry["quellen"] = report(analytics, start, vid, metrics="views,engagedViews",
                                  dimensions="insightTrafficSourceType", sort="-views")
        entry["bindung"] = report(analytics, start, vid, metrics="audienceWatchRatio",
                                  dimensions="elapsedVideoTimeRatio")
    return out


def show(entries):
    for e in entries:
        print(f"\n{e['ordner']}  https://youtu.be/{e['video_id']}  ({e['sichtbarkeit']})")
        if "aktuell" not in e:
            continue
        now = e["aktuell"]
        print(f"  Aktuell: {now.get('viewCount', '?')} Aufrufe, {now.get('likeCount', '?')} Likes, "
              f"{now.get('commentCount', '?')} Kommentare")
        a = e["analytics"]
        if not a:
            print("  Analytics: noch keine Daten")
            continue
        print(f"  Analytics: {a['views']} Aufrufe, davon {a['engagedViews']} Engaged Views; "
              f"Ø {a['averageViewDuration']} s = {a['averageViewPercentage']:.1f} %; "
              f"{a['shares']} geteilt, {a['subscribersGained']} neue Abos")
        if e["quellen"]:
            print("  Quellen: " + ", ".join(f"{q['insightTrafficSourceType']} {q['views']}" for q in e["quellen"]))
        if e["bindung"]:
            marks = [min(e["bindung"], key=lambda r: abs(r["elapsedVideoTimeRatio"] - m)) for m in (.1, .25, .5, .75, 1)]
            print("  Bindung: " + ", ".join(f"bei {r['elapsedVideoTimeRatio']:.0%} noch {r['audienceWatchRatio']:.0%}"
                                            for r in marks))


def main():
    ap = argparse.ArgumentParser(description="YouTube-Zahlen abrufen (nur lesend)")
    ap.add_argument("videos", nargs="*", help="Ordnername oder dessen Anfang (F005) oder Video-ID, sonst alle")
    ap.add_argument("--channel", choices=["maschinenmorgen", "fettnapf"], default="maschinenmorgen")
    ap.add_argument("--auth-only", action="store_true", help="nur anmelden, Kanal und Zugriff prüfen")
    ap.add_argument("--json", action="store_true", help="vollständige Daten als JSON ausgeben")
    args = ap.parse_args()
    publish.CHANNEL = args.channel
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows-Konsole
    publish.load_env()

    from googleapiclient.errors import HttpError
    creds, yt, analytics = clients(allow_login=args.auth_only)
    try:
        check_channel(yt)
        # Erst nach der Kanalprüfung speichern, damit nie ein Token des falschen Kanals liegen bleibt.
        token_path().parent.mkdir(parents=True, exist_ok=True)
        token_path().write_text(creds.to_json(), encoding="utf-8")
        if args.auth_only:
            today = datetime.date.today().isoformat()
            analytics.reports().query(ids="channel==MINE", startDate=today, endDate=today, metrics="views").execute()
            print("Lesezugriff steht.")
            return
        entries = collect(yt, analytics, video_ids(args.videos))
    except HttpError as err:
        if err.resp.status == 403 and "youtubeanalytics.googleapis.com" in str(err):
            raise SystemExit("YouTube Analytics API ist im Google-Cloud-Projekt nicht aktiviert: "
                             "https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com") from None
        raise
    if args.json:
        print(json.dumps(entries, ensure_ascii=False, indent=2))
    else:
        show(entries)


if __name__ == "__main__":
    main()
