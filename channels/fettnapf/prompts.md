# Bildstil und Prompt-Vorlagen (Kanal 2)

Stand: 19.12.2026, Entwurf. Der endgültige Stil wird aus `style-samples/` gewählt; bis dahin gilt Variante A (Empfehlung).

## Grundprinzip: Bühne und Figuren getrennt

- **Hintergründe** (Räume, Orte) erzeugt Higgsfield Soul 2 im Hochformat 9:16, **ohne Menschen**. 0,004 $ pro Bild.
- **Figuren** kommen als freigestellte Posen aus `cast/` und werden im Render vor den Hintergrund gesetzt. Sie werden nie pro Video neu erzeugt. So bleiben Gesichter über alle Videos gleich, und ein Short kostet fast nur die Hintergründe.
- **Text** (Untertitel, Hook, Chatnachrichten, Mitmach-Frage) setzt der Render, nie das Bildmodell.

## Stil-Präfix für Hintergründe (Variante A, Entwurf)

```text
Flat vector cartoon background illustration, bold clean dark outlines, simple shapes, soft muted pastel palette (cream, sage green, dusty blue, light peach), no characters, no people, empty stage for characters in the lower half, vertical 9:16 composition, cosy everyday German interior, no text, no letters, no logos.
```

## Szenen-Teil

`Scene: {Ort}. Details: {2–3 typische Gegenstände}. Composition: {Bodenlinie im unteren Drittel, Platz für zwei Figuren links und rechts}.`

- Ein Ort pro Bild. Wiederverwendbare Orte zuerst aus der Bibliothek `cast/backgrounds/` nehmen (Küche, Büro, Aufzug, Wohnzimmer mit Weihnachtsbaum, Zugabteil, Kantine), nur Neues erzeugen.
- Keine Marken, keine echten Orte, keine lesbaren Schilder.

## Ausschlussliste

```text
Avoid: people, faces, hands, text, letters, watermark, logo, photorealism, 3D render, harsh shadows, neon colors, red objects.
```

Rot ist für den Fettnapf-Moment reserviert und kommt nur aus dem Render.

## Farben

| Rolle | Farbe |
| --- | --- |
| Papier / Grund | `#F6EFE3` |
| Kontur | `#1E1E24` |
| Pastell 1–3 | `#B8CDB9` Salbei, `#A9C1D9` Taubenblau, `#F4C9A8` Pfirsich |
| **Fettnapf-Rot** | `#E8412C`: Wangen beim Fettnapf, roter Bildrand, Schlüsselwort im Untertitel, Napf |
| Twist-Moment | Bild für 0,5 Sek. invertiert oder in Taubenblau getaucht |

## Untertitel

- Wortgenau aus `timestamps.json`, 2 bis 4 Wörter gleichzeitig, fette runde Schrift, weiß mit dunkler Kontur.
- Position im oberen Drittel (unten liegen die Bedienelemente von TikTok und Reels). Sicherer Bereich: 120 px links und rechts, 300 px unten frei.
- Ein Schlüsselwort pro Satz in Fettnapf-Rot.

## Bewegung (Render)

Langsamer Zoom auf das Gesicht der Sprecherfigur, kurzes Wackeln bei Schreck, Einfrieren mit Abdunkeln beim Mitmach-Moment, Sprechblasen mit Pop-Effekt, Napf hüpft am Ende ins Bild. Bildwechsel alle 2 bis 3 Sekunden.
