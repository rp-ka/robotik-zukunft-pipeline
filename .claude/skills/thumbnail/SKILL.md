---
name: thumbnail
description: Legt Titel, Beschreibung, Tags und drei Thumbnail-Varianten in metadata.json fest und baut die Thumbnails. Nutzen nach dem Render, vor Freigabe 3.
---

# Thumbnail und Metadaten

## Voraussetzung

Status `gerendert` (oder parallel zum Render, sobald alle Bilder da sind). `script.md` enthält „Titelvorschläge“ und „Thumbnail-Text“.

## Schritte

1. `metadata.json` schreiben oder ergänzen:
   - `title`: stärkster Titelvorschlag aus dem Skript, höchstens 70 Zeichen sichtbar, verspricht nur, was das Video einlöst.
   - `description`: 2 bis 3 Sätze, erster Satz greift den Hook auf. Kapitel, KI-Hinweis und Quellen ergänzt `publish.py` selbst.
   - `tags`: 5 bis 8, deutsch.
   - `next_video`: Titel oder Videoordner des eigenen Videos, auf das Schlusssatz, Endscreen und Playlist zeigen (aus dem Skript, Schritt „Fremden-Test und Brücke“).
   - `video`: `render/video.mp4`, `captions`: `render/captions.srt`.
   - `thumbnails`: drei Varianten aus „Thumbnail-Text“ (je höchstens 3 Wörter). Für jede ein vorhandenes Bild aus `assets/` wählen, dessen Motiv rechts gut wirkt: ein klares Hauptmotiv, möglichst mit Funke oder dem leuchtenden Detail. `keyword` ist das Wort in Neon-Cyan.
2. Bauen: `python scripts/thumbnail.py videos/NNN-slug`.
3. `thumbnails/uebersicht.png` ansehen, vor allem die kleine Zeile (Handy-Größe): Ist der Text lesbar? Konkurriert das Motiv mit dem Text? Sonst anderes Bild, anderer `focus` oder kürzerer Text.
4. Das stärkste Thumbnail steht als `thumbnail` in `metadata.json` (wird bei YouTube gesetzt). Die anderen zwei lädt der Mensch in YouTube Studio für „Test & Compare“ dazu.

## Regeln

- Keine Gesichter echter Personen, keine Logos, keine Pfeile oder roten Kreise.
- Thumbnail und Titel ergänzen sich, sie wiederholen sich nicht.
- Ausgangspunkt ist die freigegebene Verpackung aus `brief.md` (Titel-Idee, Thumbnail-Idee). Abweichungen nur, wenn das Video das Versprechen anders einlöst, und dann im Bericht nennen.
- Fremden-Test: Titel und Thumbnail müssen ohne Kanalwissen neugierig machen. Funke allein ist kein Grund zu klicken.
