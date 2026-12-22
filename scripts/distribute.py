"""Verteilung der Shorts auf YouTube Shorts, Instagram Reels und TikTok (Stufe nach Freigabe 3).

Freigabe 3 gilt für alle Kanäle: Das Skript startet nur, wenn das Langvideo
den Status `freigegeben` hat (Ausnahme: --dry-run und --prepare-only).

Erwartet videos/NNN-slug/shorts/shorts.json, z. B.:
[
  {
    "id": "s1",
    "file": "s1.mp4",                     # 9:16, ohne Wasserzeichen, Untertitel eingebrannt
    "title": "Warum Roboter keine Tasse halten",
    "caption": "Saltos? Kein Problem. Eine Tasse Kaffee? Schwierig.",
    "hashtags": ["Robotik", "Roboter", "Technik"],
    "publish_at": "2026-12-21T17:00:00+01:00",
    "contains_synthetic_media": false
  }
]

Pro Plattform entsteht videos/NNN-slug/distribute/<plattform>/ mit Videodatei,
caption.txt und einem Eintrag in distribute.json (Status, IDs, Links).

Plattformen:
  youtube    Upload als Short über die YouTube Data API (privat + publishAt,
             wie scripts/publish.py).
  instagram  Reel über die Instagram API mit Instagram-Login. Die Datei wird
             direkt hochgeladen (resumable upload), eine öffentliche Adresse ist
             nicht nötig. Token: secrets/instagram_token.json (scripts/social_auth.py
             instagram) oder INSTAGRAM_ACCESS_TOKEN; es wird automatisch verlängert.
             Hinweis: Die API kennt keine Planung, das Reel geht beim Aufruf live.
  tiktok     Upload über die Content Posting API. Vor der App-Prüfung durch TikTok
             landet das Video als Entwurf im TikTok-Postfach (Benachrichtigung in
             der App, dort mit einem Tipp veröffentlichen). Nach der Prüfung mit
             TIKTOK_DIRECT_POST=1 direkt öffentlich. Token: secrets/tiktok_token.json
             (scripts/social_auth.py tiktok). Ohne Token bleibt es beim Paket.

Kanal 2 (Fettnapf): Der Videopfad unter channels/fettnapf/videos/ genügt. Dort ist das
Video selbst der Short, shorts.json entfällt: Datei, Titel und Text kommen aus metadata.json
(optional "social": {"caption": …, "hashtags": […]}). YouTube läuft dort über publish.py,
hier nur Instagram und TikTok, mit eigenen Tokens (social_auth.py … --channel fettnapf).
Verteilt wird ab Status `hochgeladen`, denn die Freigabe liegt dann schon vor.

Aufrufe:
  python scripts/distribute.py videos/001-roboterhaende --dry-run
  python scripts/distribute.py videos/001-roboterhaende --prepare-only
  python scripts/distribute.py videos/001-roboterhaende --platform instagram
  python scripts/distribute.py channels/fettnapf/videos/F001-zug-telefonat --platform instagram
"""
import argparse
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

PLATFORMS = ("youtube", "instagram", "tiktok")
LIMITS = {  # Sekunden; Stand Dezember 2026, siehe Plan-Dokument „Weitere Kanäle“
    "youtube": {"max": 180, "note": "Shorts höchstens 3 Minuten"},
    "instagram": {"max": 180, "note": "Reels über 3 Minuten werden Nicht-Followern nicht empfohlen"},
    "tiktok": {"max": 600, "min_rewards": 61, "note": "Creator Rewards nur für Videos über 1 Minute"},
}
IG_API_SAFE_SECONDS = 40  # Erfahrungswert: F001 (43,5 s) wurde am 22.12.2026 abgelehnt, andere melden dieselbe Grenze
CAPTION_MAX = {"youtube": 5000, "instagram": 2200, "tiktok": 4000}
HASHTAG_MAX = {"youtube": 3, "instagram": 5, "tiktok": 5}
AI_NOTE_SHORT = "Mit KI-Unterstützung produziert (Stimme, Illustrationen). Recherche und Abnahme durch einen Menschen."


# ---------------------------------------------------------------- Hilfen

def load_env():
    from publish import load_env as _load  # gleiche .env-Logik wie beim Langvideo
    _load()


def probe(path):
    """Dauer und Seitenverhältnis per ffprobe, falls installiert."""
    if not shutil.which("ffprobe"):
        return None
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=False)
    if out.returncode != 0:
        return None
    data = json.loads(out.stdout or "{}")
    stream = (data.get("streams") or [{}])[0]
    return {"duration": float(data.get("format", {}).get("duration", 0) or 0),
            "width": stream.get("width"), "height": stream.get("height")}


def is_fettnapf(video):
    return (ROOT / "channels" / "fettnapf") in video.parents


