# Robotik & Zukunft: Faceless-YouTube-Pipeline

Deutschsprachiger YouTube-Kanal über Robotik und Zukunft im Zeichenstil „Tusche & Neon", produziert von einer Claude-Code-Pipeline mit drei menschlichen Freigaben (Thema, Skript, finales Video). Budget: 50 € im Monat.

Gesamtplan, Analyse und Begründungen: siehe das Projektdokument „Faceless YouTube Pipeline: Analyse & Plan".

## Struktur

```
CLAUDE.md                 Regeln für Claude Code (zuerst lesen)
channel/bible.md          Kanal-Bibel: Zielgruppe, Ton, Formate, Leitplanken, Kanalname
channel/prompts.md        Bildstil, FLUX-Prompt-Vorlagen, Maskottchen, Thumbnails
channel/hooks.md          Hook-Bibliothek und Protokoll
channel/growth.md         Wachstumsregeln: Fremden-Test, Verpackung, Quests, Messen
config/pipeline.yaml      Budget, Modelle, Taktung
.claude/skills/           ein Skill pro Produktionsstufe
videos/NNN-slug/          ein Ordner pro Video (brief, sources, script, status, …)
docs/style-samples/       Beispielbilder der Stiloptionen
```

## Stand (Phase 0)

| Stufe | Skill | Stand |
| --- | --- | --- |
| Recherche | `research` | fertig |
| Skript | `script` | fertig |
| Stimme + Zeitstempel | `voice` | Skript fertig (`scripts/voiceover.py`), braucht ElevenLabs Starter |
| Storyboard | `storyboard` | fertig (`scripts/storyboard.py`) |
| Bilder | `visuals` | Skript fertig (`scripts/visuals.py`, Higgsfield) |
| Realistische Clips | `real-clips` | Skript fertig (`scripts/muse_video.py`, Muse Video 2 über fal.ai), braucht `FAL_KEY` |
| Render | `render` | Skript fertig (`scripts/render.py`, ffmpeg) |
| Thumbnail + Metadaten | `thumbnail` | Skript fertig (`scripts/thumbnail.py`) |
| Upload | `publish` | Skript fertig (`scripts/publish.py`), braucht OAuth-Client |
| Verteilung Shorts | `distribute` | Skript fertig (`scripts/distribute.py`): YouTube und Instagram per API, TikTok als Paket |

Pilotvideo: `videos/001-roboterhaende/`, Status `skript-entwurf`.

## Einrichtung

1. `.env.example` nach `.env` kopieren und Keys eintragen (nur lokal).
   Für den Upload zusätzlich `pip install -r requirements.txt` und den OAuth-Client als `secrets/client_secret.json`.
2. Claude Code im Repo starten: `claude`
3. Beispiel: „Führe den Skill `research` für videos/002-… aus."

Raspberry Pi als Arbeitsrechner (alles außer Rendern): siehe `pi/README.md`.
