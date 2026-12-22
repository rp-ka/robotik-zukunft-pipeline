# F006 Drehbuch: Der Joghurt-Dieb

Stand 22.12.2026 · Status `idee` (wartet auf RPs Freigabe) · Terminvorschlag So., 27.12.2026, 18:00

## Überblick

- **Worum es geht:** Tims Joghurt verschwindet jede Nacht, seit Sophie in die WG gezogen ist. Er klebt eine Webcam an den Kühlschrank. Am nächsten Morgen zeigt er Jonas stolz „den Dieb“ auf seinem Handy: Es ist er selbst, schlafwandelnd um 03:12 Uhr.
- **Wann es spielt:** Sophie ist neu in der WG, Tim ist heimlich in sie verknallt, die beiden sind noch nicht zusammen.
- **Figuren:** Tim, Sophie, Jonas. Höchstens zwei pro Clip.
- **Länge:** 4 Muse-Clips, 6 + 5 + 7 + 4 = 22 s. Kein Vorspann, kein Endtext. Fertiges Video rund 22 s.
- **Kosten:** 22 s × 0,08 $ = 1,76 $ Listenpreis, mit Rabatt 0,88 $. Grenze 25 s inklusive Neudreh. Neuer Ort WG-Küche ca. 0,01 $.
- **Neu zu bauen (Muse Image 2):** Ort WG-Küche (`cast/orte/wg_kueche.png`): kleine Altbau-Küche, alter weißer Kühlschrank voller Magnete, Fensterbank mit dem roten Napf. Requisite Webcam (`cast/requisiten/webcam.png`): kleine billige Webcam.
- **Stimmen:** Tim `cast/tim/voice.wav`, Sophie `cast/sophie/voice_ref.mp3` (Bettina), Jonas `cast/jonas/voice_ref.mp3` (Ole, chill_try1).

## Hook, Startbild, Ende

- **Hook-Text:** „Ich **überwache** meine Mitbewohnerin.“ Ab dem allerersten Bild, 2 bis 2,5 s, oben im Bild über dem Kühlschrank, „überwache“ in Napf-Rot `#E8412C`, kurzer Zoom-Punch. Nicht auf Gesichtern, nicht im Untertitelbereich.
- **Startbild:** Tim steht schon am Kühlschrank, Panzertape zwischen den Zähnen, die Webcam halb festgeklebt, Blick wie ein Detektiv. Ohne Ton in einer Sekunde verständlich.
- **Namensschilder:** erst ab 2,5 s („Tim“, „Sophie · neue Mitbewohnerin“), „Jonas“ beim ersten Auftritt in Clip 3.
- **Ende und Loop:** Sophie schließt den Kühlschrank direkt vor der Webcam, das führt zurück ins Startbild am Kühlschrank. Kein Endtext.
- **Angepinnter Kommentar:** „Wer war bei euch schon mal der Joghurt-Dieb? Schick das deinem Mitbewohner, der nachts an den Kühlschrank geht.“
- **Zeitangaben (RP 22.12.2026):** Jeder Clip springt in der Zeit, deshalb steht bei jedem Clip eine kleine Zeitangabe als Render-Einblendung: weiße Schrift auf halbtransparentem dunklem Kästchen, oben links, 1,5 s, nie gleichzeitig mit dem Hook-Text, nie im Untertitelbereich. Reihenfolge: Clip 1 „Montag, 16:00“ → Clip 3 „Dienstag, 07:30“ → darin die Aufnahme „Dienstag, 03:12“ (Rückblick auf die Nacht, als Kamera-Zeitstempel) → Clip 4 „Dienstag, 22:00“. Der Loop zurück zum Startbild bleibt: Am Dienstagabend steht Sophie am Kühlschrank, am Anfang Tim, der nächste Joghurt-Abend kann beginnen.
- **Schnittfolge im Render:** Clip 1 → Clip 3 bis ca. 3,0 s → Clip 2 komplett → Clip 3 ab ca. 3,0 s → Clip 4.

## Clips

### Clip 1 (6 s): Küche, die Kamera

**Was man sieht:** Helle Küche am Tag. Tim hat einen Streifen Panzertape zwischen den Zähnen, nimmt ihn in der ersten Sekunde heraus und drückt ihn über die Webcam oben an der Kühlschranktür. Erst danach spricht er, ernst wie ein Detektiv, ohne Sophie anzusehen. Sophie geht mit einer Kaffeetasse hinter ihm von links nach rechts vorbei, lacht, antwortet über die Schulter und ist wieder weg.

| Figur | Gesprochen | Untertitel |
| --- | --- | --- |
| Tim | Seit du hier wohnst, fehlt jeden Tag mein Joghurt. | Seit du hier wohnst, fehlt jeden Tag mein Joghurt. |
| Sophie | Mei, i mog gar koan Joghurt. | Mei, ich mag gar keinen Joghurt. |

