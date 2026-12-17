---
name: visuals
description: Erzeugt die Bilder zu einem fertigen Storyboard über die Higgsfield-API und prüft sie. Nutzen, wenn ein Video den Status storyboard hat.
---

# Bilder

## Voraussetzung

Status `storyboard`, jede Einstellung in `storyboard.json` hat einen `prompt`. In `.env`: `HF_API_KEY_ID` und `HF_API_KEY_SECRET` (Higgsfield), dort Guthaben.

## Schritte

1. Preise prüfen: `python scripts/visuals.py videos/NNN-slug --dry-run`. Passt die Summe nicht ins Monatsbudget, abbrechen und melden.
2. Stichprobe: `--only` mit drei Einstellungen, darunter eine Maskottchen-Szene, z. B. `--only "001,016,019"` (in PowerShell mit Anführungszeichen). Die Bilder ansehen: Stil wie `docs/style-samples/`, Funke wie `channel/mascot/master.png`, scharf genug in 1920×1080.
3. Alles erzeugen: `python scripts/visuals.py videos/NNN-slug`. Vorhandene Bilder bleiben, ein Neustart macht nur weiter. Am Ende Status `bebildert`.
4. Jedes Bild nach der Prüfliste in `channel/prompts.md` prüfen (keine Farbe außer Neon-Cyan, kein Text, keine kaputten Hände, Funke nach `channel/mascot.md`). Schlechte Bilder mit `--redo 007,012` neu erzeugen, vorher den Prompt in `storyboard.json` schärfen. Höchstens 2 Neuversuche pro Bild, danach die Szene vereinfachen.

## Regeln

- `--budget` (Standard 1,50 $) nie erhöhen, ohne nachzufragen.
- `assets/` bleibt lokal (nicht im Repo), wie `voice.mp3`.
