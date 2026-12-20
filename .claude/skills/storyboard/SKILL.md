---
name: storyboard
description: Legt die Bildideen eines vertonten Videos auf die Zeitachse und schreibt für jede Einstellung einen englischen Bild-Prompt. Nutzen, wenn ein Video den Status vertont hat.
---

# Storyboard

## Voraussetzung

Status `vertont`, `timestamps.json` vorhanden. Pflichtlektüre: `channel/prompts.md` (Stil-Präfix, Ausschlussliste, Regeln) und `channel/mascot.md` (Posen, Design-Lock).

## Schritte

1. Entwurf bauen: `python scripts/storyboard.py videos/NNN-slug --max-shot 5` (ab Video 002; 001 lief mit 10). Das Skript legt jedes `[BILD]`, `[NEON]`, `[FUNKE]`, `[FUNKE-SZENE]`, `[TEXT]`, `[ZAHL]` und `[KAMERA]` auf die Wort-Zeitstempel, teilt Einstellungen über 5 Sekunden und schreibt `storyboard.json` und `storyboard.md`. Warnungen der Ausgabe notieren.
2. Für **jede** Einstellung in `storyboard.json` das Feld `prompt` füllen:
   - Aufbau: Stil-Präfix + `Scene: … Composition: …` + Ausschlussliste, wörtlich aus `channel/prompts.md`.
   - Einstellungen mit `description` setzen genau diese Bildidee um, `neon` sagt, was leuchtet.
   - Einstellungen mit `derived_from` (leere `description`) bekommen eine eigene Idee zu ihrem `spoken`-Text: Nahaufnahme, anderer Ausschnitt oder ein Detail aus dem Bild davor. Das Bild soll zeigen, was gerade gesagt wird, und optisch zur Einstellung `derived_from` passen (gleiche Objekte, gleiche Umgebung). Die Idee auf Deutsch in `description` eintragen.
   - Ein Hauptmotiv pro Bild, keine echten Personen, keine Marken, kein Text im Bild.
3. Funke (Maskottchen-Szenen bekommen `"mascot_refs": ["channel/mascot/master.png", "channel/mascot/turnaround.png"]`):
   - Hat eine Einstellung `funke` mit `pose: null`, eine Pose aus `channel/mascot/poses/` wählen, die zur `action` passt. Im Prompt Platz freihalten: `empty paper area in the lower right third for a small character`.
   - Passt keine Pose, weil Funke mit etwas aus der Szene umgeht (Ei, Tasse, Roboterhand), die Einstellung auf `"kind": "mascot_scene"` setzen. Dann beschreibt der Prompt Funke mit dem Text aus `channel/prompts.md` (Maskottchen), und `visuals` erzeugt das Bild mit den Referenzbildern. Höchstens 4 Maskottchen-Szenen pro Video (Kosten und Wiedererkennung).
4. Texteinblendungen (`texts`) nicht ins Bild schreiben, sie setzt der Render. Bei Einstellungen mit Text im Prompt Platz lassen (`empty paper on the left for text`).
5. Realistische Clips (`[REAL: …]` im Skript, `"kind": "real_clip"`): Prompt nach `.claude/skills/real-clips/SKILL.md` schreiben, kein Stil-Präfix. Zusammen höchstens 30 Sekunden pro Video, jeder Clip 4 bis 30 Sekunden. Statt eines Skript-Tags kann eine passende Einstellung auch hier auf `real_clip` gesetzt werden (dann `"image": null` und `"clip": "assets/NNN.mp4"`).
6. Abwechslung prüfen: Nicht zwei gleiche Bildausschnitte hintereinander, ungefähr jede dritte Einstellung eine Nahaufnahme.
7. Prüfen und abschließen: `python scripts/storyboard.py videos/NNN-slug --finish`. Das prüft, dass jeder Prompt da ist und den Stil enthält, und setzt den Status `storyboard`.
8. `storyboard.md` neu schreiben lassen ist nicht nötig, aber die Bildideen in einem Satz pro Kapitel im Chat zusammenfassen.

## Regeln

- `storyboard.json` nach dem Füllen nie mit `--force` überschreiben, sonst sind die Prompts weg. Ändert sich die Vertonung, Prompts vorher sichern und wieder einsetzen.
- Bildkosten laut Ausgabe gegen das Monatsbudget prüfen, bevor `visuals` startet.
