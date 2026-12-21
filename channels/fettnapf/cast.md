# Figuren-Ensemble (realistisch, für Muse Video 2)

Stand: 20.12.2026. Jede Figur hat ein **Markenzeichen**, das man in einer Sekunde wiedererkennt (Frisur, Farbe, Accessoire), und eine feste Rolle im Erzählen. Das Aussehen ist gesperrt: Es ändert sich nie zwischen Videos, auch wenn die Figur in einer Geschichte anders heißt oder einen anderen Job hat.

## Regeln für Konsistenz

1. **Referenzen statt Beschreibung:** Jede Figur hat `cast/<id>/master.png` (Ganzkörper, 9:16) und `cast/<id>/sheet.png` (drei Ansichten, vier Gesichtsausdrücke). Beide gehen als `@Image` in **jeden** Muse-Video-2-Clip, in dem die Figur vorkommt, auch wenn sie schon im vorigen Clip zu sehen war.
2. **Gleiches Outfit immer:** Kostümwechsel nur als bewusste Pointe und dann als eigenes, freigegebenes Referenzbild.
3. **Höchstens zwei Figuren pro Clip.** Mehr Figuren erhöhen die Gefahr, dass Gesichter verschwimmen.
4. **Orte als Referenz:** Wiederkehrende Orte (Büro, Küche, Zugabteil, Wohnzimmer) bekommen ein Standbild unter `cast/orte/`, das ebenfalls als Referenz mitgeht.
5. **Prüfen:** Driftet eine Figur (anderes Gesicht, andere Haarfarbe, Brille fehlt), wird der Clip neu erzeugt. Prüfliste: Markenzeichen sichtbar? Gesicht wie im Bogen? Outfit vollständig?
6. **Keine echten Personen:** Die Figuren sind frei erfunden und dürfen keiner bekannten Person ähneln.

Erzeugt mit `scripts/fettnapf_cast.py` (Muse Image 2, 0,01 $ pro Bild). Prompts in `cast/ensemble.json`.

## Start-Duo (Video F001)

| Figur | Rolle | Markenzeichen | Charakter |
| --- | --- | --- | --- |
| **Tim Okafor**, 29 | Ich-Erzähler, der Fettnapf-Magnet | platinblonder Buzzcut, Zahnlücke, petrolfarbene Windjacke über weißem Shirt, silberner Ohrring | redet mit den Händen, überschätzt sich, sympathisch peinlich |
| **Dr. Helga Berger**, 56 | Chefin, Lehrerin, Respektsperson | glatter kinnlanger Silber-Bob, knallrote Katzenaugen-Lesebrille an Perlenkette, schwarzer Rollkragen, Alpaka-Brosche | trocken, eine hochgezogene Augenbraue, gewinnt am Ende immer |

## Sprache und Marotten

Jede Figur klingt so wiedererkennbar, wie sie aussieht: ein Dialekt-Einschlag und zwei, drei feste Marotten. Im Clip-Prompt steht bei jeder Dialogzeile, wie die Figur spricht (`speaks with a clearly audible Berlin dialect` usw., nie „light" oder „slight"). Dialekte sind Charme, nie die Pointe: Wir lachen über das, was eine Figur tut, nicht darüber, woher sie kommt.

