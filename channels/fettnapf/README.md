# Kanal 2: Fettnapf (Arbeitstitel)

Illustrierte 60-Sekunden-Geschichten über Fremdschäm-Momente mit Plot-Twist, im Hochformat für TikTok, YouTube Shorts und Instagram Reels. Dazu alle ein bis zwei Wochen ein Ranking als Long-Form-Video (16:9).

Konzept mit Begründungen: Projektdokument „Konzept: Reddit-Storys-Kanal (Fettnäppchen & Plot-Twists)".

Dieser Ordner nutzt dieselben Skripte unter `scripts/` wie Kanal 1 (Stimme, Zeitstempel, Bilder, Render, Upload). Was Kanal 2 anders macht, steht hier:

| Datei | Inhalt |
| --- | --- |
| `bible.md` | Zielgruppe, Ton, Serien, Quellenregeln, Leitplanken. Gilt für jeden Text. |
| `twists.md` | Hook- und Twist-Bibliothek, Varianzregeln, Protokoll |
| `prompts.md` | Bildstil, Prompt-Vorlagen für Hintergründe, Untertitel-Regeln |
| `cast.md` | Figuren-Ensemble und Maskottchen „Napf" (Entwurf, noch nicht angelegt) |
| `pipeline.yaml` | Takt, Budget, Modelle für Kanal 2 |
| `style-samples/` | Stilproben zur Auswahl |
| `videos/FNNN-slug/` | ein Ordner pro Short (`idea.md`, `script.md`, `status`) |

## Ablauf pro Short

| Status | Bedeutung | Wer setzt ihn |
| --- | --- | --- |
| `idee` | Idee mit Link und Zusammenfassung in eigenen Worten in `idea.md` | Claude (Skill `story-scout`, folgt) |
| `idee-freigegeben` | Freigabe 1: Idee ausgewählt | Mensch |
| `skript-entwurf` | `script.md` fertig, Veränderungs-, Leitplanken- und Varianzcheck bestanden | Claude (Skill `story-script`) |
| `skript-freigegeben` | Freigabe 2: Skript gelesen und korrigiert | Mensch |
| `vertont` | `voice.mp3` und `timestamps.json` vorhanden | Claude (Skill `voice`) |
| `bebildert` | Hintergründe und Figurenposen festgelegt | Claude (Skill `visuals`) |
| `gerendert` | `render.mp4` (1080×1920) und `metadata.json` fertig | Claude (Render, folgt für 9:16-Storys) |
| `freigegeben` | Freigabe 3: Video angesehen | Mensch |
| `verteilt` | auf YouTube, Instagram und TikTok geplant | Claude (Skill `distribute`) |

Claude setzt niemals einen Freigabe-Status selbst. Gearbeitet wird im Wochenstapel: Ideen, Skripte und Videos jeweils gesammelt freigeben.
