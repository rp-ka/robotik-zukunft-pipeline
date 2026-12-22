# F006 Kurzfassung: Der Joghurt-Dieb (22 s)

Stand 22.12.2026, Vergleich zur Langfassung `muse.md` (35 s). Aufbau nach RP: Hook 0–3 s, Aufbau 4–14 s, Pointe und Loop 15–20 s. Kein Standbild, keine Zwischenfrage.

- **Muse:** 6 + 5 + 7 + 4 = **22 s** → **1,76 $ Listenpreis**, mit Rabatt 0,88 $ (lang: 35 s, 2,80 $). Grenze 25 s inklusive Neudreh.
- **Gesamtlänge:** 22 s, ohne Vorspann.
- **Bewegte Titelkarte (bible.md, 22.12.2026):** kein Standbild davor, kein Standbild mit Frage, kein Endtext. Hook-Text liegt ab dem ersten Bild 2–2,5 s über Clip 1 (Zoom-Punch, nicht auf Gesichtern, nicht im Untertitelbereich, kein Namensschild gleichzeitig). Frage und Teilen-Einladung kommen in den angepinnten Kommentar.
- **Hook-Text (0–2,5 s, über Clip 1):** „Ich **überwache** meine Mitbewohnerin.“ (4 Wörter, „überwache“ in Napf-Rot, oben im Bild über dem Kühlschrank).
- **Startbild:** Tim mitten im Kleben, Panzertape zwischen den Zähnen, Webcam schon an der Kühlschranktür, Blick wie ein Detektiv. Ohne Ton in einer Sekunde klar. Namensschild „Tim“ erst ab 2,5 s.
- **Angepinnter Kommentar:** „Wer war bei euch schon mal der Joghurt-Dieb? Schick das deinem Mitbewohner, der nachts an den Kühlschrank geht.“
- **Loop:** Letztes Bild Sophie schließt den Kühlschrank → erstes Bild Tim reißt den Kühlschrank auf. Letzter gesprochener Satz „Vertrau mir.“ führt in Tims ersten Satz zurück.

**Änderung RP 22.12.2026:** Ohne Ton muss klar sein, dass die Aufnahme nachts ist und Tim schlafwandelt, und woher Jonas davon weiß. Lösung: Am nächsten Morgen will Tim Jonas stolz „den Dieb“ auf seinem Handy zeigen. Die Nachtaufnahme läuft als Handy-Video mitten in dieser Szene. Muse wird dafür nur einmal gedreht (Clip 3, 7 s); der Render schneidet die Nachtaufnahme hinein.

| Sek. | Clip | Figur | Gesprochen | Bild |
| --- | --- | --- | --- | --- |
| 0–6 | 1 (6 s) | Tim | Seit du hier wohnst, fehlt jeden Tag mein Joghurt. | Tim klebt eine Webcam mit Panzertape an den Kühlschrank. Startbild wie oben, Hook-Text darüber. |
| | | Sophie | (im Vorbeigehen) Mei, i mog gar koan Joghurt. | |
| 6–9 | 3, Teil 1 (3 s) | Tim | (am nächsten Morgen, hält Jonas stolz das Handy hin) Kiek ma. Der Dieb. | Einblendung oben: „Am nächsten Morgen“. |
| 9–14 | 2 (5 s) | – | (Schmatzen) | Die Aufnahme bildschirmfüllend im Look einer Handy-Kamera-App: grünliche Nachtsicht, REC-Punkt, oben „Kühlschrank-Cam“, unten groß „03:12 Uhr“ in Napf-Rot. Tim im Unterhemd, Augen zu, tappt mit vorgestreckten Armen an den Kühlschrank, isst den Joghurt mit den Fingern. Einblendung „Tim schläft.“ mit 💤 nach 1 s. |
| 14–18 | 3, Teil 2 (4 s) | Jonas | (über Tims Schulter, kaut) Krass. Du hast den Deckel abgeleckt. | Zurück in die Küche: Tim starrt bleich aufs Handy. |
| 18–22 | 4 (4 s) | Sophie | (stellt Joghurt mit Zettel rein, zwinkert in die Webcam) Vertrau mir. | Render-Zettel „Für heute Nacht. S.“ Kein Endtext; der zufallende Kühlschrank führt ins Startbild zurück. |

## Prompts (vollständig, so an Muse)