**Einblendungen (Render):** Hook-Text „Ich überwache meine Mitbewohnerin.“ 0 bis 2,5 s. Ab 2,5 s Zeitangabe „Montag, 16:00“ (1,5 s, oben links) und Namensschilder „Tim“ und „Sophie · neue Mitbewohnerin“ (unten über dem Untertitelbereich).

**Referenzen für Muse:** @Image1 Tim master, @Image2 Tim sheet, @Image3 Sophie master, @Image4 Sophie sheet, @Image5 WG-Küche, @Image6 Napf, @Image7 Webcam · @Audio1 Tim, @Audio2 Sophie

```text
Vertical 9:16 photorealistic sitcom scene, bright daylight in a small kitchen, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Sophie is exactly the woman from @Image3 and @Image4 (strikingly attractive, long glossy honey-blonde waves, off-the-shoulder cream knit top, cropped denim jacket covered in enamel pins worn open).
Location: the small German shared-flat kitchen from @Image5, old white fridge covered in magnets. The small red enamel bowl from @Image6 stands on the windowsill. Prop: the small cheap webcam from @Image7.
The clip opens with Tim already standing at the closed fridge, the webcam already pressed against the upper part of the fridge door, a roll of silver duct tape in his hand and one strip of tape between his teeth. In the first second he takes the strip from his teeth and presses it firmly over the webcam; only then, with his mouth free, does he speak, still smoothing the tape, very serious, like a detective, without looking at Sophie.
Sophie walks behind him from left to right with a coffee mug, does not stop, laughs and answers over her shoulder, then leaves the frame on the right.
Dialogue:
Tim (strong Berlin dialect, offended, fast): "Seit du hier wohnst, fehlt jeden Tag mein Joghurt."
Sophie (Bavarian accent, amused, walking past): "Mei, i mog gar koan Joghurt."
VOICES
Camera: static medium shot from the side of the fridge, Tim in the foreground on the right, Sophie passing in the background.
Sound: duct tape ripping, fridge hum. No music. No on-screen text, no subtitles, no logos.
Tim speaks with the voice from his @Audio reference, fast, with a strong, clearly audible Berlin German dialect. Sophie speaks with the voice and accent from her @Audio reference, warm, with a clearly audible Bavarian German accent. All pronounce every line exactly as spelled. All dialogue is in German. Fast pacing, no pauses between lines.
```

### Clip 2 (5 s): Die Nachtaufnahme

**Was man sieht:** Die Aufnahme der Webcam in der Nacht, gesehen aus der Kühlschranktür. Dunkle Küche, nur das kalte Kühlschranklicht. Tim im weißen Unterhemd und grauen Boxershorts schlafwandelt: Augen die ganze Zeit zu, beide Arme nach vorn gestreckt. Er öffnet den Kühlschrank, nimmt einen Erdbeerjoghurt, isst ihn selig mit zwei Fingern, leckt den Deckel ab und schlurft mit geschlossenen Augen wieder weg. Läuft im fertigen Video mitten in Clip 3, als Video auf Tims Handy.

**Dialog:** keiner.

**Einblendungen (Render):** Bildschirmfüllend im Look einer Handy-Kamera-App: grünlich-graue Nachtsicht, leichtes Rauschen, REC-Punkt, oben „Kühlschrank-Cam“, unten groß als Kamera-Zeitstempel „Dienstag, 03:12“ in Napf-Rot. Nach 1 s zusätzlich „Tim schläft. 💤“.

**Referenzen für Muse:** @Image1 Tim master, @Image2 Tim sheet, @Image3 WG-Küche · kein @Audio

```text
Vertical 9:16 footage from a cheap security camera that is taped to a fridge door at head height, looking out into a small kitchen at night. Static camera, slightly fisheye, the only light is the cold light from the open fridge.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, small silver hoop in his left ear), wearing a white sleeveless undershirt and grey boxer shorts.
Location: the same shared-flat kitchen from @Image3, dark, at night.
Tim is clearly sleepwalking: his eyes stay fully closed the whole time, both arms stretched forward, he shuffles slowly toward the camera. He opens the fridge door (the camera image swings slightly with the door), takes a strawberry yogurt cup, peels off the lid, scoops yogurt with two fingers into his mouth with a blissful sleepy smile, licks the lid clean, and turns away, still with closed eyes.
Only a contented smacking sound and the fridge hum.
No music. No on-screen text, no subtitles, no logos, no timestamps.
No dialogue.
```

### Clip 3 (7 s): Am nächsten Morgen, Tims Handy

**Was man sieht:** Helle Morgenküche. Tim und Jonas stehen vom ersten Bild an Schulter an Schulter an der Arbeitsplatte, Tim links, Jonas rechts, beide Richtung Kamera. Es gibt genau ein Handy: Tim hält es in der rechten Hand vor der Brust zwischen ihnen, das Display zeigt zu ihnen und ist nie im Bild. Jonas hält eine Müslischale und einen Löffel, kein Handy. Takt 1 (0 bis 3 s): Tim tippt stolz aufs Handy und sagt seinen Satz zu Jonas. Takt 2 (3 bis 5 s): Beide schauen still auf dasselbe Display, Jonas kaut, Tims Grinsen verschwindet, er wird bleich. Takt 3 (5 bis 7 s): Jonas sagt trocken seinen Satz, Tim rührt sich nicht. Niemand wechselt die Position. Im Hintergrund klebt die Webcam am Kühlschrank.