def fettnapf_shorts(video):
    """Baut den Short-Eintrag aus metadata.json (ein Fettnapf-Video = ein Short)."""
    meta_path = video / "metadata.json"
    if not meta_path.exists():
        raise SystemExit(f"{meta_path} fehlt.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    # Beschreibung = Textabsätze, Hashtag-Zeile, Hinweistext mit "mit KI erstellt"
    paragraphs = [p.strip() for p in meta["description"].split("\n\n") if p.strip()]
    notes = [p for p in paragraphs if "mit KI erstellt" in p]
    if not notes:
        raise SystemExit("Hinweistext („… mit KI erstellt.“) fehlt in der Beschreibung von metadata.json.")
    tag_lines = [p for p in paragraphs if all(w.startswith("#") for w in p.split())]
    hook = meta["title"].replace("#shorts", "").replace("#Shorts", "").strip()
    text = [p for p in paragraphs if p not in notes and p not in tag_lines]
    social = meta.get("social", {})
    tags = social.get("hashtags") or [w for line in tag_lines for w in line.split()]
    return [{
        "id": video.name.split("-")[0],
        "file": meta.get("video", "render.mp4"),
        "title": hook,
        "caption": social.get("caption") or "\n\n".join([hook] + text),
        "hashtags": [t for t in tags if t.lstrip("#").lower() != "shorts"],
        "ai_note": notes[0],
        "contains_synthetic_media": True,   # Kanal 2: immer realistische KI-Personen
    }]


def caption_for(platform, short):
    tags = [t.lstrip("#").replace(" ", "") for t in short.get("hashtags", [])]
    if platform == "youtube" and "Shorts" not in tags:
        tags = ["Shorts"] + tags
    tags = tags[: HASHTAG_MAX[platform]]
    parts = [short.get("caption", "").strip(), " ".join(f"#{t}" for t in tags),
             short.get("ai_note", AI_NOTE_SHORT)]
    text = "\n\n".join(p for p in parts if p)
    if len(text) > CAPTION_MAX[platform]:
        raise SystemExit(f"{short['id']}: Beschreibung für {platform} zu lang ({len(text)} Zeichen).")
    return text


def check_short(platform, short, info):
    warnings = []
    if info:
        lim = LIMITS[platform]
        if info["duration"] > lim["max"]:
            warnings.append(f"{info['duration']:.0f} s ist länger als {lim['max']} s ({lim['note']})")
        if platform == "instagram" and info["duration"] > IG_API_SAFE_SECONDS:
            warnings.append(f"{info['duration']:.0f} s: Der Direkt-Upload per API scheitert ab etwa "
                            f"{IG_API_SAFE_SECONDS} s (HTTP 400 ProcessingFailedError). Im Browser hochladen.")
        if platform == "tiktok" and info["duration"] < lim["min_rewards"]:
            warnings.append(f"{info['duration']:.0f} s: {lim['note']}")
        if info["width"] and info["height"] and abs(info["width"] / info["height"] - 9 / 16) > 0.02:
            warnings.append(f"Format {info['width']}×{info['height']} ist nicht 9:16")
    return warnings


def http_json(method, url, token, params=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == "POST" else None
    if method == "GET" and params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}", "User-Agent": "robotik-zukunft-pipeline/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:500]}") from None


def mark_real_clips(video, shorts):
    """Shorts, die einen realistischen Clip (Muse Video 2) enthalten, immer als KI-Inhalt kennzeichnen."""
    board = video / "storyboard.json"
    if not board.exists():
        return
    real = [(s["start"], s["end"]) for s in json.loads(board.read_text(encoding="utf-8"))["shots"]
            if s.get("kind") == "real_clip"]
    for short in shorts:
        a, b = short.get("start"), short.get("end")
        if a is None or b is None:
            continue
        if any(a < e and s < b for s, e in real) and not short.get("contains_synthetic_media"):
            short["contains_synthetic_media"] = True
            print(f"{short['id']}: enthält einen realistischen Clip, wird als KI-Inhalt gekennzeichnet.")


# ---------------------------------------------------------------- Plattformen

def upload_youtube(video, short, media, caption):
    import publish
    from googleapiclient.http import MediaFileUpload

    meta = {"title": short["title"][:100], "description": caption, "tags": short.get("hashtags", []),
            "publish_at": short.get("publish_at"),
            "contains_synthetic_media": short.get("contains_synthetic_media", False), "is_short": True}
    body = publish.build_body(video, meta, test=False)
    body["snippet"]["description"] = caption      # keine Kapitel/Quellenliste im Short
    yt = publish.youtube_client()
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(media), resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return {"id": resp["id"], "url": f"https://youtube.com/shorts/{resp['id']}",
            "publish_at": body["status"].get("publishAt")}


