# Prüfregeln für Drehbücher (Review-Agent)

Stand: 22.12.2026. Diese Liste arbeitet der Agent `script-reviewer` ab, bevor ein Drehbuch bei RP landet. Ablauf: Skill `script-review`. Was sich zählen lässt, prüft vorher `scripts/script_lint.py`, hier steht nur, was Urteil braucht.

**Schwere:** **B** = Blocker, muss vor RP behoben sein. **H** = Hinweis, der Autor entscheidet. Jede Regel wird mit *erfüllt*, *verletzt* oder *nicht anwendbar* beantwortet, ohne Punktzahl.

## A. Versteht man es?

Maßstab ist jemand, der den Kanal nicht kennt, einmal schaut und nicht zurückspult.

| Nr. | S | Regel | Woher |
| --- | --- | --- | --- |
| A1 | B | Die Geschichte lässt sich allein aus Bild, Untertiteln und Einblendungen richtig nacherzählen. Was nur im Überblick oder in `idea.md` steht, zählt nicht. | F005: „Die Story wirkt merkwürdig“ |
| A2 | B | Der Moment, an dem die Pointe hängt, ist sichtbar **und** wird gesagt oder eingeblendet. Fällt eine einzelne Geste im Clip aus, bleibt die Pointe verständlich. | F005: Karte schien zweimal gelesen |
| A3 | B | Bei jedem Zeitsprung steht eine Zeitangabe im Bild. Ohne Zeitsprung keine. Rückblenden sind als solche erkennbar. | F006, RP 22.12. |
| A4 | B | Ungewöhnliche Zustände (schlafwandelt, verkleidet, Aufnahme statt Szene) erkennt man ohne Ton in einer Sekunde. | F006 |
| A5 | H | Beim ersten Auftritt jeder Figur steht ein Namensschild mit Rolle, wenn die Rolle für die Pointe wichtig ist. Es verrät den Twist nicht. | F005 |
| A6 | B | Kein Vorwissen aus anderen Folgen nötig. | `bible.md` |

## B. Stimmt die Geschichte in sich?

| Nr. | S | Regel | Woher |
| --- | --- | --- | --- |
| B1 | B | Für jede Figur ist klar, **woher** sie weiß, was sie weiß, und warum sie Zugang hat (Handy, Kamera, Schlüssel, Raum). | F006: „Hat er auch Zugriff auf die Kamera?“ |
| B2 | B | Zeiten, Wochentage, Mengen und Dauern passen zueinander, in Dialog, Einblendung und Überblick. | F006, F009 |
| B3 | B | Requisiten, Kleidung und Positionen passen von Clip zu Clip. Jede Änderung ist gezeigt oder erklärt. Blickrichtungen stimmen über den Schnitt. Jedes Requisit ist in jedem Clip, in dem es vorkommt, wortgleich beschrieben (Farbe, Form, Verpackung); nach dem Dreh zusätzlich Abgleich der fertigen Clips laut README. | Continuity-Praxis, F005 |
| B4 | B | Figuren reagieren auf das, was gerade passiert ist, und jede Handlung hat einen erkennbaren Grund. | F005 |
| B5 | B | Anschluss an andere Folgen: Beziehungsstand und Wohnsituation passen zum geplanten Sendetermin. | F006 bis F009 |
| B6 | H | Eine Figur spielt nie plötzlich eine andere Rolle als in früheren Folgen. | F002: Gabi als Sophies Mutter |

## C. Kann Muse das drehen?

Der Prompt ist das Einzige, was das Videomodell sieht. Jeder Clip wird einzeln erzeugt.

| Nr. | S | Regel | Woher |
| --- | --- | --- | --- |
| C1 | B | Jeder Prompt ist vollständig. Kein Verweis auf andere Clips, Fassungen oder den deutschen Text. | F006: „Keine Querverweise“ |
| C2 | B | Deutsche Beschreibung, Dialogtabelle und englischer Prompt sagen dasselbe. | F006: „Steht das auch so in der Drehanweisung?“ |
| C3 | B | Wer steht wo, schaut wohin, hält was in welcher Hand: im Prompt festgelegt. Gibt es ein Gerät oder Schlüsselobjekt, steht dort, wie viele es gibt und wer es hält. Höchstens eine Handaufgabe pro Figur und Clip; zwei Hände an zwei Orten (Handy und Schalter, Glas und Tür) nur mit „exactly two hands“ und eigenem Takt. | F006 Clip 3, F010 Clip 4 |
| C4 | B | Höchstens zwei Figuren pro Clip. Wer erwähnt wird, aber nicht im Bild ist, ist ausdrücklich ausgeschlossen. | `prompts.md` |
| C5 | H | Eine Handlung pro Clip, höchstens ein Positionswechsel. Mehr als zwei Schritte sind in Takte mit Sekunden geteilt und passen in die Länge. | F005 Clip 3, F006 |
| C11 | B | Zwei Clips direkt hintereinander haben nie dieselbe Kameraeinstellung: entweder ein Take am Stück (bis 12 s) oder ein sichtbarer Wechsel der Einstellung am Schnitt. | RP 23.12., F011 |
| C6 | H | Gefühle sind als sichtbare Handlung beschrieben („Grinsen verschwindet, Augen werden groß“), nicht nur als Adjektiv. | Prompt-Praxis |
| C7 | B | Kein lesbarer Text im Prompt verlangt. Schrift, Zettel, Displays und Uhrzeiten kommen aus dem Render. | `prompts.md` |
| C8 | H | Licht passt zur Tageszeit der Zeitangabe. | Continuity-Praxis |
| C9 | H | Riskante Elemente (Spiegel, viele Hände, Menschenmengen, exaktes Fangen oder Fallen) sind nötig, nicht nur Deko. | Prompt-Praxis |
| C10 | H | Wer spricht, hat den Mund frei und das Gesicht zur Kamera. Sonst wird der Satz vernuschelt oder nicht lippensynchron. | F006 Clip 1: Panzertape zwischen den Zähnen |