| Figur | Gesprochen | Untertitel |
| --- | --- | --- |
| Tim | Kiek ma. Der Dieb. | Guck mal. Der Dieb. |
| Jonas | Krass. Du hast den Deckel abgeleckt. | Krass. Du hast den Deckel abgeleckt. |

**Einblendungen (Render):** Zeitangabe „Dienstag, 07:30“ oben links in den ersten 1,5 s. Namensschild „Jonas“. Schnitt: nach Tims „Der Dieb.“ (ca. 3,0 s) läuft Clip 2, danach geht Clip 3 ab ca. 3,0 s weiter.

**Referenzen für Muse:** @Image1 Tim master, @Image2 Tim sheet, @Image3 Jonas master, @Image4 Jonas sheet, @Image5 WG-Küche · @Audio1 Tim, @Audio2 Jonas

```text
Vertical 9:16 photorealistic sitcom scene, bright morning light in a small kitchen, handheld camera feel.
Tim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth). Jonas is exactly the young man from @Image3 and @Image4 (brown mullet under a dark green knitted beanie, thin wispy moustache, oversized grey hoodie). He holds a bowl of cereal and a spoon, no phone.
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
Tim speaks with the voice from his @Audio reference, fast, with a strong, clearly audible Berlin German dialect. Jonas speaks with the voice from his @Audio reference, standard German without any dialect, sleepy, drawn-out and mumbling, chewing. All pronounce every line exactly as spelled. All dialogue is in German. Fast pacing, no pauses between lines.
```

### Clip 4 (4 s): Sophie und die Webcam

**Was man sieht:** Abend, gesehen aus der Webcam an der Kühlschranktür (normale Farben, keine Nachtsicht). Sophie öffnet den Kühlschrank, stellt einen einzelnen Erdbeerjoghurt mit gelbem Klebezettel hinein, beugt sich zur Webcam, schaut direkt in die Linse, zwinkert, sagt ihren Satz und schließt die Tür. Die zufallende Tür beendet das Bild.

| Figur | Gesprochen | Untertitel |
| --- | --- | --- |
| Sophie | Vertrau mir. | Vertrau mir. |

**Einblendungen (Render):** Zeitangabe „Dienstag, 22:00“ oben links in den ersten 1,5 s. Auf dem Zettel als Render-Text: „Für heute Nacht. S.“ Kein Endtext.

**Referenzen für Muse:** @Image1 Sophie master, @Image2 Sophie sheet, @Image3 WG-Küche, @Image4 Webcam · @Audio1 Sophie

```text
Vertical 9:16 photorealistic sitcom scene, warm evening light in a small kitchen.
Sophie is exactly the woman from @Image1 and @Image2 (strikingly attractive, long glossy honey-blonde waves, off-the-shoulder cream knit top, cropped denim jacket covered in enamel pins worn open).
Location: the shared-flat kitchen from @Image3. The webcam from @Image4 is taped to the fridge door at head height.
The camera is the taped webcam itself, looking out from the fridge door. Sophie opens the fridge, places a single strawberry yogurt cup with a small yellow sticky note on it inside, then leans toward the webcam, looks straight into the lens, winks and says her line, and closes the fridge door, which ends the shot.
Dialogue:
Sophie (Bavarian accent, teasing, warm, close to the lens): "Vertrau mir."
VOICES
Camera: static, slightly fisheye, the webcam's point of view, normal daylight colors (not night vision).
Sound: fridge hum, fridge door closing at the end. No music. No on-screen text, no subtitles, no logos.
Sophie speaks with the voice and accent from her @Audio reference, warm, with a clearly audible Bavarian German accent. All pronounce every line exactly as spelled. All dialogue is in German. Fast pacing, no pauses between lines.
```

## Prüfliste vor dem Render

- Tim in Clip 1 und 3 in Windjacke, in Clip 2 im Unterhemd. Sophie und Jonas wie Referenz.
- Nur ein Handy in Clip 3 (Tims), Display nie im Bild.
- Nachtaufnahme und Clip 4 aus derselben Webcam-Perspektive, damit klar ist: Das ist Tims Kamera.
- Napf in Clip 1 auf der Fensterbank sichtbar. Alle Schrift kommt aus dem Render, nie von Muse.
- Leitplanke: kein Ekel als Selbstzweck (nur Joghurt mit Fingern), warmes Ende.
- Zusätzlich für den Wochenrückblick einen Render ohne Hook-Text ausgeben (`render_ohne_hook.mp4`).
