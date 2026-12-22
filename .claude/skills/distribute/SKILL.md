---
name: distribute
description: Verteilt die Shorts eines freigegebenen Videos auf YouTube Shorts, Instagram Reels und TikTok, jeweils mit eigener Beschreibung und KI-Hinweis. Nutzen, wenn ein Video den Status freigegeben hat.
---

# Verteilung

## Voraussetzung

Status `freigegeben` (Freigabe 3 gilt für alle Kanäle). Im Videoordner `shorts/shorts.json` und die Clips (9:16, ohne fremdes Wasserzeichen, Untertitel eingebrannt, Funke am Ende).

## Schritte

1. Probelauf: `python scripts/distribute.py videos/NNN-slug --dry-run`. Warnungen ernst nehmen: Länge (YouTube und Instagram höchstens 3 Minuten, TikTok-Prämien erst ab über 1 Minute) und Format 9:16.
2. Beschreibungen prüfen: Hook-Satz zuerst, höchstens 3 Hashtags auf YouTube (`#Shorts` immer dabei), 5 auf Instagram und TikTok, KI-Hinweis am Ende.
3. Verteilen: `python scripts/distribute.py videos/NNN-slug`.
   - YouTube: privat mit `publish_at` aus `shorts.json`.
   - Instagram: geht sofort live (die API kennt keine Planung). Deshalb erst am geplanten Tag aufrufen, mit `--platform instagram`. Die Datei wird direkt hochgeladen. Ohne Token (`python scripts/social_auth.py status`) entsteht nur das Paket zum Hochladen von Hand.
   - TikTok: Vor der App-Prüfung landet jedes Video als Entwurf im TikTok-Postfach; RP veröffentlicht es in der App mit einem Tipp. Nach der Prüfung `TIKTOK_DIRECT_POST=1`, dann geht es direkt öffentlich. Bei realistischen KI-Inhalten `contains_synthetic_media: true` setzen (wird als KI-Label übergeben).
4. Dem Menschen sagen, welche Pakete von Hand hochzuladen sind, mit Pfad.

## Kanal 2 (Fettnapf)

- Aufruf mit dem Ordner unter `channels/fettnapf/videos/`, z. B. `python scripts/distribute.py channels/fettnapf/videos/F001-zug-telefonat --dry-run`. `shorts.json` entfällt, Text und Datei kommen aus `metadata.json` (`social.caption` und `social.hashtags`, sonst aus der Beschreibung).
- **Dauerregel (RP, 22.12.2026: „ja ab sofort geht immer alles parallel online“):** Jeder Fettnapf-Short, dessen Video RP freigegeben hat, geht zum selben Termin auf YouTube, Instagram und TikTok online. Ohne Video-Freigabe wird nirgends gepostet oder geplant. Verschiebt sich der YouTube-Termin, müssen die geplanten Beiträge auf den anderen Plattformen mit umziehen.
- YouTube läuft dort über `publish.py`. `distribute.py` postet auf Instagram sofort, deshalb erst aufrufen, wenn der Short auf YouTube öffentlich ist. Vorab geplant wird im Browser.
- Eigene Konten: `python scripts/social_auth.py instagram --channel fettnapf` und `… tiktok --channel fettnapf`. Ohne diese Tokens entsteht nur das Paket, das Konto von Maschinenmorgen wird nie benutzt.
- Konten (Stand 22.12.2026): Instagram `@fettnapf.shorts`, TikTok `@maschinenmorgen` (Anzeigename nach dem 24.12.2026, Handle nach dem 16.01.2027 änderbar). Beide waren vorher Maschinenmorgen.
- Reels über etwa 40 Sekunden lehnt der Direkt-Upload von Instagram ab. Dann im Browser posten und das Ergebnis von Hand in `distribute/distribute.json` eintragen, sonst droht ein Doppelpost. TikTok ebenfalls im Browser. Das Upload-Werkzeug für Chrome nimmt höchstens rund 10 MB, dafür eine kleinere Fassung rendern.
- KI-Label ist Pflicht: Instagram bekommt `is_ai_generated`, TikTok `is_aigc` (nur beim Direktpost; beim Entwurf schaltet der Mensch es in der App ein).

## Regeln

- Shorts nur aus Passagen schneiden, die im Skript unter „Shorts" stehen (Situation → Wendung → Aha). Das Aha steht in den letzten Sekunden, nicht am Anfang.

- Nie ein Video mit dem Wasserzeichen einer anderen Plattform hochladen (Instagram drosselt das).
- Ein Clip pro Plattform nur einmal. `distribute/distribute.json` zeigt, was schon draußen ist.
- Kommentare und DMs beantwortet die Pipeline nicht.
