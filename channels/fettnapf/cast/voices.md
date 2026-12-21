# Stimmproben Kanal 2 (Auswahl offen)

Stand: 20.12.2026. ElevenLabs Voice Library, Modell `eleven_multilingual_v2`, Standardeinstellungen.
Je Figur eine Probe wählen; die gewählte Stimme wird als `<figur>/voice.wav` gespeichert und geht als @Audio in jeden Muse-Clip.
Zeichenverbrauch der sechs Proben: 810 Zeichen (Tim 3 × 135, Berger 3 × 135) vom Kanal-2-Anteil (17.000/Monat).

Text Tim: „Ganz ehrlich? Die Agentur morgen klingt wie 'ne Sekte, wa. Sie machen Kreuzworträtsel? Wort mit sieben Buchstaben für peinlich? … Safe.“
Text Berger: „Interessant. Das fällt Ihnen morgen bestimmt ein, gell? Herr Okafor. Setzen Sie sich. Sieben Buchstaben. Blamage. Sie sind eingestellt.“

| Datei | Stimme | voice_id | Akzent laut Library |
| --- | --- | --- | --- |
| tim/voice_try1.mp3 | Ken Guru - Funny | 5EcxTZHtqo5UN5rtJQ98 | berlinerisch |
| tim/voice_try2.mp3 | Jordi Türmer - Thug & Gangster | 9VeBtouyYRANyE97rZR1 | berlinerisch |
| tim/voice_try3.mp3 | Oscar - Warm and Charming | 5HF8cmJxhR4X9DaQ7U3X | berlinerisch |
| berger/voice_try1.mp3 | Melanie | N31pnr41TU5TRfMiGOSR | schwäbisch |
| berger/voice_try2.mp3 | Viktoria - Confident, Bold & Modern | jhIIBq3by2TfwALvg97s | Hochdeutsch |
| berger/voice_try3.mp3 | Kerstin - Friendly and Lucid | P2ygBICzuOljdRNfs7RT | Hochdeutsch |

In der Library gab es keine weitere schwäbische Frauenstimme mittleren Alters; Viktoria und Kerstin sind ruhig-präzise Hochdeutsch-Stimmen.

## Festgelegt (20.12.2026)

RP: Die Stimmen aus F001 Clip 1 (Muse, ohne Stimmreferenz erzeugt) sind ok. Daraus geschnitten:
- `tim/voice.wav` = Clip 1, 0–8,6 s („Ganz ehrlich? … Wer macht so was?“)
- `berger/voice.wav` = Clip 1, 8,6–12 s („Interessant.“)
Beide gehen als @Audio1 (Tim) und @Audio2 (Berger) in jeden Muse-Clip. Die ElevenLabs-Proben oben sind damit vorerst nicht nötig.

## Klon „Berger (Fettnapf)“ (20.12.2026)

ElevenLabs Instant Voice Clone, voice_id `AEg7g0li2z8HrEKGPRpW`, aus Bergers Muse-Stimme in F001 v2 Clip 1–3 (`videos/F001-zug-telefonat/clips/v2/berger_ref_v2.wav`, 6,4 s, synthetisch, keine echte Person).
Genutzt für Speech-to-Speech von Bergers Satz in F001 v2 Clip 4 (`clip4_fix2.mp4`), Pegel auf −14,5 LUFS angeglichen.

## F005: Proben Gabi und Jonas (21.12.2026, eleven_v3 mit Akzent-Tag)

| Figur | Datei | Stimme | voice_id |
| --- | --- | --- | --- |
| gabi | try1 | Barbel | `2u6kiLUHZQyWv9FSjahn` |
| gabi | try2 | Oma Elisabeth | `nztoarMvjgs3c0c5DINJ` |
| gabi | try3 | Elinor | `gDQfVolj9RbmXgumLcOq` |
| jonas | try1 | Julian | `Eg3QT8irxkeRRCznvYga` |
| jonas | try2 | Erik Johannsen | `Fftx7E5hQ0N8c7dfdNpd` |
| jonas | try3 | Lukas | `sTlMSV9zhpLv0mgNspFe` |

Dateien: `<figur>/el_v3_try<n>.mp3`. Jonas ohne Akzent-Tag neu erzeugt (RP: kein Dialekt), dann verpeilt (chill_try1..5).

**Festgelegt F005 (RP, 21.12.2026):** Gabi = `gabi/voice_ref.mp3` (Kopie von `el_v3_strong_barbel.mp3`, Bärbel `2u6kiLUHZQyWv9FSjahn`, eleven_v3, starkes Kölsch). Jonas = `jonas/voice_ref.mp3` (Kopie von `chill_try1.mp3`, Ole `p7FTKB9DAMyyHRrRupXc`, eleven_v3, verpeilt, kein Dialekt).

## Sophie (21.12.2026)

Bild: `sophie/master.png` = `master_v1.png` (Wahl RP), `sophie/sheet.png`. Stimmproben eleven_v3, Text „[strong Bavarian German accent] … Du, hast du Samstag Zeit? I bräucht di. Zieh wos Bequems o. Vertrau mir. … Mei. San die Bleame für d' Umzugskistn?“:

| Datei | Stimme | voice_id | Whisper-Check |
| --- | --- | --- | --- |
| `sophie/voice_try1.mp3` | Bettina Bayrisch (Library, bavarian) | `1kRkkTk6CySAmbtAq5Qe` | alles verständlich, „Bläme“, „Mai“ hörbar bairisch |
| `sophie/voice_try2.mp3` | Anna, Expressive (Library, bavarian) | `Ah5UjbC5d1A2iCl9Lbe7` | letzter Satz verwaschen |
| `sophie/voice_try3.mp3` | Klara, Energetic (Library, standard + Tag) | `t4AkGs3ddjtlBkzxszFo` | verständlich, bairisch hörbar, energischer |

**Festgelegt (RP, 21.12.2026):** Sophie = `sophie/voice_ref.mp3` (Kopie von `voice_try1.mp3`, Bettina Bayrisch `1kRkkTk6CySAmbtAq5Qe`, eleven_v3, Tag „[strong Bavarian German accent]“).
