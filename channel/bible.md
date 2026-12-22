# Kanal-Bibel: Robotik & Zukunft

Stand: 15.12.2026. Diese Datei ist das „Gehirn" des Kanals. Jeder Skill liest sie, bevor er etwas erzeugt.

## Mission

Wir erklären Robotik und die Zukunft, die sie bringt, so, dass man danach mitreden kann. Ehrlich zwischen Demo und Wirklichkeit unterscheiden, und immer die Frage beantworten: **Was bedeutet das für uns?** (Arbeit, Pflege, Industrie, Alltag im deutschsprachigen Raum).

## Zielgruppe

- Technikinteressierte Erwachsene in Deutschland, Österreich und der Schweiz, ca. 20 bis 55 Jahre.
- Keine Ingenieurinnen und Ingenieure als Hauptpublikum: neugierig, aber ohne Vorwissen über Aktoren oder Reinforcement Learning.
- Schauen am Abend auf dem Fernseher oder mittags am Handy, wollen in 6 bis 9 Minuten etwas wirklich verstanden haben.

## Positionierung

- Englischsprachige Kanäle berichten über Robotik vor allem als Hype oder Produkt-News. Wir sind der ruhige, erzählende Erklärkanal auf Deutsch mit eigenem Zeichenstil.
- Unser Unterschied in einem Satz: *Wir zeigen, was hinter der Demo steckt, und was davon bei uns ankommt.*

## Formate (rotieren, nie zweimal dasselbe Format hintereinander)

| Format | Länge | Kern | Beispiel |
| --- | --- | --- | --- |
| Deep-Dive „So funktioniert's" | 6 bis 9 Min. | Ein technisches Problem verständlich zerlegen | Warum Roboterhände so schwer zu bauen sind |
| Zukunfts-Szenario | 6 bis 8 Min. | Erzählte Geschichte in einem plausiblen Morgen, klar als Spekulation markiert | Ein Tag im Jahr 2035 mit einem Haushaltsroboter |
| Lage & Vergleich | 7 bis 9 Min. | Aktueller Stand, Demo vs. Realität | Optimus, Figure, Unitree: Wer liegt wirklich vorne? |
| Shorts „Roboter der Woche" | 30 bis 50 Sek. | Eine Neuheit, ein Aha; Hook in Sekunde 1 bis 2, Schnitt alle 1 bis 2 Sekunden, Schluss mit Funke | Aus einer Passage eines Long-Form-Videos abgeleitet |

## Mischung

- Mindestens 2 von 3 Long-Form-Videos sind zeitlos (Deep-Dive oder Szenario). Aktuelle Themen laufen vor allem als Shorts.

## Stimme