Referenzen je Clip in genau dieser Reihenfolge; @Audio nur für Figuren, die im Clip sprechen. Jede Figur ist in jedem Clip, in dem sie vorkommt, mit master + sheet dabei.

Sprechweise (in jeden Prompt): Tim speaks with the voice from his @Audio reference, fast, with a strong, clearly audible Berlin German dialect. Sophie speaks with the voice and accent from her @Audio reference, warm, with a clearly audible Bavarian German accent. Jonas speaks with the voice from his @Audio reference, standard German without any dialect, sleepy, drawn-out and mumbling, chewing. All pronounce every line exactly as spelled. All dialogue is in German. Fast pacing, no pauses between lines.

### Clip 1 (6 s): Küche, die Kamera

Referenzen: @Image1 Tim master, @Image2 Tim sheet, @Image3 Sophie master, @Image4 Sophie sheet, @Image5 WG-Küche, @Image6 Napf, @Image7 Webcam mit Panzertape. @Audio1 Tim, @Audio2 Sophie.

```text
Vertical 9:16 photorealistic sitcom scene, bright daylight in a small kitchen, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Sophie is exactly the woman from @Image3 and @Image4 (strikingly attractive, long glossy honey-blonde waves, off-the-shoulder cream knit top, cropped denim jacket covered in enamel pins worn open).
Location: the small German shared-flat kitchen from @Image5, old white fridge covered in magnets. The small red enamel bowl from @Image6 stands on the windowsill. Prop: the small cheap webcam from @Image7.
The clip opens with Tim already standing at the closed fridge, the webcam already pressed against the upper part of the fridge door, a roll of silver duct tape in his hand and one strip of tape between his teeth. He keeps taping the webcam to the fridge door, very serious, like a detective, and talks to Sophie without looking at her.
Sophie walks behind him from left to right with a coffee mug, does not stop, laughs and answers over her shoulder, then leaves the frame on the right.
Dialogue:
Tim (strong Berlin dialect, offended, fast): "Seit du hier wohnst, fehlt jeden Tag mein Joghurt."
Sophie (Bavarian accent, amused, walking past): "Mei, i mog gar koan Joghurt."
VOICES
Camera: static medium shot from the side of the fridge, Tim in the foreground on the right, Sophie passing in the background.
Sound: duct tape ripping, fridge hum. No music. No on-screen text, no subtitles, no logos.
```

### Clip 2 (5 s): Die Nachtaufnahme

Referenzen: @Image1 Tim master, @Image2 Tim sheet, @Image3 WG-Küche. Kein @Audio (keine Sprache).

```text
Vertical 9:16 footage from a cheap security camera that is taped to a fridge door at head height, looking out into a small kitchen at night. Static camera, slightly fisheye, the only light is the cold light from the open fridge.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, small silver hoop in his left ear), wearing a white sleeveless undershirt and grey boxer shorts.
Location: the same shared-flat kitchen from @Image3, dark, at night.
Tim is clearly sleepwalking: his eyes stay fully closed the whole time, both arms stretched forward, he shuffles slowly toward the camera. He opens the fridge door (the camera image swings slightly with the door), takes a strawberry yogurt cup, peels off the lid, scoops yogurt with two fingers into his mouth with a blissful sleepy smile, licks the lid clean, and turns away, still with closed eyes.
No dialogue. Only a contented smacking sound and the fridge hum.
No music. No on-screen text, no subtitles, no logos, no timestamps (all overlays come from the edit).
```

Render: grünlich-graue Nachtsicht, leichtes Rauschen, Rahmen einer Handy-Kamera-App, REC-Punkt, oben „Kühlschrank-Cam“, unten „03:12 Uhr“ in Napf-Rot, nach 1 s „Tim schläft. 💤“.

### Clip 3 (7 s): Am nächsten Morgen, Tims Handy

Referenzen: @Image1 Tim master, @Image2 Tim sheet, @Image3 Jonas master, @Image4 Jonas sheet, @Image5 WG-Küche. @Audio1 Tim, @Audio2 Jonas.

