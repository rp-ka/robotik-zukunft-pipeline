# Clip-Prompts für Muse Video 2 (Kanal 2)

Stand: 20.12.2026. Jeder Short besteht aus 3 bis 4 Clips à 8 bis 15 Sekunden (`meta/muse-video-2/reference-to-video`, 9:16, 720p, 0,08 $ pro Sekunde). Prompts auf Englisch, Dialog auf Deutsch in Anführungszeichen mit Sprecher.

## Referenzen in jedem Clip (Reihenfolge fest)

| Platz | Inhalt |
| --- | --- |
| `@Image1`, `@Image2` | `master.png` und `sheet.png` der ersten Figur |
| `@Image3`, `@Image4` | `master.png` und `sheet.png` der zweiten Figur (falls im Clip) |
| `@Image5` | Ort aus `cast/orte/` |
| `@Image6` | roter Napf `cast/napf/napf.png` (nur in einem Clip pro Short) |
| `@Image7` | letztes Bild des vorigen Clips, damit Licht, Position und Kleidung anschließen |

## Prompt-Aufbau

```text
Vertical 9:16 photorealistic sitcom scene, natural light, handheld camera feel, realistic German everyday location.
Characters: {Name} is exactly the person from @Image1 and @Image2 (same face, hair, glasses, outfit). {Name 2} is exactly the person from @Image3 and @Image4.
Location: the place from @Image5.
Action: {was passiert, eine Handlung, 1–2 Kamerawechsel}.
Dialogue: {Name}: "{deutscher Satz}"
Camera: {z. B. medium shot, slow push-in on her face at the end}.
Sound: {Umgebungsgeräusch}. No music. No on-screen text, no subtitles, no logos.
```

## Regeln

- **Ein Clip, eine Situation.** Ortswechsel nur zwischen Clips.
- **Höchstens zwei Figuren** pro Clip, Markenzeichen im Prompt noch einmal nennen (z. B. „red cat-eye glasses on a beaded chain").
- **Dialog sparsam:** höchstens zwei kurze Sätze pro Clip. Die Erzählstimme kommt als Ton der Figur im Clip oder, falls Muse auf Deutsch schwach spricht, als ElevenLabs-Spur im Render. Das klärt der erste Testclip.
- **Keine Schrift aus dem Modell:** Untertitel, Hook-Text, Chatnachrichten und Mitmach-Frage setzt der Render.
- **Musik nicht von Muse:** Sie springt bei Clip-Übergängen. Musik kommt im Render aus der freien Bibliothek.
- **Mitmach-Moment:** entfällt bei 18 bis 25 Sekunden, die Frage steht im angepinnten Kommentar. Nur Specials wie F009 dürfen ein Standbild mit Frage haben.
- **Keine echten Personen, Marken, Logos** und nichts, was wie eine bekannte Person aussieht.

## Untertitel (Render)

Wortgenau, 2 bis 4 Wörter gleichzeitig, fette Schrift, weiß mit dunkler Kontur, **unteres Drittel** (62 bis 80 % der Bildhöhe), damit keine Gesichter verdeckt werden. Unter 82 % bleibt frei für Titel und Buttons der Shorts-App, links und rechts je 120 px. Ein Schlüsselwort pro Satz in Fettnapf-Rot `#E8412C`. Untertitel in normal lesbarem Deutsch, nie in Lautschrift.

- **Bewegte Titelkarte:** Hook-Text groß über der laufenden ersten Szene, ab dem ersten Bild für 2 bis 2,5 s, kein Standbild davor. Regeln: `bible.md`, Abschnitt „Bewegte Titelkarte“. (ersetzt die Karte vor dem Video vom 21.12.2026)
- **Namensschilder:** Beim ersten Auftritt jeder Figur ca. 2 s ein kleines Schild mit Name und Rolle („Tante Gabi“, „Cousin Jonas“), seitlich neben der Figur, nie auf dem Gesicht, nicht im Untertitelbereich. (RP, 21.12.2026)

## Kosten pro Short

| Posten | Annahme | Kosten |
| --- | --- | --- |
| Muse Video 2 | 40 Sek. × 0,08 $ × 1,3 (Wiederholungen) | ca. 4,16 $ ≈ 4,60 € brutto |
| bis 01.01.2027 (50 % Rabatt) | | ca. 2,08 $ ≈ 2,30 € brutto |
| Figuren und Orte | einmalig, 0,01 $ pro Bild | vernachlässigbar |
