# Maskottchen „Funke": Figurenbibel und Konsistenz

Funke muss in jedem Video sofort wiedererkennbar sein. Der Stiltest vom 15.12.2026 zeigt das Problem: Mit einer reinen Textbeschreibung kam Funke in Szene 5 brauchbar heraus, in Szene 10 dagegen gar nicht (zwei fremde Kastenroboter). Ein Bildmodell erfindet die Figur bei jedem Aufruf neu. Deshalb gilt:

> **Funke wird nie nur aus Text erzeugt.** Jede Funke-Darstellung entsteht entweder aus der freigegebenen Posen-Bibliothek oder mit den Referenzbildern aus `channel/mascot/` als Bildeingabe.

## 1. Feste Merkmale (Design-Lock)

Diese Merkmale sind verbindlich. Weicht ein Bild in einem Punkt ab, wird es verworfen.

| Merkmal | Festlegung |
| --- | --- |
| Kopf | Abgerundetes Rechteck, breiter als hoch (etwa 4:3), mit Kreuzschraffur. Der Kopf ist das größte Teil der Figur. |
| Gesicht | Ein waagerechtes Neon-Cyan-Visier über fast die ganze Kopfbreite. Darin **genau ein** rundes Auge: schwarzer Ring, schwarze Pupille, ein weißer Lichtpunkt. |
| Antenne | Eine dünne, gerade Antenne oben rechts auf dem Kopf, mit Neon-Cyan-Kugel an der Spitze. |
| Körper | Kleiner, aufrechter Kasten, schmaler als der Kopf, mit Kreuzschraffur. Keine Knöpfe, keine Aufschriften. |
| Arme | Zwei dünne Strich-Arme mit runden Fäustlingen, keine einzelnen Finger. |
| Beine | Zwei kurze, gerade Strich-Beine mit kleinen flachen Füßen. |
| Proportionen | Kopf etwa 45 % der Gesamthöhe, Körper 25 %, Beine 30 %. Kopf und Antenne zusammen etwas höher als Körper und Beine. |
| Größe in der Welt | Reicht einem erwachsenen Menschen bis zum Knie. |
| Farbe | Nur Tusche. Neon-Cyan **ausschließlich** auf Visier und Antennenspitze. |
| Nicht erlaubt | Zweites Auge, Mund, Augenbrauen, Kleidung, Werkzeuge am Körper, Räder, Ketten, Farbe am Körper. |

Gefühle zeigt Funke ohne Mund. Das Auge ändert die Größe (staunt), wird zum Strich (zufrieden) oder zum Halbkreis (traurig). Dazu kommen Körperhaltung und Tusche-Effektlinien (Schweißtropfen, Schreckstriche, kleine Sterne).

## 2. Referenzbogen (Model Sheet)

Ja, dafür braucht es eine Bildvorlage aus mehreren Perspektiven. Sie liegt in `channel/mascot/` und wird bei jeder Funke-Szene als Referenz mitgegeben.

| Datei | Inhalt |
| --- | --- |
| `master.png` | Das freigegebene Ur-Bild: Funke von vorne, neutral, ganzer Körper, leerer Papierhintergrund. Alles andere wird davon abgeleitet. |
| `turnaround.png` | Ein Bogen mit fünf Ansichten nebeneinander, gleiche Größe, gleiche Grundlinie: vorne, ¾ links, Seite links, hinten, ¾ rechts. |
| `view_front.png`, `view_34.png`, `view_side.png`, `view_back.png` | Die Ansichten einzeln zugeschnitten, damit pro Szene die passende Perspektive als Referenz gewählt werden kann. |
| `expressions.png` | Fünf Ausdrücke, nur Kopf: neutral, staunt, freut sich, erschrickt, traurig. |
| `poses/*.png` | Die Posen-Bibliothek (siehe 4), freigestellt mit transparentem Hintergrund. |
| `mascot.yaml` | Versionsnummer, Freigabedatum, verwendetes Modell und Prompts, mit denen die Bilder entstanden sind. |

### So entsteht der Referenzbogen (einmalig, Phase 0)

1. **Entwürfe:** 8 bis 12 Funke-Varianten aus der Beschreibung oben erzeugen (Stil-Präfix + Design-Lock). Kosten: unter 0,20 $.
2. **Freigabe 1 (Mensch):** Du wählst einen Entwurf. Er wird `master.png`. Kleine Fehler werden von Hand oder per Edit-Modell korrigiert, bis jedes Merkmal aus Abschnitt 1 stimmt.
3. **Ansichten ableiten:** Mit einem Edit-Modell, das Referenzbilder annimmt, und `master.png` als Eingabe die Ansichten und Ausdrücke erzeugen. Pro Ansicht mehrere Versuche, die beste behalten.
4. **Freigabe 2 (Mensch):** Du prüfst den ganzen Bogen nebeneinander. Erst dann ist er gültig und bekommt in `mascot.yaml` die Version `1.0`.
5. **Einfrieren:** Ab dann ändert niemand den Bogen stillschweigend. Eine Änderung am Aussehen heißt neue Version, erneute Freigabe 2 und ein Eintrag in `mascot.yaml`.