def _rupload(upload_uri, token, media, size):
    print(f"  Upload an {urllib.parse.urlparse(upload_uri).netloc}{urllib.parse.urlparse(upload_uri).path}")
    req = urllib.request.Request(upload_uri, data=media.read_bytes(), method="POST", headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size),
        "Content-Type": "application/octet-stream", "User-Agent": "robotik-zukunft-pipeline/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Instagram-Upload HTTP {e.code}: {e.read().decode(errors='replace')[:500]}") from None


def upload_instagram(short, media, caption):
    from social_auth import instagram_token
    auth = instagram_token()
    if not auth:
        return None  # → Paket zum Hochladen von Hand
    token, ig_id, host = auth
    version = os.environ.get("INSTAGRAM_GRAPH_VERSION", "v27.0")
    api = f"https://{host}/{version}"
    params = {"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true"}
    if short.get("contains_synthetic_media"):
        params["is_ai_generated"] = "true"   # Label „KI-Info“; ohne Label empfiehlt Instagram das Reel nicht
    container = http_json("POST", f"{api}/{ig_id}/media", token, params)
    cid = container["id"]
    size = media.stat().st_size
    upload_uri = container.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{version}/{cid}"
    _rupload(upload_uri, token, media, size)
    for _ in range(20):                    # Verarbeitung dauert meist unter 2 Minuten
        status = http_json("GET", f"{api}/{cid}", token, {"fields": "status_code,status"})
        if status.get("status_code") == "FINISHED":
            break
        if status.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram-Container {cid}: {status}")
        time.sleep(15)
    else:
        raise RuntimeError(f"Instagram-Container {cid} nach 5 Minuten nicht fertig.")
    published = http_json("POST", f"{api}/{ig_id}/media_publish", token, {"creation_id": cid})
    link = http_json("GET", f"{api}/{published['id']}", token, {"fields": "permalink"}).get("permalink")
    return {"id": published["id"], "container": cid, "url": link}


TT_API = "https://open.tiktokapis.com/v2"
TT_CHUNK = 10_000_000


def tt_json(url, token, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"TikTok HTTP {e.code}: {e.read().decode(errors='replace')[:500]}") from None
    if data.get("error", {}).get("code", "ok") != "ok":
        raise RuntimeError(f"TikTok: {data['error']}")
    return data.get("data", {})


