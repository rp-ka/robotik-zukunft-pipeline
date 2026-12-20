# F001 Muse-Drehbuch v2: Das Telefonat im Zug (mit Dialekt)

Stand 20.12.2026, RP-Entscheidung: alle 4 Clips mit Dialekt neu. Inhalt, Längen (12/10/10/8 s), Orte und Render wie `muse.md`.

- **Tim:** Berlinerisch, Zeilen in Lautschrift (ick, det, wat, janz, morjen, wa?). Stimmreferenz `cast/tim/voice.wav` (aus F001 v1 Clip 1) = @Audio1.
- **Berger:** Schwäbisch, Zeilen in Lautschrift (des, isch, bschtimmt, morga, gell?). Stimmreferenz `cast/berger/el_v3_schwaebisch.mp3` (ElevenLabs eleven_v3, Stimme Melanie) = @Audio2.
- Bildreferenzen in jedem Clip: @Image1 Tim master, @Image2 Tim sheet, @Image3 Berger master, @Image4 Berger sheet, @Image5 Ort, @Image6 Napf (Clip 3) bzw. letztes Bild des vorigen Clips (Clip 2 und 4).
- Untertitel im Render in gut lesbarer Schreibweise (Spalte „Untertitel“), nicht in Lautschrift.

| Clip | Figur | Gesprochen (Lautschrift im Prompt) | Untertitel |
| --- | --- | --- | --- |
| 1 | Tim | Janz ehrlich? Die Agentur morjen klingt wie 'ne Sekte, wa. | Ganz ehrlich? Die Agentur morgen klingt wie 'ne Sekte, wa. |
| 1 | Tim | Und die Chefin hat 'n Alpaka als Profilbild. Wer macht'n so wat? | Und die Chefin hat 'n Alpaka als Profilbild. Wer macht so was? |
| 1 | Berger | Intressant. | Interessant. |
| 2 | Tim | Sie machen Kreuzworträtsel, wa? Wat is'n Wort mit sieben Buchstaben für peinlich? | Sie machen Kreuzworträtsel, wa? Was ist ein Wort mit sieben Buchstaben für peinlich? |
| 2 | Berger | Des fällt Ihne morga bschtimmt ei, gell? | Das fällt Ihnen morgen bestimmt ein, gell? |
| 3 | Tim | Moin, ick bin der Tim, ick hab um zehn – | Moin, ich bin der Tim, ich hab um zehn – |
| 3 | Berger | Herr Okafor. Setzet Se sich na, gell. | Herr Okafor. Setzen Sie sich, gell. |
| 4 | Berger | Sieba Buchstaba. Blamage. Sie sin eig'schtellt. Ehrlichs Feedback isch selte. | Sieben Buchstaben. Blamage. Sie sind eingestellt. Ehrliches Feedback ist selten. |
| 4 | Tim | … Safe. | … Safe. |

Sprechweise (in jeden Prompt): Tim speaks with the voice from @Audio1, fast and loud, with a strong, clearly audible Berlin German dialect. Dr. Berger speaks with the voice and accent from @Audio2, calmly and precisely, with a strong, clearly audible Swabian German dialect. Both pronounce every line exactly as spelled. All dialogue is in German.

## Clip 1 (12 Sek.): Zugabteil

```text
Vertical 9:16 photorealistic sitcom scene, natural daylight through the train window, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Dr. Berger is exactly the woman from @Image3 and @Image4 (sleek chin-length silver bob, red cat-eye glasses on a thin beaded chain, black turtleneck, small silver alpaca brooch on the collar).
Location: the German regional train compartment from @Image5. They sit side by side. Berger does a crossword puzzle in a newspaper with a pen.
Action: Tim talks loudly on his phone, gesturing with his free hand. Berger stops writing and slowly lowers her pen, without looking at him.
Dialogue:
Tim (strong Berlin dialect, fast): "Janz ehrlich? Die Agentur morjen klingt wie 'ne Sekte, wa."
Tim: "Und die Chefin hat 'n Alpaka als Profilbild. Wer macht'n so wat?"
Berger (calm, flat, strong Swabian dialect): "Intressant."
VOICES
Camera: medium two-shot, slow push-in on Berger's face at her line.
Sound: train rumble. No music. No on-screen text, no subtitles, no logos.
```

## Clip 2 (10 Sek.): Zugabteil, weiter

```text
Vertical 9:16 photorealistic sitcom scene, natural daylight through the train window, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Dr. Berger is exactly the woman from @Image3 and @Image4 (sleek chin-length silver bob, red cat-eye glasses on a thin beaded chain, black turtleneck, small silver alpaca brooch on the collar).
Location: the German regional train compartment from @Image5. Continue directly from @Image6: same seats, same light, same outfits.
Action: Tim hangs up, turns to Berger with a cheeky grin and points at her crossword. Berger looks at him over her red glasses with one raised eyebrow, then smiles very slightly.
Dialogue:
Tim (strong Berlin dialect): "Sie machen Kreuzworträtsel, wa? Wat is'n Wort mit sieben Buchstaben für peinlich?"
Berger (calm, strong Swabian dialect): "Des fällt Ihne morga bschtimmt ei, gell?"
VOICES
Camera: over-the-shoulder on Berger, then a quick cut to Tim's confident grin.
Sound: train rumble. No music. No on-screen text, no subtitles, no logos.
```

## Clip 3 (10 Sek.): Konferenzraum, nächster Tag

```text
Vertical 9:16 photorealistic sitcom scene, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Dr. Berger is exactly the woman from @Image3 and @Image4 (sleek chin-length silver bob, red cat-eye glasses on a thin beaded chain, black turtleneck, small silver alpaca brooch on the collar).
Location: the modern German office meeting room from @Image5, glass wall, large wall screen showing a photo of a fluffy white alpaca. The small red enamel bowl from @Image6 stands on the table.
Action: Tim walks in confidently with a folder, says hello, then sees Berger sitting at the head of the table and freezes. His smile collapses.
Dialogue:
Tim (strong Berlin dialect, cheerful): "Moin, ick bin der Tim, ick hab um zehn –"
Berger (calm, strong Swabian dialect, not looking up): "Herr Okafor. Setzet Se sich na, gell."
VOICES
Camera: starts on Tim at the door, whip pan to Berger, slow push-in on Tim's shocked face.
Sound: quiet office room tone. No music. No on-screen text, no subtitles, no logos.
```

## Clip 4 (8 Sek.): Konferenzraum, Twist

```text
Vertical 9:16 photorealistic sitcom scene, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Dr. Berger is exactly the woman from @Image3 and @Image4 (sleek chin-length silver bob, red cat-eye glasses on a thin beaded chain, black turtleneck, small silver alpaca brooch on the collar).
Location: the modern German office meeting room from @Image5. Continue directly from @Image6.
Action: Berger slides a folded newspaper crossword across the table to Tim. Close-up of Tim's face reading it, eyes widening, flushed cheeks. Back to Berger, she takes off her red glasses and lets them hang on the chain, almost smiling.
Dialogue:
Berger (calm, strong Swabian dialect): "Sieba Buchstaba. Blamage. Sie sin eig'schtellt. Ehrlichs Feedback isch selte."
Tim (quiet, stunned, Berlin dialect): "... Safe."
VOICES
Camera: insert close-up of the newspaper (no readable letters), then close-up Tim, then Berger.
Sound: quiet room tone, a tiny pause before "Safe". No music. No on-screen text, no subtitles, no logos.
```
