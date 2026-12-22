# Anbietertest: Nereo gegen fal.ai

Stand 22.12.2026. Vorbereitet, noch nichts bezahlt und nichts gedreht. Geplant für Januar 2027, wenn der Rabatt bei fal.ai ausgelaufen ist.

**Frage:** Liefert Nereo mit Muse Video 2 dieselben Gesichter, Stimmen und dieselbe Bildqualität wie fal.ai, für rund ein Fünftel des Preises?

## Der Testclip

F001 Clip 1 in der Dialektfassung (`clips/v2/clip1.mp4`, Zugabteil, 12 Sekunden, 9:16).

- Er prüft alles Kritische auf einmal: zwei Figuren, zwei Stimmproben, Berlinerisch und Schwäbisch, lange Dialogzeilen, eine Kamerafahrt.
- Er hängt nicht am letzten Bild eines anderen Clips.
- Prompt, fünf Bilder und zwei Stimmproben sind dieselben wie beim Dreh mit fal.ai. Die Dateien auf dem PC und im Repo stimmen überein (Prüfsummen verglichen).

Gedreht wird **zweimal**, weil auch derselbe Anbieter bei jedem Lauf anders ausfällt. Ein einzelner schlechter Dreh sagt wenig.

## Kosten

| | Nereo | fal.ai Listenpreis |
| --- | --- | --- |
| pro Sekunde | 0,0171 $ | 0,08 $ |
| ein Dreh (12 s) | 0,21 $ | 0,96 $ |
| Test mit zwei Drehs | 0,41 $ | entfällt, Clip ist da |
| Monat nach Plan (ca. 412 s) | ca. 7 $ | ca. 33 $ |

Der Monat ist aus `pipeline.yaml` gerechnet: 3 × 25 s und 2 × 10 s pro Woche, ohne Wochenrückblick.

**Aufladung:** Nereo verlangt mindestens 50 $. Mit Kurs und 19 % MwSt. aus `pipeline.yaml` sind das rund 55 €. **Das liegt über dem Monatsbudget von 50 € und über der Stoppgrenze von 45 €.** RP muss die Aufladung also ausdrücklich als Ausnahme freigeben. Das Skript zählt nur den Verbrauch, nicht die Aufladung. Bei etwa 26 $ Ersparnis im Monat wäre sie nach rund zwei Monaten wieder drin.

## Was RP vorher macht

1. Aufladung von 50 $ freigeben (Ausnahme vom Budget, siehe oben).
2. Konto anlegen: [api.nereo.io/sign-up](https://api.nereo.io/sign-up).
3. Im Profil „Exclude data from training" einschalten, **bevor** etwas hochgeladen wird.
4. Key anlegen ([api.nereo.io/api-keys](https://api.nereo.io/api-keys)) und auf dem PC in `.env` eintragen: `NEREO_API_KEY=...`. Nicht in den Chat.
5. Erst nach Schritt 1 des Ablaufs aufladen, möglichst ohne automatische Nachladung. Unbenutztes Guthaben kann Nereo auf Anfrage erstatten, sobald etwas verbraucht ist, nicht mehr.

## Ablauf

Läuft auf dem PC, dort liegen `.env` und der fal.ai-Clip.

1. `python scripts/nereo_test.py estimate` fragt den aktuellen Preis ab. Kostenlos. Liegt er über 0,04 $ pro Sekunde, abbrechen und neu rechnen.
2. RP lädt auf.
3. `python scripts/nereo_test.py run --take 1`, danach `--take 2`. Kostenpflichtig, nur nach RPs Zustimmung. Bricht über 0,30 $ pro Dreh von selbst ab.
4. `python scripts/nereo_test.py compare --take 1`, danach `--take 2`. Baut ein Video mit fal.ai links und Nereo rechts: erster Durchlauf mit dem Ton von fal.ai, zweiter mit dem von Nereo.
5. RP sieht beide Vergleiche an und füllt den Bogen aus.

Bricht die Verbindung nach dem Start ab: `resume --take N`. **Nie denselben Dreh neu starten**, Nereo erkennt doppelte Aufträge nicht und berechnet beide.

## Bewertungsbogen

Pro Zeile: besser, gleich oder schlechter als fal.ai.

| Kriterium | Worauf achten | Dreh 1 | Dreh 2 |
| --- | --- | --- | --- |
| Tims Gesicht | wie im Referenzbogen, Zahnlücke, blonder Buzzcut, Ohrring | | |
| Bergers Gesicht | silberner Bob, rote Brille an der Kette, Alpaka-Brosche | | |
| Gesichter bleiben stabil | kein Verschwimmen während der Kamerafahrt | | |
| Tims Stimme | klingt wie die Stimmprobe, Berlinerisch hörbar | | |
| Bergers Stimme | klingt wie die Stimmprobe, Schwäbisch hörbar | | |
| Text | alle drei Sätze vollständig, richtige Person spricht | | |
| Lippen | passen zum Ton | | |
| Bildqualität | Schärfe, Hände, kein Flimmern | | |
| Regie | Berger hält inne, Kamera fährt auf sie zu, kein Text im Bild | | |
| Technik | 720 × 1280, 24 Bilder/s, 12 s, Ton (zeigt `compare`) | | |
| Wartezeit | Minuten vom Start bis zum fertigen Clip (`take1.json`) | | |

**Entscheidung:**

- **Wechseln**, wenn mindestens ein Dreh sendefähig ist und Gesichter und Stimmen in keinem Dreh klar schlechter sind.
- **Bei fal.ai bleiben**, wenn eine Figur in beiden Drehs nicht wiederzuerkennen ist, eine Stimme in beiden falsch klingt oder ein Dreh gar nicht ankommt.
- **Dazwischen:** ein dritter Dreh für 0,21 $.

Auch nach einem Wechsel bleibt fal.ai als Reserve eingerichtet, und es wird nie mehr als das Minimum aufgeladen.

## Bekannte Risiken

- **Preis:** als 79 % Rabatt ohne Enddatum ausgewiesen. Vor jeder neuen Aufladung `estimate` laufen lassen.
- **Betreiber:** Die Nutzungsbedingungen nennen weder Firma noch Sitz. Guthaben verfällt nach 365 Tagen, Zahlungen werden grundsätzlich nicht erstattet.
- **Nutzungsrechte:** Die Bedingungen räumen keine ausdrücklichen kommerziellen Rechte an den fertigen Clips ein. Vor einem Wechsel beim Support nachfragen.
- **Uploads sind öffentlich:** Referenzbilder und Stimmproben liegen bei Nereo unter öffentlich lesbaren Adressen und gehen an vorgelagerte Anbieter.
- **Clips sofort sichern:** Nereo verspricht keine dauerhafte Speicherung. Das Skript lädt sie direkt herunter.

## Quellen

Alle am 22.12.2026 geöffnet, nichts davon praktisch getestet:
[Produktseite](https://api.nereo.io/de/models/meta/muse-video-2/text-to-video) · [reference-to-video](https://api.nereo.io/docs/models/meta/muse-video-2/reference-to-video) · [Uploads](https://api.nereo.io/docs/concepts/file-uploads) · [Preisabfrage](https://api.nereo.io/docs/api-reference/estimate) · [Fehler und Wiederholungen](https://api.nereo.io/docs/concepts/errors) · [Abrechnung](https://api.nereo.io/docs/concepts/billing) · [Nutzungsbedingungen](https://api.nereo.io/de/terms-of-service)
