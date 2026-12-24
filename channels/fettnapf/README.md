# Kanal 2: Fettnapf (Arbeitstitel)

Realistische Kurzfilme (18 bis 25 Sekunden) über Fremdschäm-Momente mit Plot-Twist, komplett mit Muse Video 2 erzeugt, im Hochformat für TikTok, YouTube Shorts und Instagram Reels. Dazu kommt sonntags ein Wochenrückblick im Querformat („Tims Wochenbericht“, `rueckblicke/`).

**Parallel online (RP 22.12.2026):** Jede freigegebene Folge geht zum selben Termin auf YouTube, Instagram und TikTok online. Pro Folge liegen dafür bereit: `render.mp4`, das gewählte Thumbnail, `metadata.json` mit Titel, Beschreibung inklusive KI-Hinweis, angepinntem Kommentar und Termin.

Konzept mit Begründungen: Projektdokument „Konzept: Reddit-Storys-Kanal (Fettnäppchen & Plot-Twists)".

Dieser Ordner nutzt dieselben Skripte unter `scripts/` wie Kanal 1 (Stimme, Zeitstempel, Bilder, Render, Upload). Was Kanal 2 anders macht, steht hier:

| Datei | Inhalt |
| --- | --- |
| `bible.md` | Zielgruppe, Ton, Serien, Quellenregeln, Leitplanken. Gilt für jeden Text. |
| `twists.md` | Hook- und Twist-Bibliothek, Varianzregeln, Protokoll |
| `prompts.md` | Bildstil, Prompt-Vorlagen für Hintergründe, Untertitel-Regeln |
| `review-regeln.md` | Prüfregeln des Review-Agenten, wächst mit jeder Korrektur von RP |
| `cast.md` | Figuren-Ensemble mit Referenzbildern unter `cast/`, roter Napf als Running Gag |
| `pipeline.yaml` | Takt, Budget, Modelle für Kanal 2 |
| `style-samples/` | frühere Stilproben (abgelöst durch realistischen Look) |
| `rueckblicke/RNNN-slug/` | ein Ordner pro Wochenrückblick (`script.md`, `status`) |
| `videos/FNNN-slug/` | ein Ordner pro Short (`idea.md`, `script.md`, `status`) |

## Ablauf pro Short

| Status | Bedeutung | Wer setzt ihn |
| --- | --- | --- |
| `idee` | Idee mit Link und Zusammenfassung in eigenen Worten in `idea.md` | Claude (Skill `story-scout`, folgt) |
| `idee-freigegeben` | Freigabe 1: Idee ausgewählt | Mensch |
| `skript-entwurf` | `script.md` fertig, Veränderungs-, Leitplanken- und Varianzcheck bestanden | Claude (Skill `story-script`) |
| `skript-geprueft` | unabhängiger Review-Agent hat das Drehbuch geprüft, kein Blocker offen, `review.md` liegt daneben | Claude (Skill `script-review`) |
| `skript-freigegeben` | Freigabe 2: Skript gelesen und korrigiert | Mensch |
| `vertont` | `voice.mp3` und `timestamps.json` vorhanden | Claude (Skill `voice`) |
| `gefilmt` | alle Muse-Clips erzeugt und geprüft (Figuren-Prüfliste in `cast.md`) | Claude (Skript für Muse-Clips, folgt) |
| `gerendert` | `render.mp4` (1080×1920) und `metadata.json` fertig | Claude (Render, folgt für 9:16-Storys) |
| `freigegeben` | Freigabe 3: Video angesehen | Mensch |
| `verteilt` | auf YouTube, Instagram und TikTok geplant | Claude (Skill `distribute`) |

Kein Drehbuch (`muse.md` oder `script.md`) und kein Wochenrückblick geht ohne Review zu RP, auch wenn Idee und Drehbuch zusammen freigegeben werden. Ändert sich das Drehbuch danach, wird vor dem Dreh noch einmal geprüft (`python3 scripts/script_lint.py --gate <Ordner>`).

## Feste Regeln für Dreh und Render (RP 23.12.2026)

1. **Untertitel und Einblendungen erst zum gesprochenen Wort.** Untertitel erscheinen satzweise ab dem Wort, mit dem der Satz gesprochen beginnt (Zeit aus Whisper, nicht aus dem Drehbuch). Eine Pointe steht nie vorher im Bild, auch nicht als Teil eines längeren Untertitelblocks: Pointensätze bekommen einen eigenen Block. Vor dem Render die Zeiten aller Blöcke gegen Whisper prüfen, Abweichung höchstens 0,2 s. Beleg: F001 „Sie sind eingestellt“ rund 3 s zu früh, F005 „2023“ rund 2 s zu früh.
2. **Requisiten und Kleidung über alle fertigen Clips vergleichen.** Nach dem Dreh und vor dem Render von jedem Clip ein Standbild am Anfang und am Ende nebeneinanderlegen und Requisiten, Kleidung, Hände und Positionen abgleichen. Weicht etwas ab, wird geschnitten, zugeschnitten oder nachgedreht, bevor gerendert wird. Ergebnis kurz in `approvals.md` vermerken. Beleg: F005, die blauen Flaschen werden zur türkis-orangen Schachtel, die Karte wechselt ihr Muster.
3. **Stimmen angleichen.** Spricht eine Figur in mehreren Clips, gehen ihre Sätze durch ElevenLabs Speech-to-Speech mit der festen Stimme der Figur (`make_sts.py`), damit sie überall gleich klingt (RP 22.12.2026, F007). Vorher an jedem Clip-Übergang prüfen, ob Muse Wortreste erzeugt hat.
4. **Gleiche Einstellung am Stück drehen (RP 23.12.2026).** Spielen mehrere Clips direkt hintereinander in derselben Einstellung (gleicher Ort, gleiche Kamera, gleiche Requisiten), werden sie als ein Muse-Take gedreht (bis 12 s, `channels/fettnapf/pipeline.yaml`), die Takte mit Sekundenangaben in einem Prompt, Pausen für Stimmen aus dem Off eingeplant. Reicht ein Take nicht, wechselt an jedem Schnitt die Einstellung (weit auf nah, andere Seite), damit jeder Schnitt bewusst wirkt und Licht, Hände und Requisiten nicht sichtbar springen. Nie zwei getrennte Clips mit identischer Einstellung hintereinander. Ein Fehler in einem Takt wird mit einem kurzen Zwischenschnitt in anderer Einstellung behoben, nicht mit einem Neudreh des ganzen Takes. Beleg: F011, vier Clips am selben Restauranttisch.

Claude setzt niemals einen Freigabe-Status selbst. Gearbeitet wird im Wochenstapel: Ideen, Skripte und Videos jeweils gesammelt freigeben.
