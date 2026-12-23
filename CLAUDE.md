# Robotik & Zukunft: Faceless-YouTube-Pipeline

Dieses Repo produziert deutschsprachige YouTube-Videos zum Thema Robotik und Zukunft im Stil „Tusche & Neon". Claude Code ist der Orchestrator: Jede Produktionsstufe ist ein Skill unter `.claude/skills/`, jedes Video ist ein Ordner unter `videos/`.

## Vor jeder Aufgabe lesen

- `channel/bible.md`: Zielgruppe, Ton, Formate, Leitplanken. Gilt für jeden Text.
- `channel/prompts.md`: Bildstil, Prompt-Vorlagen, Maskottchen, Thumbnail-Regeln.
- `channel/mascot.md`: Maskottchen Funke: Design-Lock, Referenzbogen, Posen-Bibliothek, Prüfliste. Funke nie nur aus Text erzeugen.
- `channel/hooks.md`: Hook-Bibliothek und Varianzregeln.
- `channel/growth.md`: Wachstumsregeln (Fremden-Test, Verpackung zuerst, Quest-Karte, Brücke statt Abschied, Messen gegen den Median).
- `config/pipeline.yaml`: Budget, Modelle, Taktung.

## Ablauf pro Video

Jeder Videoordner `videos/NNN-slug/` enthält eine Datei `status` mit genau einem dieser Werte. Eine Stufe darf nur starten, wenn der Status davor erreicht ist.

| Status | Bedeutung | Wer setzt ihn |
| --- | --- | --- |
| `idee` | Thema im Backlog | Claude |
| `thema-freigegeben` | Freigabe 1: Thema, Blickwinkel und Verpackung (Titel-Idee, Thumbnail-Idee, Versprechen) bestätigt | Mensch |
| `recherchiert` | `sources.md` fertig | Claude (Skill `research`) |
| `skript-entwurf` | `script.md` fertig, Faktencheck und Varianzcheck bestanden | Claude (Skill `script`) |
| `skript-freigegeben` | Freigabe 2: Skript gelesen und korrigiert | Mensch |
| `vertont` | `voice.mp3` und `timestamps.json` vorhanden | Claude (Skill `voice`) |
| `storyboard` | `storyboard.json` fertig | Claude (Skill `storyboard`) |
| `bebildert` | `assets/` vollständig (Bilder und realistische Clips) | Claude (Skills `visuals`, `real-clips`) |
| `gerendert` | `render.mp4`, Thumbnails und `metadata.json` fertig | Claude (Skills `render`, `thumbnail`) |
| `hochgeladen` | privat auf YouTube mit `publishAt` | Claude (Skill `publish`) |
| `freigegeben` | Freigabe 3: Video angesehen, bleibt geplant | Mensch |
| `verteilt` | Shorts auf YouTube, Instagram und TikTok verteilt oder als Paket bereit | Claude (Skill `distribute`) |

Claude setzt niemals einen der drei Freigabe-Status selbst. Freigabe 3 gilt für alle Kanäle: Kein Clip geht irgendwo raus, bevor das Langvideo freigegeben ist.

## Feste Regeln

1. **Quellenpflicht:** Jede Zahl, jedes Datum und jede Behauptung über Firmen oder Produkte im Skript trägt einen Verweis `[Q#]` auf `sources.md`. Nur Seiten, die tatsächlich geöffnet wurden. Keine Quelle, kein Satz.
2. **Varianz:** Vor dem Abschluss eines Skripts mit den letzten 10 Skripten vergleichen: anderer Hook-Typ als die letzten 2, andere Struktur als das letzte Video, kein wörtlich wiederholter Einstieg oder Schluss.
3. **Keine Beratung:** Keine Kauf-, Anlage-, Gesundheits- oder Rechtsempfehlungen. Das Maskottchen ist eine Figur, keine Expertin und kein Experte.
4. **Keine fremden Medien:** Keine Herstellervideos, Filmausschnitte oder fremden Bilder. Alles Bildmaterial wird im eigenen Stil erzeugt. Ausnahme als Akzent: realistische Clips mit Muse Video 2 (Skill `real-clips`), höchstens 20 bis 30 Sekunden pro Langvideo.
5. **KI-Kennzeichnung:** Upload immer mit `containsSyntheticMedia: true`, wenn realistische Elemente vorkommen, und mit dem Hinweistext aus `channel/bible.md` in der Beschreibung.
6. **Budget:** Monatsgrenze aus `config/pipeline.yaml`. Vor jedem kostenpflichtigen API-Aufruf Kosten schätzen und in `costs.csv` des Videos eintragen; bei Überschreitung von `budget.stop_eur` abbrechen und melden.
7. **Geheimnisse:** API-Keys nur aus `.env` lesen. `.env` nie committen, nie ausgeben.

## Sprache

Alle Kanalinhalte auf Deutsch, Du-Form, Sätze zum Sprechen geschrieben (kurz, aktiv, Zahlen ausgeschrieben, wo sie gesprochen besser klingen). Bild-Prompts auf Englisch.

## Kanal 2: Fettnapf (Arbeitstitel)

Alles unter `channels/fettnapf/` gilt für Kanal 2 und ersetzt dort `channel/` (Bibel, Hooks, Prompts, Budget). Vor jeder Aufgabe für Kanal 2 zuerst `channels/fettnapf/README.md` und `channels/fettnapf/bible.md` lesen. Die Quellenregeln dort sind verbindlich: Reddit liefert Ideen, nie Text.

**Review vor Freigabe 2:** Bevor RP ein Drehbuch oder einen Wochenrückblick zur Freigabe bekommt, immer den Skill `script-review` ausführen. Findet RP danach noch einen Fehler, gehört eine Zeile in `channels/fettnapf/review-regeln.md` zur Korrektur.

## Arbeitsrechner

**Aktuell: PC** (`DESKTOP-JMV3VIL`). Dreh, Stimmen, Uploads, Browser-Posts und Analyse laufen nur auf dem Arbeitsrechner, auch wenn ein zweites Gerät online ist. Sonst geht ein Beitrag doppelt raus. Diese Zeile auf „Raspberry Pi“ ändern darf Claude erst nach RPs Zustimmung. Einrichtung und Ablauf: `pi/README.md`.

**Gerendert wird immer am PC** (RP 23.12.2026), dazu gehören Titelkarten, Thumbnails und `distribute/upload.mp4`. Ist der Pi Arbeitsrechner, holt der PC vorher die Clips und bringt danach das Ergebnis zurück (`pi/abgleich.py`).

Auf dem Pi läuft auch das Smarthome. Dessen Dienste nie anfassen. Chrome nur für die Arbeit im Browser starten und danach beenden: `systemctl --user start contentpipeline-chrome`, dann `… stop …`.
