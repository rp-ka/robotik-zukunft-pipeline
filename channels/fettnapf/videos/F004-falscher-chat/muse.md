# F004 Muse-Drehbuch: Der falsche Chat (Hybrid: Chat im Render + 2 Muse-Clips)

Stand 21.12.2026. Ersetzt die Comic-Pop-Chatfassung in `script.md`. Status bleibt `skript-entwurf`, bis RP Freigabe 2 gibt.

- **Format:** Der Chat läuft weiter als Render-Overlay (kostet nichts), aber im realistischen Look statt Comic-Pop: ein eigenes, neutrales Messenger-Design (kein echtes App-Design, kein Logo) auf einem Handy-Bildschirm über unscharfem Büro-Hintergrund. Zwei kurze Muse-Clips zeigen die Reaktionen, damit die Figuren wirklich auftreten.
- **Figuren:** Tim, Jonas, Dr. Berger (alle schon gebaut). Höchstens 2 Figuren pro Clip.
- **Neu zu bauen:** Ort Großraumbüro mit zwei Schreibtischen nebeneinander. Konferenzraum aus F001 wird wiederverwendet (Alpaka-Wandbild bleibt als Easter Egg).
- **Länge:** Chat ca. 22 s + Clip A 8 s + Clip B 10 s = ca. 40 s.
- **Hook-Typ:** Zahl. **Twist:** Karma. Struktur: Chat → Reaktion live → Chat → Auflösung live.
- **Stimmen:** Tim `cast/tim/voice.wav`, Jonas Ole (chill_try1), Berger `cast/berger/el_v3_schwaebisch.mp3`. Keine neuen Dialekt-Tests nötig.
- **Render:** Hook als Titelkarte vor dem Chat (scharfes Bild: Berger am Beamer, Folienzähler „81“), Namensschilder in Clip A und B beim ersten Auftritt.

## Ablauf

**Titelkarte (1,5–2 s), knallig (RP 21.12.2026):** Hintergrund scharf: Tims eingefrorenes Grinsen mit Handy (Standbild aus Clip A), kräftig gesättigt. Riesig und leicht schräg „ER LÄSTERT IM TEAMCHAT.“ in Weiß mit dicker schwarzer Kontur, darunter noch größer „DIE CHEFIN LIEST MIT.“ in Napf-Rot auf gelbem Warnstreifen, dazu ein roter „1 neue Nachricht“-Badge. Kurzer Zoom-Punch und Benachrichtigungston beim Einblenden.

**Chat 1 (Render, ca. 12 s), Gruppe „Team Marketing (6)“**

| Zeit | Absender | Nachricht |
| --- | --- | --- |
| 09:02 | Dr. Berger | Guten Morgen! Um 10 stelle ich die Quartalszahlen vor. |
| 09:04 | Tim | wetten es werden wieder 80 folien 😴 |
| 09:04 | Tim | mit cliparts von 2004 |
| 09:05 | Tim | jonas hat gesagt ihre präsis sind besser als schlaftabletten |

**Clip A (8 Sek., Muse): Großraumbüro**

| Figur | Gesprochen | Untertitel |
| --- | --- | --- |
| Jonas | (liest am Handy, hört auf zu kauen, dreht sich langsam um) … Tim. … Digga. … DAS is der Teamchat. | … Tim. … Digga. … **DAS** ist der Teamchat. |
| Tim | (Grinsen friert ein) … Wa? | … Wa? |

Hinweis: Jonas spricht ohne Dialekt. Das Wort **„DAS“** wird stark betont (lauter, langsamer, kurze Pause davor, RP 21.12.2026); im Untertitel steht „DAS“ groß in Napf-Rot.

**Standbild 2 s:** „Was würdest du jetzt schreiben?“

**Chat 2 (Render, ca. 10 s)**

| Zeit | Absender | Nachricht |
| --- | --- | --- |
| 09:07 | Tim | haha falscher chat, war über einen anderen kurs 😅 |
| | Dr. Berger | *schreibt …* (4 s, Punkte hören auf, fangen wieder an) |
| 09:11 | Dr. Berger | Kein Problem, Herr Okafor. |
| 09:11 | Dr. Berger | Es sind übrigens 81 Folien. |

**Clip B (10 Sek., Muse): Konferenzraum, Twist**

