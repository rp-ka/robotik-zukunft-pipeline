# F005 Muse-Drehbuch: Das Wichtelgeschenk (Dialog-Fassung)

Stand 21.12.2026. Ersetzt die Erzähl-Fassung in `script.md` für die Produktion mit Muse Video 2. Status bleibt `skript-entwurf`, bis RP Freigabe 2 gibt. **Saison:** spätestens 26.12. online, geplant 24.12.2026, 18:00.

- **Figuren:** Tim (weiterverschenkt das Geschenk, Lena-Rolle aus `script.md`), Tante Gabi (neu), Jonas (neu), Napf. Höchstens 2 Figuren pro Clip.
- **Länge:** 4 Clips, 10 + 10 + 10 + 8 = 38 s, mit Standbild rund 40 s.
- **Hook-Typ:** Mitten in der Szene (F001: Geständnis). **Twist:** Doppelter Boden (F001: Rollentausch). Struktur anders als F001: Der Twist kommt von einer Nebenfigur, nicht von der Gegenspielerin.
- **Stimmen:** Tim `cast/tim/voice.wav` (Berlinerisch im Text). Gabi: ElevenLabs-v3-Probe mit Kölsch-Akzent-Tag als @Audio-Referenz (Weg wie bei Berger), vorher Hör- und Muse-Test. Jonas: kein Dialekt, Markenzeichen sind „Krass.“ und „Digga.“, ElevenLabs-Probe ohne Akzent.
- **Untertitel** im Render in gut lesbarer Schreibweise (Spalte „Untertitel“), nicht in Lautschrift. Alle Einblendungen im unteren Drittel (62–80 % der Bildhöhe).

## Dialog

| Clip | Figur | Gesprochen (Lautschrift im Prompt) | Untertitel |
| --- | --- | --- | --- |
| 1 | Jonas | Krass. Duschgel. „Winterzauber“. | Krass. Duschgel. „Winterzauber“. |
| 1 | Jonas | Da is 'ne Karte drin. „Für Tim. Frohe Weihnachten, deine Tante Gabi.“ | Da ist 'ne Karte drin. „Für Tim. Frohe Weihnachten, deine Tante Gabi.“ |
| 1 | Tim | Ick … det is … Upcycling, wa? | Ich … das ist … Upcycling, wa? |
| 2 | Gabi | Schätzelein. Zeisch ma dat Kärtschen. | Schätzelein. Zeig mal das Kärtchen. |
| 2 | Tim | Janz ehrlich? Ick kann det erklären. | Ganz ehrlich? Ich kann das erklären. |
| 3 | Gabi | (dreht die Karte um, lacht laut) Hier hinten steht: „Für Gabi, von Jonas. Weihnachten zwanzischdreiunzwanzisch!“ | Hier hinten steht: „Für Gabi, von Jonas. Weihnachten 2023!“ |
| 3 | Jonas | (hört auf zu kauen) … Digga. | … Digga. |
| 4 | Gabi | Dat Dinge is seit drei Johr unterwegs, Schätzelein. Benutzt hätt et noch keiner! | Das Ding ist seit drei Jahren unterwegs, Schätzelein. Benutzt hat es noch keiner! |
| 4 | Tim | … Safe. | … Safe. |

**Render-Einblendungen:** Hook ab 0 s „Ich hab das Geschenk meiner Tante weiterverschenkt. Mit Karte.“ · nach Clip 2 Standbild 2 s „Was würdest du jetzt sagen?“ · in Clip 3 „2023“ in Napf-Rot `#E8412C` über der Karte · Endtext „Wer kriegt es nächstes Jahr?“

Sprechweise (in jeden Prompt): Tim speaks with the voice from @Audio1, fast, with a strong, clearly audible Berlin German dialect. Tante Gabi speaks loudly and warmly with the voice and accent from her @Audio reference, with a strong, clearly audible Cologne (Kölsch) German sing-song. Jonas speaks with the voice from his @Audio reference, standard German without any dialect, monosyllabic and flat, chewing while he talks. All pronounce every line exactly as spelled. All dialogue is in German.

## Referenzen

- @Image1/@Image2 erste Figur (master, sheet), @Image3/@Image4 zweite Figur, @Image5 Ort `cast/orte/wohnzimmer_weihnachten.png`, @Image6 Requisite `cast/requisiten/duschgel_winterzauber.png` (Clip 1) bzw. Napf (Clip 3) bzw. letztes Bild des vorigen Clips (Clip 2 und 4).
- Neue Bilder: Gabi und Jonas (master + sheet, Prompts in `cast/ensemble.json`), Wohnzimmer mit Weihnachtsbaum, Duschgel-Set „Winterzauber“ mit kleiner Karte. Der rote Napf steht im Wohnzimmer unter dem Baum.

## Clip 1 (10 Sek.): Wohnzimmer, Bescherung