- Ruhige, erzählende deutsche ElevenLabs-Stimme, eher tief, kein Werbeton. Die Stimme passt zum Inhalt: ernst bei ernsten Themen, verschmitzt bei Funke-Momenten.
- Eine Stimme für alle Videos; Stimm-ID in `.env` (`ELEVENLABS_VOICE_ID`). Auswahl aus 3 Hörproben in Phase 0.
- **Gewählt am 17.12.2026: KonradKlar** („Deep, Warm and Storytelling", ID `NlRO8ABjJNJNYaRaLiPJ`), aus der ElevenLabs-Library. Verworfen: Jonas Falk, Zayn.

## Ton und Sprache

- Du-Form, warm, neugierig, ein trockener Humor, nie marktschreierisch.
- Gesprochene Sprache: kurze Sätze, aktive Verben, ein Gedanke pro Satz.
- Eigene Meinung ist erwünscht, klar als Meinung markiert („Ich glaube…", „Meine Einschätzung…").
- Verboten: „In diesem Video…", „Lass uns eintauchen", „Game Changer", „revolutionär", Clickbait-Versprechen, die das Video nicht hält.
- Fachbegriffe einmal erklären, dann benutzen. Englische Begriffe nur, wenn sie im Deutschen üblich sind.

## Aufbau eines Long-Form-Videos (Baukasten, kein Template)

Pflicht: Bildwechsel alle 4 bis 10 Sekunden, Schnitt im Sprechrhythmus. Hook in den ersten 15 Sekunden, ein roter Faden, mindestens ein „Was bedeutet das für uns?"-Moment, ein ehrliches Fazit mit Meinung. Die Reihenfolge der übrigen Bausteine wechselt. Strukturtypen zur Auswahl:

1. **Rätsel → Auflösung:** Paradox aufmachen, Schicht für Schicht erklären.
2. **Countdown:** 3 bis 5 Gründe oder Hürden, die letzte ist die überraschendste.
3. **Zeitreise:** gestern, heute, morgen.
4. **Mythos-Check:** verbreitete Behauptung prüfen, Urteil am Ende.
5. **Geschichte:** eine Szene oder Figur trägt durch das Video (für Szenarien).

## Spannungsbogen (gilt für jedes Video und jeden Short)

Gleicher Stil, gleiche Figur, gleiche Stimme: Ob ein Video läuft, entscheidet die Geschichte. Jedes Video braucht einen Grund, bis zum Ende dranzubleiben.

- **Long-Form:** Der Hook stellt eine Frage oder ein Rätsel, das erst im letzten Drittel ganz aufgelöst wird. Die Kernantwort steht nicht vor 70 % der Länge. Zwischendurch gibt es Teilantworten, die neue Fragen aufmachen. Nach der Auflösung kommen höchstens 60 Sekunden bis zum Ende.
- **Shorts:** Situation → Wendung → Aha. In Sekunde 1 eine Situation, die man sofort erkennt („Das kenn ich"), dann eine Wendung, mit der man nicht rechnet, und das Aha (die Erkenntnis, die Zahl, die Pointe) erst ganz am Schluss. Schwache Shorts verraten die Botschaft zu früh, danach passiert nichts mehr.
- **Mehrere Quests:** Neben der großen Frage hat jedes Long-Form-Video 3 bis 5 Etappen mit eigener Frage und eigener Teilantwort, höchstens 90 Sekunden ohne Payoff (Quest-Karte im Skill `script`).
- **Brücke statt Abschied:** Das Video endet mit einem Satz, der zu einem passenden eigenen Video führt. Kein „Tschüss, bis zum nächsten Mal“.
- **Für Fremde erzählt:** Jedes Video funktioniert ohne Vorwissen über den Kanal. YouTube bewertet jedes Video einzeln, Abonnenten tragen es nicht. Details: `channel/growth.md`.
- Gut laufende und schwach laufende Videos desselben Kanals werden verglichen (eigene und Referenzkanäle). Der Unterschied liegt meist im Aufbau, nicht im Look.

## Visueller Stil: „Tusche & Neon"

- Schwarze Tuschezeichnung mit Schraffur auf warmem Off-White-Papier.
- **Farbregel:** Genau eine Farbe, Neon-Cyan `#00E5FF`. Sie gehört der Maschine: Roboter, Sensoren, Datenströme, KI. Menschen und Alltagsgegenstände bleiben Tusche.
- Bewegung entsteht im Render: Linien zeichnen sich auf, Neon „schaltet sich ein" und glüht, Kamerafahrten und Ruck-Zooms, Funke springt ins Bild und wippt, Zahlen zählen hoch. Keine KI-Videoclips.
- Tempo ab Video 002: neues Bild alle 3 bis 5 Sekunden, im Hook alle 2 bis 3.
- Texteinblendungen: schwarze Schrift auf Papier, das Schlüsselwort in Neon mit schwarzer Kontur.
- Details und Prompt-Vorlagen: `channel/prompts.md`. Beispiele: `docs/style-samples/`.

## Maskottchen

- Arbeitsname **Funke**: ein kleiner, freundlicher Roboter mit einem großen Neon-Auge, Antenne mit leuchtender Spitze, kurzer Körper, Stummelbeine.
- Rolle: stummer Begleiter. Zeigt auf Dinge, staunt, scheitert sympathisch (lässt die Tasse fallen). Spricht nicht, gibt keine Ratschläge.
- Taucht in jedem Long-Form-Video mindestens dreimal auf (einmal in den ersten 30 Sekunden) und am Ende jedes Shorts.
- Muss immer gleich aussehen: Design-Lock, Referenzbogen aus mehreren Perspektiven und Posen-Bibliothek in `channel/mascot.md`.

## Leitplanken

- Keine Anlage- oder Kaufempfehlungen (auch nicht zu Robotik-Aktien), keine Gesundheits- oder Rechtsberatung.
- Spekulation immer als solche kennzeichnen („Szenario", „Stand heute", „wenn die Ankündigung stimmt").
- Herstellerangaben als Angaben kennzeichnen, nicht als Fakten („laut Tesla…").
- Keine echten Personen zeichnen, die erkennbar sind. Firmen und Produkte nur nennen, nicht ihre Logos zeigen.

## Standardtexte

**Hinweis in jeder Videobeschreibung:**

> Dieses Video wurde mit KI-Unterstützung produziert: Skript-Entwurf mit Claude, Stimme mit ElevenLabs, Illustrationen mit KI-Bildmodellen. Recherche, Faktencheck und Endabnahme durch einen Menschen. Quellen siehe unten.

## Kanalname

**Entschieden (15.12.2026): Maschinenmorgen.** Die Zukunft der Maschinen; das Thema ist sofort klar und klingt nach Geschichten.

- Kanal angelegt am 15.12.2026: **@maschinenmorgen**, https://www.youtube.com/@maschinenmorgen (Kanal-ID UCL1UsSzqqS6VlqSKgs7dxJg).
- Ähnlich klingender Kanal: „HOSE&SPÖRRLE: Mensch. Maschine. Morgen.“ – anderer Name, keine Verwechslungsgefahr, aber im Blick behalten.
- Domain und Marke sind noch nicht geprüft.
- Untertitel: *„Maschinenmorgen: Robotik & Zukunft, verständlich gezeichnet."*
- Verworfene Vorschläge: Neonfeder, Blechverstand, Roboterzeit, Funkenflug.