def upload_tiktok(short, media, caption):
    from social_auth import tiktok_token
    token = tiktok_token()
    if not token:
        return None  # → Paket zum Hochladen von Hand
    size = media.stat().st_size
    # Dateien bis 64 MB in einem Stück, sonst 10-MB-Teile (letzter Teil nimmt den Rest auf)
    chunk = size if size <= 64_000_000 else TT_CHUNK
    count = max(1, size // chunk)
    source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": count}
    direct = os.environ.get("TIKTOK_DIRECT_POST") == "1"
    if direct:
        info = tt_json(f"{TT_API}/post/publish/creator_info/query/", token, {})
        privacy = "PUBLIC_TO_EVERYONE" if "PUBLIC_TO_EVERYONE" in info.get("privacy_level_options", []) \
            else info.get("privacy_level_options", ["SELF_ONLY"])[0]
        body = {"post_info": {"title": caption[:2200], "privacy_level": privacy,
                              "is_aigc": bool(short.get("contains_synthetic_media"))},
                "source_info": source}
        init = tt_json(f"{TT_API}/post/publish/video/init/", token, body)
    else:
        init = tt_json(f"{TT_API}/post/publish/inbox/video/init/", token, {"source_info": source})
    data = media.read_bytes()
    for i in range(count):
        start = i * chunk
        end = size if i == count - 1 else start + chunk
        req = urllib.request.Request(init["upload_url"], data=data[start:end], method="PUT", headers={
            "Content-Type": "video/mp4", "Content-Range": f"bytes {start}-{end - 1}/{size}"})
        try:
            urllib.request.urlopen(req, timeout=600).close()
        except urllib.error.HTTPError as e:
            if e.code not in (200, 201, 206):
                raise RuntimeError(f"TikTok-Upload HTTP {e.code}: {e.read().decode(errors='replace')[:300]}") from None
    status = {}
    for _ in range(20):
        status = tt_json(f"{TT_API}/post/publish/status/fetch/", token, {"publish_id": init["publish_id"]})
        if status.get("status") in ("PUBLISH_COMPLETE", "SEND_TO_USER_INBOX", "FAILED"):
            break
        time.sleep(10)
    if status.get("status") == "FAILED":
        raise RuntimeError(f"TikTok: {status.get('fail_reason')}")
    return {"publish_id": init["publish_id"], "tiktok_status": status.get("status"),
            "mode": "direkt" if direct else "entwurf"}


# ---------------------------------------------------------------- Hauptprogramm

def main():
    ap = argparse.ArgumentParser(description="Shorts auf YouTube, Instagram und TikTok verteilen")
    ap.add_argument("video", help="Videoordner, z. B. videos/001-roboterhaende")
    ap.add_argument("--platform", choices=PLATFORMS, action="append",
                    help="nur diese Plattform(en); Standard: alle")
    ap.add_argument("--dry-run", action="store_true", help="nur prüfen und anzeigen")
    ap.add_argument("--prepare-only", action="store_true", help="Pakete bauen, nichts hochladen")
    args = ap.parse_args()

    video = pathlib.Path(args.video)
    video = video if video.is_absolute() else (ROOT / video).resolve()
    fettnapf = is_fettnapf(video)
    import social_auth
    social_auth.set_channel("fettnapf" if fettnapf else "maschinenmorgen")
    if fettnapf:
        if "youtube" in (args.platform or []):
            raise SystemExit("Fettnapf geht über scripts/publish.py auf YouTube, hier nur Instagram und TikTok.")
        shorts = fettnapf_shorts(video)
        media_dir = video
    else:
        shorts_file = video / "shorts" / "shorts.json"
        if not shorts_file.exists():
            raise SystemExit(f"{shorts_file} fehlt.")
        shorts = json.loads(shorts_file.read_text(encoding="utf-8"))
        mark_real_clips(video, shorts)
        media_dir = video / "shorts"
    status = (video / "status").read_text(encoding="utf-8").strip() if (video / "status").exists() else ""
    platforms = args.platform or [p for p in PLATFORMS if not (fettnapf and p == "youtube")]
    uploading = not (args.dry_run or args.prepare_only)
    released = ("freigegeben", "verteilt") + (("hochgeladen",) if fettnapf else ())
    if uploading and status not in released:
        raise SystemExit(f"Status ist '{status}'. Verteilt wird erst nach Freigabe 3 (Status 'freigegeben').")

    log_path = video / "distribute" / "distribute.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {}
    if uploading:
        load_env()

    for short in shorts:
        media_src = media_dir / short["file"]
        info = probe(media_src) if media_src.exists() else None
        for platform in platforms:
            key = f"{short['id']}:{platform}"
            entry = log.get(key, {})
            caption = caption_for(platform, short)
            warnings = ([] if media_src.exists() else ["Videodatei fehlt"]) + check_short(platform, short, info)
            print(f"\n[{platform}] {short['id']}: {short['title']}")
            for w in warnings:
                print(f"  Warnung: {w}")
            if entry.get("status") in ("veröffentlicht", "Entwurf in TikTok"):
                print("  schon veröffentlicht, übersprungen")
                continue
            if args.dry_run:
                print("  " + caption.replace("\n", "\n  "))
                continue
            if not media_src.exists():
                raise SystemExit(f"Videodatei fehlt: {media_src}")

            out = video / "distribute" / platform
            out.mkdir(parents=True, exist_ok=True)
            media = out / media_src.name
            shutil.copy2(media_src, media)
            (out / f"{short['id']}_caption.txt").write_text(caption, encoding="utf-8")
            entry.update({"title": short["title"], "file": str(media.relative_to(video)),
                          "prepared_at": datetime.datetime.now(datetime.timezone.utc).isoformat()})

            if not uploading:
                entry["status"] = "vorbereitet"
            elif platform == "youtube":
                entry.update(upload_youtube(video, short, media, caption), status="geplant")
                print(f"  YouTube: {entry['url']} (privat, geplant)")
            elif platform == "instagram":
                result = upload_instagram(short, media, caption)
                if result:
                    entry.update(result, status="veröffentlicht")
                    print(f"  Instagram: veröffentlicht (Media-ID {result['id']})")
                else:
                    entry["status"] = "von Hand hochladen"
                    print(f"  Instagram: Paket in {out}, von Hand hochladen (kein Token, siehe social_auth.py)")
            else:
                result = upload_tiktok(short, media, caption)
                if result and result["mode"] == "direkt":
                    entry.update(result, status="veröffentlicht")
                    print(f"  TikTok: veröffentlicht ({result['tiktok_status']})")
                elif result:
                    entry.update(result, status="Entwurf in TikTok")
                    print("  TikTok: als Entwurf im TikTok-Postfach, in der App veröffentlichen.")
                    print(f"  Der Entwurf enthält keinen Text. Aus {out / (short['id'] + '_caption.txt')} einfügen"
                          + (" und „KI-generierter Inhalt“ einschalten." if short.get("contains_synthetic_media") else "."))
                else:
                    entry["status"] = "von Hand hochladen"
                    print(f"  TikTok: Paket in {out}, in der App hochladen (kein Token, siehe social_auth.py)")
            log[key] = entry

    if not args.dry_run:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nProtokoll: {log_path}")


if __name__ == "__main__":
    sys.exit(main())