```text
Vertical 9:16 photorealistic sitcom scene, bright morning light in a small kitchen, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Jonas is exactly the young man from @Image3 and @Image4 (brown mullet under a dark green knitted beanie, thin wispy moustache, oversized grey hoodie), holding a bowl of cereal and a spoon, no phone.
Location: the shared-flat kitchen from @Image5, the webcam with silver duct tape visible on the fridge door in the background.
Tim and Jonas stand shoulder to shoulder at the kitchen counter from the very first frame, both facing the camera, Tim on the left, Jonas on the right. There is exactly one phone in the scene: Tim holds it in his right hand at chest height between the two of them, screen turned toward their faces and away from the camera, so the screen is never visible.
Beat 1 (first 3 seconds): Tim, proud and smug, taps the phone and says his line, looking at Jonas.
Beat 2 (seconds 3 to 5): both look down at the same screen in silence, Jonas chewing slowly; Tim's smug grin fades, his face drains to pale, his eyes go wide.
Beat 3 (last 2 seconds): Jonas, still looking at the screen and chewing, says his line flatly. Tim does not move.
Neither of them changes position during the clip.
Dialogue:
Tim (strong Berlin dialect, proud, fast): "Kiek ma. Der Dieb."
Jonas (sleepy, flat, chewing, no dialect, after the silence): "Krass. Du hast den Deckel abgeleckt."
VOICES
Camera: static medium two-shot from the front, both faces fully visible the whole time.
Sound: kitchen room tone, spoon in the cereal bowl. No music. No on-screen text, no subtitles, no logos.
```

Schnitt im Render: Clip 3 von 0 bis ca. 3,0 s (Ende von Tims „Der Dieb.“) → Clip 2 komplett (5 s) → Clip 3 ab ca. 3,0 s weiter (Tims Gesicht wird bleich, Jonas' Satz). Einblendung „Am nächsten Morgen“ oben in den ersten 1,5 s von Clip 3.

### Clip 4 (4 s): Sophie

Referenzen: @Image1 Sophie master, @Image2 Sophie sheet, @Image3 WG-Küche, @Image4 Webcam mit Panzertape. @Audio1 Sophie.

```text
Vertical 9:16 photorealistic sitcom scene, warm evening light in a small kitchen.
Sophie is exactly the woman from @Image1 and @Image2 (strikingly attractive, long glossy honey-blonde waves, off-the-shoulder cream knit top, cropped denim jacket covered in enamel pins worn open).
Location: the shared-flat kitchen from @Image3. The webcam from @Image4 is taped to the fridge door at head height.
The camera is the taped webcam itself, looking out from the fridge door. Sophie opens the fridge, places a single strawberry yogurt cup with a small yellow sticky note on it inside, then leans toward the webcam, looks straight into the lens, winks and says her line, and closes the fridge door, which ends the shot.
Dialogue:
Sophie (Bavarian accent, teasing, warm, close to the lens): "Vertrau mir."
VOICES
Camera: static, slightly fisheye, the webcam's point of view, daylight colors (not night vision).
Sound: fridge hum, fridge door closing at the end. No music. No on-screen text, no subtitles, no logos.
```

Render: Zettel-Text „Für heute Nacht. S.“ auf dem Becher. Das Zufallen der Tür führt ins Startbild zurück (Loop).

## Eindeutigkeits-Check

- Nur ein Handy (Tims), Display nie im Bild, beide stehen von Anfang an nebeneinander; Jonas hat Müslischale statt Handy.
- Nachtaufnahme und Clip 4 aus demselben Blickwinkel (Kamera an der Kühlschranktür), damit klar ist: Das ist Tims Webcam.
- Kein Clip verlangt einen Positionswechsel oder Text von Muse; alle Schrift kommt aus dem Render.
- Tim in Clip 2 im Unterhemd, in Clip 1 und 3 im Standardoutfit (Windjacke).

## Was beim Kürzen leidet

- **Wenig:** Die Geschichte ist in einem Satz erklärbar und trägt kurz gut.
- Die drei Eskalationsstufen (Zettel, Namensschilder, Kamera) fallen zu einer zusammen; Jonas' „Babykamera“-Gag fällt weg.
- Ohne Standbild „Wer klaut den Joghurt?“ gibt es keinen Rate-Moment; die Frage steht im angepinnten Kommentar.
- **Empfehlung:** Kurzfassung nehmen.

## Zusatz-Render

Für den Wochenrückblick (R001) zusätzlich einen Render **ohne Hook-Text** ausgeben (`render_ohne_hook.mp4`), sonst identisch.
