# Bildstil und Prompt-Vorlagen

Alle Bilder werden über die Higgsfield-API erzeugt (`scripts/visuals.py`), fal.ai mit FLUX bleibt Ersatz. Prompts auf Englisch. Text im Bild wird nie vom Modell erzeugt, sondern im Render gesetzt.

## Modelle

| Zweck | Modell | Auflösung | Preis (Stand 17.12.2026) |
| --- | --- | --- | --- |
| Szenenbilder | Higgsfield Soul 2 (`higgsfield-ai/soul/v2/standard`), 16:9 | wird auf 1920×1080 gebracht | 0,004 $/Bild, liefert 1696×954 |
| Maskottchen-Szenen | Qwen Image 3 Edit über Higgsfield, mit Referenzbildern aus `channel/mascot/` | 16:9, 2K (2048×1152) | 0,075 $/Bild |
| Ersatz | FLUX 2 Flash / FLUX 2 Edit über fal.ai | 1920×1080 | 0,005 / 0,012 $/Megapixel |
| Thumbnails | FLUX 2 | 1280×720 | 0,012 $/Megapixel |

## Stil-Präfix (immer voranstellen)

```text
Hand-drawn black ink illustration with cross-hatching on warm cream off-white paper texture (not grey), loose expressive linework, no color except glowing neon cyan (#00E5FF) on all robotic and AI elements, high contrast, generous negative space, editorial illustration style, no text, no letters, no logos.
```

## Szenen-Teil

`Scene: {was zu sehen ist}. Composition: {Bildaufbau, z. B. "subject on the right third, empty paper on the left for text"}.`

Regeln für den Szenen-Teil:

- Genau ein Hauptmotiv pro Bild, eine Aktion.
- Neon nur auf Maschinenteilen nennen („glowing neon cyan sensors on the fingertips").
- Menschen ohne erkennbare echte Person: „an older woman", nie Namen.
- Keine Markennamen, keine Logos.

## Ausschlussliste (an jeden Prompt anhängen)

```text
Avoid: color other than neon cyan, grey or cold paper, scribbles or symbols on objects, photorealism, 3D render, gradients, text, watermark, logo, extra fingers on humans.
```

## Maskottchen „Funke"

Verbindlich ist `channel/mascot.md` (Design-Lock, Referenzbogen, Posen-Bibliothek, Prüfliste). Funke wird **nie nur aus Text** erzeugt: Entweder kommt er als fertige Pose aus `channel/mascot/poses/` in den Render, oder das Bild wird mit `channel/mascot/master.png` und der passenden Ansicht als Referenzbild erzeugt.

Beschreibung für Prompts (nur zusammen mit den Referenzbildern):

```text
the robot mascot exactly as in the reference images: a small cute robot with an old CRT television head with very rounded corners and a cross-hatched black ink frame, small round knobs on both sides, whole screen glowing neon cyan, two big round friendly eyes with white highlights and a small smile line on the screen, thin antenna on the top right with a neon cyan ball, short ribbed body, short arms with thick round mitten hands, short thick stubby legs with round feet, neon only on the screen and the antenna ball, drawn in the same black ink and cross-hatching style
```

Für Szenenbilder, in die Funke später per Render gesetzt wird, im Szenen-Teil Platz freihalten: `Composition: … empty paper area in the lower right third for a small character.` Dann keinen weiteren kleinen Roboter in die Szene schreiben.

## Thumbnails

- Papierhintergrund, ein Motiv in Tusche auf der rechten Hälfte, links Platz für Text.
- Ein einziges leuchtendes Detail.
- Maximal 3 Wörter, fette schwarze Schrift, das Schlüsselwort in Neon mit schwarzer Kontur (im Render gesetzt).
- Drei Varianten pro Video für YouTube „Test & Compare".
- Beispiel: `docs/style-samples/A_thumbnail.png`.

## Erst billig testen, dann final

Neue Prompts, neue Modelle und neue Bildideen werden zuerst mit wenigen Bildern im günstigsten Modus getestet (Stichprobe mit `--only`, kleinste Auflösung). Erst wenn die Stichprobe passt, läuft der ganze Satz. Bei Videomodellen gilt das genauso: Entwurf in 480p (etwa ein Viertel der Kosten), erst die freigegebene Fassung in 1080p oder hochskaliert.

## Qualitätsprüfung pro Bild

Ein Bild wird neu erzeugt, wenn: Farbe außer Neon-Cyan auftaucht, Text oder Buchstaben im Bild sind, Hände von Menschen fehlerhaft sind, das Neon auf menschlichen Dingen liegt oder der Stil sichtbar von den Beispielen abweicht. Höchstens 2 Neuversuche pro Bild, danach Szene vereinfachen.