| Figur | Stimme und Einschlag | Marotten | Typische Sätze |
| --- | --- | --- | --- |
| **Tim Okafor** | schnell, laut, leichter Berliner Einschlag („wa?", „det") | beginnt jede schlechte Idee mit „Ganz ehrlich?"; streut Jugendwörter ein, die nicht mehr ganz frisch sind („safe", „lost"); lacht über seine eigenen Witze, bevor er sie fertig erzählt hat | „Ganz ehrlich? Det wird safe gut." · „Wa? Hab ich laut gesagt?" |
| **Dr. Helga Berger** | ruhig und präzise mit deutlichem Schwäbisch; Stimmreferenz ist die ElevenLabs-v3-Probe `cast/berger/el_v3_schwaebisch.mp3` (Melanie, Tag „[strong Swabian German accent]“), nicht der Ton aus Clip 1 | sagt tonlos „Interessant." kurz bevor sie zuschlägt; spricht alle mit Herr oder Frau und vollem Nachnamen an; korrigiert nebenbei Grammatik | „Interessant." · „Herr Okafor. Setzet Se sich, gell." · „Wegen dem? Wegen des, Herr Okafor." |
| Lena Brandt (später) | spricht zu schnell, wenn sie nervös ist, hanseatisch-neutral | „Okay. Okay, okay, okay." vor jeder Panik; entschuldigt sich bei Gegenständen | „Okay, okay, okay … Tschuldigung, Tür." |
| Tante Gabi (später) | laut, rheinisch-kölscher Singsang | nennt alle „Schätzelein"; erzählt ungefragt von „früher"; lacht zu laut | „Schätzelein, dat war früher alles anders!" |
| Jonas (ab F005) | einsilbig, kein Dialekt (Entscheidung RP 21.12.2026) | antwortet mit „Krass." oder „Digga."; kaut beim Reden | „Krass." · „Digga. Nein." |
| Mo Haddad (später) | weich, Wiener Schmäh | „Servus" und „ur" („ur nett"); macht Komplimente zur falschen Zeit | „Servus! Das ist ur lieb von dir." |
| Sophie (später) | bayerischer Einschlag | „Vertrau mir." vor jedem schlechten Rat; „mei" | „Mei, vertrau mir. Das wird super." |

**Dialekt hörbar machen (Test F001, 20.12.2026):** Der Hinweis „light Berlin accent" im Prompt allein reicht Muse nicht. Mit Lautschrift im Text und „strong, clearly audible … dialect" im Prompt kommt Berlinerisch gut an. Schwäbisch klappt erst, wenn auch die Stimmreferenz schwäbisch ist: Die Probe mit ElevenLabs eleven_v3 und Akzent-Tag dient als @Audio-Referenz, Muse übernimmt den Klang daraus. Deshalb werden Dialogzeilen lautsprachlich geschrieben, und neue Figuren bekommen nur Dialekte, die vorher an einem Clip getestet sind. Pro Satz ein bis zwei Dialektmerkmale, damit es verständlich bleibt:

| Figur | Lautschrift-Regeln | Beispiel |
| --- | --- | --- |
| Tim (Berlinerisch) | „ick" statt „ich", „det/wat" statt „das/was", „jut" statt „gut", „wa?" am Satzende, „'ne/'n" | „Janz ehrlich? Die Agentur klingt wie 'ne Sekte, wa." |
| Berger (Schwäbisch) | „isch", „des", „net", „-le", „Ihne", „morga", „gell?" | „Des fällt Ihne morga bschtimmt ei, gell?" · „Setzet Se sich, Herr Okafor." |

## Später (Entwürfe, noch nicht erzeugt)

| Figur | Rolle | Markenzeichen |
| --- | --- | --- |
| Lena Brandt, 26 | Ich-Erzählerin | wilder Dutt mit Bleistift drin, runde Schildpattbrille, senfgelbe XXL-Strickjacke |
| Tante Gabi, 63 | Tante, Schwiegermutter, Nachbarin | riesige lila Dauerwelle, Leoparden-Bluse, übergroße Ohrringe, immer ein Glas in der Hand |
| Jonas, 22 | Mitbewohner, Cousin, Kollege | Vokuhila, Schnauzer, Beanie, isst immer gerade etwas |
| Mo Haddad, 30 | Date, Schwarm, der Fremde | perfekt gestutzter Bart, cremefarbener Strickpulli, zu perfektes Lächeln |
| Sophie, 27 | Kollegin, beste Freundin, Braut; **künftige Leadfigur und Eyecatcher** (RP, 21.12.2026) | sehr attraktiv, kurvig, lange honigblonde Wellen, Jeansjacke voller Anstecker; geschmackvoll, nie explizit (YouTube-Richtlinien, Thumbnails) |

## Running Gag: der rote Napf

Statt eines Maskottchens steht in **jedem** Short irgendwo ein kleiner roter Emaille-Napf im Bild (auf dem Tisch, im Regal, am Boden). Er kommt als Referenzbild `cast/napf/napf.png` mit. Zuschauer suchen ihn („Wo ist der Napf?"), das bringt Kommentare und zweites Anschauen.