| Figur | Gesprochen (Lautschrift) | Untertitel |
| --- | --- | --- |
| Berger | (letzte Folie, ruhig) Folie oinaachtzig. Wer bringt nächschte Woch Kuche fürs ganze Team? Herr Okafor. Und Jonas. | Folie 81. Wer bringt nächste Woche Kuchen fürs ganze Team? Herr Okafor. Und Jonas. |
| Jonas | (Keks im Mund) … Wieso ich? | … Wieso ich? |
| Berger | Schlaftablette, Jonas. | Schlaftabletten, Jonas. |

**Endtext:** „Hättest du die Nachricht gelöscht?“ · „81“ in Clip B in Napf-Rot.

Sprechweise (in jeden Prompt): Tim speaks with the voice from @Audio1, with a strong, clearly audible Berlin German dialect. Jonas speaks with the voice from his @Audio reference, standard German without any dialect, sleepy, drawn-out and mumbling, chewing. Dr. Berger speaks calmly and precisely with the voice and accent from her @Audio reference, with a strong, clearly audible Swabian German dialect. All pronounce every line exactly as spelled. All dialogue is in German.

## Clip A (8 Sek.): Großraumbüro

```text
Vertical 9:16 photorealistic sitcom scene, bright open-plan office, handheld camera feel.
Jonas is exactly the young man from @Image1 and @Image2 (brown mullet under a dark green knitted beanie, thin wispy moustache, oversized grey hoodie, chewing a cookie). Tim is exactly the man from @Image3 and @Image4 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth).
Location: the German open-plan office from @Image5, two desks side by side. The small red enamel bowl from @Image6 stands on Jonas' desk as a pen holder.
Action: Tim types on his phone with a smug grin. Next to him, Jonas reads his own phone, stops chewing, and very slowly turns his head toward Tim. Tim's grin freezes.
Dialogue:
Jonas (sleepy, drawn-out, chewing, no dialect, then a short pause and a strong, loud, slow emphasis on the word "DAS"): "... Tim. ... Digga. ... DAS is der Teamchat."
Tim (strong Berlin dialect, quiet): "... Wa?"
VOICES
Camera: medium two-shot, slow push-in on Tim's frozen grin. Phone screens are not visible to the camera.
Sound: office hum, keyboard clicks. No music. No on-screen text, no subtitles, no logos.
```

## Clip B (10 Sek.): Konferenzraum, Twist

```text
Vertical 9:16 photorealistic sitcom scene, meeting room light, handheld camera feel.
Dr. Berger is exactly the woman from @Image1 and @Image2 (sleek chin-length silver bob, red cat-eye glasses on a thin beaded chain, black turtleneck, small silver alpaca brooch on the collar). Jonas is exactly the young man from @Image3 and @Image4 (brown mullet under a dark green knitted beanie, thin wispy moustache, oversized grey hoodie, a cookie in his mouth).
Location: the modern German office meeting room from @Image5, glass wall, large wall screen with a plain presentation slide (no readable text), the fluffy white alpaca photo framed on the side wall.
Action: Berger stands by the screen with a presentation clicker, calmly reads the last slide, then looks directly at Jonas over her red glasses. Jonas stops mid-bite.
Dialogue:
Berger (calm, strong Swabian dialect): "Folie oinaachtzig. Wer bringt nächschte Woch Kuche fürs ganze Team? Herr Okafor. Und Jonas."
Jonas (cookie in mouth, drawn-out): "... Wieso ich?"
Berger (flat): "Schlaftablette, Jonas."
VOICES
Camera: medium shot on Berger, whip pan to Jonas, back to Berger's tiny smile.
Sound: quiet room tone. No music. No on-screen text, no subtitles, no logos.
```

## Prüfliste

- Chat-Design neutral (keine echte Messenger-Optik, kein Logo), gut lesbar, Lesezeit 1,2 s + 0,06 s pro Zeichen.
- Figuren wie Referenz, Napf in Clip A sichtbar, keine lesbare Schrift auf Bildschirm oder Folie.
- Bergers Schwäbisch hörbar, Jonas ohne Dialekt.
- Leitplanke: Strafe harmlos (Kuchen), niemand verliert den Job.

## Kosten (Schätzung)

18 s × 0,08 $ = 1,44 $ Listenpreis, mit Rabatt 0,72 $. Mit Puffer höchstens 3,00 $ Listenpreis. Bild Großraumbüro ca. 0,01 $.
