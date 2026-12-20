---
name: real-clips
description: Erzeugt die realistischen Videoclips (Muse Video 2 über fal.ai) für Einstellungen mit kind real_clip. Nutzen, wenn ein Video den Status storyboard hat und das Storyboard real_clip-Einstellungen enthält, oder für einen einzelnen Testclip.
---

# Realistische Clips (Muse Video 2)

Realistische Szenen sind ein **Akzent**: 20 bis 30 Sekunden pro Langvideo, an Stellen, die später als Short taugen. Alles andere bleibt Tusche & Neon. Komplett realistische Videos sind zu teuer.

Kosten: offiziell 0,08 $ pro Sekunde (5 s = 0,40 $, 30 s = 2,40 $), nur 720p, Clips 4 bis 30 Sekunden. Bis 31.12.2026 gibt fal.ai 50 % Rabatt; das Skript rechnet trotzdem mit dem offiziellen Preis.

## Voraussetzung

- `FAL_KEY` in `.env` und Guthaben bei fal.ai (siehe Einrichtung unten).
- Status `storyboard`, jede `real_clip`-Einstellung hat einen `prompt`.

## Schritte

1. Kosten prüfen: `python scripts/muse_video.py videos/NNN-slug --dry-run`. Zeigt jeden Clip mit Länge und Art und die Summe.
2. **Vor dem ersten kostenpflichtigen Clip eines Videos RP fragen** und die Summe nennen. Erst nach Zustimmung weiter.
3. Erzeugen: `python scripts/muse_video.py videos/NNN-slug` (fragt nochmals nach; `--yes` nur, wenn RP schon zugestimmt hat). Das Skript prüft vorher `--budget` (Standard `max_usd_per_run` aus der Config) und `budget.stop_eur` über alle `costs.csv` des Monats. Jeder Clip landet in `costs.csv`.
4. Jeden Clip ansehen: Hände, Gesichter, Physik (Gegenstände, die durcheinander gleiten), Text oder Logos im Bild. Schlechte Clips mit `--redo 012` neu, vorher den Prompt schärfen. Höchstens 1 Neuversuch pro Clip, danach die Stelle als normales Bild (`scene`) umsetzen.
5. Danach `visuals` (falls noch Bilder fehlen). Status `bebildert` gibt es erst, wenn Bilder und Clips vollständig sind.

## Prompts

Englisch, eine Szene, eine Kamerabewegung. Aufbau:

`Realistic documentary footage, natural light, shallow depth of field. Scene: … Motion: … Camera: slow push-in / static tripod / handheld follow. No text, no logos, no watermark, no real people's faces in close-up.`

- Bewegung konkret beschreiben (was bewegt sich, wie schnell), nicht nur das Motiv.
- Keine echten Personen, keine Marken, keine Firmenlogos, keine nachgestellten echten Ereignisse.
- Optional `"first_frame": "assets/011.png"`: Clip startet aus einem Standbild (Bild→Video). Optional `"reference_images": [...]` (bis 20, im Prompt `@Image1`, `@Image2`) und `"reference_audio": [...]` (bis 5 Stimmproben, im Prompt `@Audio1`; fal.ai nutzt je die ersten 30 Sekunden). Einzelclip: `--reference bild.png --audio stimme.wav`.
- Optional `"clip_seconds"`, sonst die Länge der Einstellung, aufgerundet.

## Einzelner Testclip

```
python scripts/muse_video.py --prompt "Realistic documentary footage ... " --seconds 5 --dry-run
python scripts/muse_video.py --prompt "Realistic documentary footage ... " --seconds 5 --out tests/muse_test.mp4
```

Für Shorts direkt im Hochformat: `--aspect 9:16`. Kosten landen in `docs/costs-tests.csv` (oder `--costs videos/NNN-slug/costs.csv`).

## Kennzeichnung

Ein Video mit `real_clip` wird beim Upload automatisch mit `containsSyntheticMedia: true` hochgeladen (`scripts/publish.py`), Shorts mit einem realistischen Clip ebenso (`scripts/distribute.py`, auch das TikTok-KI-Label).

## Einrichtung: fal.ai-Key anlegen

1. Auf [fal.ai](https://fal.ai) anmelden (mit GitHub oder Google).
2. Unter **Billing** ([fal.ai/dashboard/billing](https://fal.ai/dashboard/billing)) Guthaben aufladen, z. B. 5 $. fal.ai arbeitet mit Prepaid-Guthaben.
3. Unter **Keys** ([fal.ai/dashboard/keys](https://fal.ai/dashboard/keys)) auf „Add key" klicken, einen Namen vergeben (z. B. `maschinenmorgen-pipeline`), Scope „API".
4. Den Key sofort kopieren (er wird nur einmal angezeigt) und in `.env` eintragen: `FAL_KEY=...`. Nicht in den Chat, nicht ins Repo.

## Regeln

- `--budget` nie erhöhen, ohne nachzufragen.
- Clips (`assets/*.mp4`) bleiben lokal, wie alle Assets.
