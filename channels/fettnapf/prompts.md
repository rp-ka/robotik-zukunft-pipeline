# Bildstil und Prompt-Vorlagen (Kanal 2)

Stand: 19.12.2026. Gewählt ist **Stil B „Comic Pop"** (Referenz: `style-samples/B_comic_pop.png`).

## Grundprinzip: Bühne und Figuren getrennt

- **Hintergründe** (Räume, Orte) erzeugt Higgsfield Soul 2 im Hochformat 9:16, **ohne Menschen**. 0,004 $ pro Bild.
- **Figuren** kommen als freigestellte Posen aus `cast/` und werden im Render vor den Hintergrund gesetzt. Sie werden nie pro Video neu erzeugt. So bleiben Gesichter über alle Videos gleich, und ein Short kostet fast nur die Hintergründe.
- **Text** (Untertitel, Hook, Chatnachrichten, Mitmach-Frage) setzt der Render, nie das Bildmodell.

## Stil-Präfix für Hintergründe (Stil B)

```text
Pop art comic book background illustration, thick bold black outlines, flat saturated primary colors (sunny yellow, sky blue, grass green, white), Ben-Day halftone dot shading on walls and large surfaces, simple graphic shapes, no characters, no people, empty stage for characters in the lower half, vertical 9:16 composition, everyday German interior, no text, no letters, no speech bubbles, no logos.
```

## Szenen-Teil

`Scene: {Ort}. Details: {2–3 typische Gegenstände}. Composition: {Bodenlinie im unteren Drittel, Platz für zwei Figuren links und rechts}.`

- Ein Ort pro Bild. Wiederverwendbare Orte zuerst aus der Bibliothek `cast/backgrounds/` nehmen (Küche, Büro, Aufzug, Wohnzimmer mit Weihnachtsbaum, Zugabteil, Kantine), nur Neues erzeugen.
- Keine Marken, keine echten Orte, keine lesbaren Schilder.
- Rasterpunkte nur auf Wänden und großen Flächen, nie auf dem Boden, damit die Figuren davor ruhig stehen.

## Ausschlussliste

```text
Avoid: people, faces, hands, text, letters, speech bubbles, watermark, logo, photorealism, 3D render, gradients, soft pastel colors, red or orange-red objects.
```

Rot ist für den Fettnapf-Moment reserviert und kommt nur aus dem Render.

## Farben

| Rolle | Farbe |
| --- | --- |
| Kontur und Rahmen | `#000000`, 12 px bei 1080×1920, Comic-Rahmen 16 px |
| Grundfarben | `#FFE45C` Gelb, `#5FB3F0` Himmelblau (Raster `#3D8FD6`), `#2FA36B` Grün, `#FFFFFF` Weiß |
| Haut, Kleidung | `#FFD7B0`, `#FF9F6B`, `#5EC4A8`, `#7E9CC4` |
| **Fettnapf-Rot** | `#E8412C`: Wangen, Schreck-Zacken, Bildrand, Schlüsselwort im Untertitel, Napf. Sonst nirgends. |
| Twist-Moment | Bild für 0,5 Sek. in Schwarz-Weiß mit groben Rasterpunkten, dann zurück |

## Untertitel

- Wortgenau aus `timestamps.json`, 2 bis 4 Wörter gleichzeitig, Comic-Schrift (Bangers, OFL-Lizenz), Großbuchstaben, weiß mit dicker schwarzer Kontur.
- Position im oberen Drittel (unten liegen die Bedienelemente von TikTok und Reels). Sicherer Bereich: 120 px links und rechts, 300 px unten frei.
- Ein Schlüsselwort pro Satz in Fettnapf-Rot.

## Bewegung (Render)

Langsamer Zoom auf das Gesicht der Sprecherfigur, kurzes Wackeln bei Schreck, Einfrieren mit Abdunkeln beim Mitmach-Moment, Sprechblasen mit Pop-Effekt, Napf hüpft am Ende ins Bild. Bildwechsel alle 2 bis 3 Sekunden.
