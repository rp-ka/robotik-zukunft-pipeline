---
name: render
description: Setzt Sprachspur, Bilder, Funke-Posen und Texteinblendungen mit ffmpeg zum fertigen Video zusammen und schreibt Untertitel. Nutzen, wenn ein Video den Status bebildert hat.
---

# Render

## Voraussetzung

Status `bebildert`, `voice.mp3` und alle Bilder in `assets/` vorhanden, ffmpeg installiert (Windows: `winget install Gyan.FFmpeg`).

## Schritte

1. Billige Vorschau zuerst: `python scripts/render.py videos/NNN-slug --preview` (960×540, wenige Minuten). Für einzelne Stellen `--from 95 --to 140`.
2. Vorschau ansehen, mindestens: Anfang, eine Funke-Szene, jede Texteinblendung, das Ende. Prüfen: Bild passt zum Gesagten, Funke verdeckt nichts Wichtiges, Text ist lesbar und nicht über einem Bildmotiv.
3. Bildfehler, die kein neues Bild brauchen, in `storyboard.json` je Einstellung unter `render` lösen: `"crop": [links, oben, rechts, unten]` schneidet Ränder ab (Anteile, z. B. `[0.05, 0, 0, 0]`). Die Farbsperre entsättigt sowieso alles außer Neon-Cyan (gegen blaue Linien oder rosa Flecken); nur wenn sie stört, `"color_lock": false`.
4. Final: `python scripts/render.py videos/NNN-slug`. Ergebnis `render/video.mp4` und `render/captions.srt`, Status `gerendert`.
5. Dem Menschen sagen, wo das Video liegt. Freigabe 3 kommt erst nach Thumbnail und Metadaten.

## Regeln

- `render/` bleibt lokal (nicht im Repo).
- Keine Musik ohne geprüfte Lizenz. Wenn Musik dazukommt, nur aus der YouTube Audio Library.