```text
Vertical 9:16 photorealistic sitcom scene, warm Christmas evening light, fairy lights, handheld camera feel.
Jonas is exactly the young man from @Image1 and @Image2 (brown mullet under a dark green knitted beanie, thin wispy moustache, oversized grey hoodie, chewing). Tim is exactly the man from @Image3 and @Image4 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth).
Location: the German living room with a decorated Christmas tree from @Image5, torn wrapping paper on the floor, the small red enamel bowl under the tree.
Action: Jonas, sitting on the sofa, tears open a present and holds up the shower gel gift set from @Image6. A small card falls out, he picks it up and reads it aloud, chewing. Tim, standing next to him, freezes, his grin collapsing.
Dialogue:
Jonas (flat, monotone, chewing, no dialect): "Krass. Duschgel. Winterzauber."
Jonas: "Da is 'ne Karte drin. Für Tim. Frohe Weihnachten, deine Tante Gabi."
Tim (strong Berlin dialect, panicked): "Ick ... det is ... Upcycling, wa?"
VOICES
Camera: medium shot on Jonas with the gift set, quick push-in on Tim's face at his line.
Sound: quiet Christmas living room, rustling paper. No music. No on-screen text, no subtitles, no logos, no readable writing on the card.
```

## Clip 2 (10 Sek.): Wohnzimmer, Tante Gabi

```text
Vertical 9:16 photorealistic sitcom scene, warm Christmas evening light, fairy lights, handheld camera feel.
Tante Gabi is exactly the woman from @Image1 and @Image2 (huge voluminous purple perm, coral lipstick, oversized gold hoop earrings, leopard-print blouse, glass of mulled wine in her hand). Tim is exactly the man from @Image3 and @Image4 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth).
Location: the German living room with the Christmas tree from @Image5. Continue directly from @Image6: same room, same light.
Action: Gabi slowly puts down her mulled wine on the side table and holds out her hand to Tim, eyebrows raised, perfectly calm. Tim, flushed and sweating, hands her the little card.
Dialogue:
Gabi (loud, warm, strong Kölsch sing-song): "Schätzelein. Zeisch ma dat Kärtschen."
Tim (strong Berlin dialect, nervous): "Janz ehrlich? Ick kann det erklären."
VOICES
Camera: slow push-in on Gabi, then a close-up of the card changing hands, then Tim's flushed face.
Sound: quiet room, a clock ticking. No music. No on-screen text, no subtitles, no logos, no readable writing on the card.
```

## Clip 3 (10 Sek.): Wohnzimmer, Twist

```text
Vertical 9:16 photorealistic sitcom scene, warm Christmas evening light, fairy lights, handheld camera feel.
Tante Gabi is exactly the woman from @Image1 and @Image2 (huge voluminous purple perm, coral lipstick, oversized gold hoop earrings, leopard-print blouse). Jonas is exactly the young man from @Image3 and @Image4 (brown mullet under a dark green knitted beanie, thin wispy moustache, oversized grey hoodie, holding a half-eaten Christmas cookie).
Location: the German living room with the Christmas tree from @Image5. The small red enamel bowl from @Image6 stands under the tree.
Action: Gabi turns the little card over, squints at the back, and bursts into loud laughter. Jonas on the sofa stops chewing mid-bite and stares at the card, frozen, cookie in hand.
Dialogue:
Gabi (laughing, strong Kölsch sing-song): "Hier hinten steht: Für Gabi, von Jonas. Weihnachten zwanzischdreiunzwanzisch!"
Jonas (flat, monotone, stunned, no dialect): "... Digga."
VOICES
Camera: close-up of Gabi laughing, insert of the back of the card (no readable letters), whip pan to Jonas frozen mid-chew.
Sound: Gabi's loud laugh, then silence. No music. No on-screen text, no subtitles, no logos.
```

## Clip 4 (8 Sek.): Wohnzimmer, Auflösung

```text
Vertical 9:16 photorealistic sitcom scene, warm Christmas evening light, fairy lights, handheld camera feel.
Tante Gabi is exactly the woman from @Image1 and @Image2 (huge voluminous purple perm, coral lipstick, oversized gold hoop earrings, leopard-print blouse). Tim is exactly the man from @Image3 and @Image4 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth).
Location: the German living room with the Christmas tree from @Image5. Continue directly from @Image6.
Action: Gabi, still laughing, puts an arm around Tim's shoulders and pats the shower gel set. Tim exhales with relief and gives a small, stunned nod.
Dialogue:
Gabi (loud, warm, strong Kölsch sing-song): "Dat Dinge is seit drei Johr unterwegs, Schätzelein. Benutzt hätt et noch keiner!"
Tim (quiet, relieved, Berlin dialect): "... Safe."
VOICES
Camera: medium two-shot, slow push-in, tiny pause before "Safe".
Sound: warm room tone, light laughter. No music. No on-screen text, no subtitles, no logos.
```

## Prüfliste

- Gesichter, Frisuren und Kleidung wie Referenz (Tim: Platin-Buzzcut, nicht Glatze; Gabi: lila Dauerwelle; Jonas: Vokuhila mit Beanie).
- Napf in Clip 1 und 3 sichtbar, keine lesbare Schrift auf Karte oder Verpackung.
- Tims Berlinerisch und Gabis Kölsch hörbar, aber verständlich; Jonas ohne Dialekt; Untertitel in normalem Deutsch.
- Leitplanke: Familie lacht gemeinsam, niemand wird bloßgestellt.

## Kosten (Schätzung)

38 s × 0,08 $ = 3,04 $ Listenpreis, mit Rabatt 1,52 $. Mit Nachdreh-Puffer höchstens 7,00 $ Listenpreis (3,50 $ real). Bilder ca. 0,20 $, Stimmproben nur ElevenLabs-Zeichen.
