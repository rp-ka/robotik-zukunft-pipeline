---
name: publish
description: Lädt ein fertig gerendertes Video privat und geplant auf YouTube hoch, mit KI-Hinweis, Kapiteln und Quellen. Nutzen, wenn ein Video den Status gerendert hat.
---

# Upload

## Voraussetzung

Status `gerendert`. Im Videoordner: `render.mp4`, `metadata.json`, Thumbnail. Einmalig: OAuth-Client (Desktop-App) als `secrets/client_secret.json`, `pip install -r requirements.txt`.

## Schritte

0. Erstes Mal: `python scripts/publish.py videos/NNN-slug --auth-only`. Der Browser öffnet sich, der Mensch wählt das Konto des Kanals Maschinenmorgen und bestätigt den Zugriff (App ist im Testmodus, Warnhinweis „nicht überprüft“ ist erwartbar). Das Skript prüft die Kanal-ID.

1. `metadata.json` prüfen: Titel höchstens 100 Zeichen, kein Clickbait, das das Video nicht einlöst. `publish_at` mit Zeitzone, Standard 17:00 Europe/Berlin am nächsten freien Termin laut `config/pipeline.yaml`.
2. `contains_synthetic_media` auf `true` setzen, sobald realistisch wirkende Personen, Orte oder Ereignisse vorkommen. Im Tusche-&-Neon-Stil ist es normalerweise `false`.
3. Probelauf: `python scripts/publish.py videos/NNN-slug --dry-run`. Die fertige Beschreibung ansehen: KI-Hinweis, Kapitel (ab 0:00, mindestens 3) und Quellen werden automatisch ergänzt, wenn sie fehlen.
4. Upload: `python scripts/publish.py videos/NNN-slug`. Das Video geht **immer privat** hoch, mit `publishAt`. Das Skript prüft vorher, dass der angemeldete Kanal die `channel_id` aus der Konfiguration hat. Es schreibt `youtube.json` und setzt den Status `hochgeladen`.
5. Dem Menschen den Studio-Link aus `youtube.json` schicken, zusammen mit `next_video` aus `metadata.json`: Endscreen in YouTube Studio auf dieses Video setzen und das Video in die passende Playlist legen (die YouTube Data API legt keine Endscreens an). Ziel: Zuschauer schauen weiter (`channel/growth.md`, Regel 6). Freigabe 3 (Status `freigegeben`) setzt nur der Mensch.

## Regeln

- Nie `privacyStatus: public` direkt setzen. Veröffentlicht wird nur über die Planung.
- Ein Upload pro Video. Gibt es `youtube.json` schon, nicht erneut hochladen.
- Laut aktueller API-Doku (Dezember 2026) sind Uploads aus nicht geprüften API-Projekten nicht mehr auf „privat“ beschränkt. Beim ersten echten Upload trotzdem prüfen, ob die Planung greift.

- Termin nachträglich setzen oder ändern: `python scripts/publish.py videos/NNN-slug --schedule 2026-12-22T17:00:00+01:00`.
- Untertitel aus `captions` in `metadata.json` werden mit hochgeladen.