## D. Trägt der Aufbau?

| Nr. | S | Regel | Woher |
| --- | --- | --- | --- |
| D1 | B | Das erste Bild ist mitten im peinlichen Moment und ohne Ton in einer Sekunde klar. | `bible.md` |
| D2 | B | Hook-Text, Namensschild und Setup verraten den Twist nicht. | F007 alt: „Die neue Hausbesitzerin …“ |
| D3 | H | Der Hook-Text wiederholt nicht den ersten gesprochenen Satz und verspricht nichts, was das Video nicht hält. | `bible.md` |
| D4 | B | Der Twist ist vor der Mitte vorbereitet, wirkt dort harmlos und ist in einem Satz erklärbar. | `twists.md` |
| D5 | H | Der Twist sitzt bei 65 bis 85 % der Länge, danach höchstens 5 Sekunden. | `twists.md` |
| D6 | H | Kein Satz und kein Clip, den man ohne Verlust streichen könnte. | RP: 18 bis 25 s |
| D7 | H | Das letzte Bild oder der letzte Satz führt ins Startbild zurück, und der behauptete Loop funktioniert wirklich. | RP 22.12. |
| D8 | H | Die letzte Pointe ist die stärkste, kein müder Nachklapp. | F004: „knallt noch nicht so richtig“ |
| D9 | H | Kein Standbild, kein Endtext. Frage und Teilen-Einladung stehen im angepinnten Kommentar und passen zur Folge. Ausnahme: Specials. | `bible.md` |

## E. Klingen die Figuren richtig?

| Nr. | S | Regel | Woher |
| --- | --- | --- | --- |
| E1 | B | Dialekt, Marotten und Aussehen wie in `cast.md`. Jonas spricht nie Dialekt. | RP 21.12. |
| E2 | H | Lautschrift bleibt verständlich, höchstens ein bis zwei Dialektmerkmale pro Satz. Kein verschluckbares Kurzwort am Satzende. | F002: „Bequems o“, F001: „Buchstaba“ |
| E3 | H | Der Witz liegt in dem, was die Figur tut, und klingt gesprochen, nicht geschrieben. Keine Erklärsätze. | `bible.md` |
| E4 | H | Trägt ein Wort die Pointe, steht die Betonung im Prompt. | F004: betontes „DAS“ |

## F. Leitplanken

| Nr. | S | Regel | Woher |
| --- | --- | --- | --- |
| F1 | B | Alle Leitplanken und Quellenregeln aus `bible.md` sind eingehalten. Dialekt, Körper und Kleidung sind nie die Pointe. | `bible.md` |
| F2 | B | Sophie ist attraktiv, nie explizit. | RP 21.12., `cast.md` |
| F3 | B | Keine echten Marken, Personen oder Orte, auch nicht in Requisiten. | `bible.md` |
| F4 | H | Serie, Themenwelt, Hook- und Twist-Typ gleichen nicht der Folge, die davor online geht. Kein Einstieg wie in den letzten 15 Shorts. | `twists.md` |

## Für Wochenrückblicke (`rueckblicke/`)

A, B, D2, D6, D8, E und F gelten genauso. C entfällt, weil nichts neu gedreht wird. Zusätzlich:

| Nr. | S | Regel | Woher |
| --- | --- | --- | --- |
| R1 | B | Mindestens die Hälfte ist neues Material. | `bible.md` |
| R2 | B | Die Erzählung passt zu dem, was in den eingespielten Folgen wirklich passiert, und verrät deren Twist nicht vorher. | R001 |
| R3 | B | Fällt eine optionale Folge weg, stimmen Zahlen, Übergänge und Verweise weiter. | R001 |

## Durchgerutscht

Findet RP nach dem Review noch einen Fehler, kommt er hier hinein, und eine Regel wird ergänzt oder geschärft. So wird die Liste mit jeder Folge besser. Erst schauen, ob eine vorhandene Regel passt, sonst wächst die Liste, bis sie niemand mehr sauber abarbeitet.

| Datum | Folge | Was RP gefunden hat | Regel ergänzt oder geändert |
| --- | --- | --- | --- |
| 23.12.2026 | F011 | Vier Clips mit identischer Einstellung, Sprünge vorprogrammiert | C11 neu, README Regel 4 |
| 23.12.2026 | F001, F005 | Untertitel verraten die Pointe zu früh | README Regel 1: Untertitel erst zum gesprochenen Wort |
| 23.12.2026 | F005 | Duschgel und Karte sehen am Ende anders aus | B3 geschärft, README Regel 2: Abgleich der fertigen Clips |
| 22.12.2026 | F007 Clip 4 | Rote Einblendung „ZIMMER.“ wirkt am Clip-Übergang merkwürdig | Rote Wort-Einblendung nur einmal pro Folge, nur für das Twist-Wort |
| 22.12.2026 | F010 Clip 4 | Sophie hat eine Hand zu viel (Handy in einer Hand, Finger am Schalter) | C3: höchstens eine Handaufgabe pro Figur und Clip |