## 3. Funke in Videos: zwei Wege

### Weg A: Posen-Bibliothek, Standard für etwa 80 % der Auftritte

Funke wird **nicht** in die Szene hineingeneriert. Er ist eine fertige, freigestellte Figur, die der Render (Remotion) über das Szenenbild legt. Das Szenenbild entsteht ohne Funke und mit freiem Platz für ihn.

- Vorteil: 100 % gleiches Aussehen, keine Bildkosten pro Auftritt, kein Ausschuss.
- Bewegung im Render: hereinlaufen (Wackeln), Antenne blinkt, Auge wird groß, kleine Sprünge.
- Passt für: zeigen, staunen, winken, nicken, erschrecken, am Ende jedes Shorts.

Start-Bibliothek, 12 Posen: steht neutral, winkt, zeigt nach links, zeigt nach rechts, staunt, erschrickt, freut sich (Arme hoch), denkt nach (Fäustling am Kopf), sitzt auf der Kante, läuft (2 Phasen), traurig, hält ein leeres Schild (Text kommt im Render darauf).

### Weg B: Szene mit Referenz, für echte Interaktion

Wenn Funke etwas in der Szene anfasst oder mit anderen Figuren spielt (Tasse fallen lassen, neben einem großen Roboter stehen), wird das Bild mit einem Edit- oder Referenzmodell erzeugt:

- Eingabe immer: `master.png` + die Ansicht, die zur Szene passt (`view_34.png` für die meisten Szenen) + bei Bedarf `expressions.png`.
- Prompt: Stil-Präfix + Szene + Funke-Beschreibung aus `channel/prompts.md` + „exactly as in the reference images".
- Pro Bild höchstens eine Funke-Figur und höchstens ein weiterer Roboter. Zwei ähnliche Roboter verwechselt das Modell, das war der Fehler in Szene 10.
- Kosten laut `channel/prompts.md`: etwa 0,025 $ pro Bild bei 1920×1080.

#### Option: Higgsfield Soul 2 für Weg B

Laut Higgsfield-API (Stand 15.12.2026, noch nicht selbst getestet) gibt es zwei passende Werkzeuge:

| Werkzeug | Was es macht | Kosten | Status |
| --- | --- | --- | --- |
| Soul 2 „Image to Image" | Neues Bild aus `master.png` bzw. einer Ansicht plus Szenen-Prompt | wie Text-to-Image: 0,0032 $/Bild (720p), 0,0057 $ (1080p) | **zuerst testen** |
| Soul ID (`custom_reference_id`, `custom_reference_strength`, Standard 1.0, im Endpunkt `higgsfield-ai/soul/v2/standard`) | Auf Funke trainierte Figur, die bei jedem Bild mitgegeben wird | einmalig 2,50 $ pro Training | **nur nach Freigabe**; Soul ID ist auf echte Personen ausgelegt, ob es mit einer gezeichneten Roboterfigur funktioniert, ist offen |

Reihenfolge: erst Image-to-Image mit `master.png` gegen FLUX 2 Edit testen (dieselben 5 Funke-Szenen). Ein Soul-ID-Training wird nur gestartet, wenn du es ausdrücklich freigibst.

## 4. Konsistenzprüfung pro Funke-Bild (Weg B)

Ein Bild wird nur verwendet, wenn alle Punkte stimmen. Sonst neu erzeugen (höchstens 2 Versuche), danach auf Weg A ausweichen.

1. Genau ein Auge, rund, im Neon-Visier.
2. Antenne oben rechts, Neon-Kugel an der Spitze.
3. Kopf breiter als hoch und größer als der Körper.
4. Strich-Arme mit Fäustlingen, Strich-Beine.
5. Neon nur auf Visier und Antennenspitze.
6. Kein Mund, keine zweite Figur, die wie Funke aussieht.

Die Prüfung macht Claude beim Bebildern und schreibt das Ergebnis pro Bild in `storyboard.json` (`mascot_check: ok` oder die Abweichung). Im Zweifel entscheidet der Mensch bei Freigabe 3.

## 5. Einsatzregeln

- Mindestens drei Auftritte pro Long-Form-Video, einer davon in den ersten 30 Sekunden. Am Ende jedes Shorts.
- Im Skript steht jeder Auftritt als `[FUNKE: Pose oder Handlung]`. Bei Weg A wird eine Pose aus der Bibliothek genannt, z. B. `[FUNKE: zeigt nach rechts]`. Bei Weg B steht `[FUNKE-SZENE: …]`.
- Funke spricht nie, gibt keine Ratschläge und ist keine Expertin und kein Experte.

## Nächste Schritte

1. Entwürfe erzeugen und `master.png` auswählen (Freigabe 1).
2. Testen, welches Modell Referenzbilder am treuesten umsetzt: FLUX 2 Edit (fal.ai) oder Higgsfield Soul 2 Image-to-Image. Je Modell dieselben 5 Funke-Szenen mit `master.png` als Referenz.
3. Referenzbogen und 12 Posen erzeugen, freistellen und freigeben (Freigabe 2).
