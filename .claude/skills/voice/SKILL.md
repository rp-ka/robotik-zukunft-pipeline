---
name: voice
description: Vertont ein freigegebenes Skript mit ElevenLabs und erzeugt Wort- und Kapitel-Zeitstempel. Nutzen, wenn ein Video den Status skript-freigegeben hat.
---

# Vertonung

## Voraussetzung

Status `skript-freigegeben`. In `.env`: `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`. ElevenLabs-Plan mindestens Starter (Library-Stimmen gehen über die API nicht im Free-Plan).

## Schritte

1. Probelauf ohne Kosten: `python scripts/voiceover.py videos/NNN-slug --dry-run`. Den ausgegebenen Text gegenlesen: Keine Regieanweisungen, keine `[Q#]`, Zahlen so, wie sie gesprochen werden sollen. Fehler im Skript beheben, nicht im Vertonungstext.
2. Kosten prüfen: Ausgabe zeigt Zeichen und Dollar. Passt das nicht ins Monatsbudget (`config/pipeline.yaml`, `budget.stop_eur`), abbrechen und melden.
3. Vertonen: `python scripts/voiceover.py videos/NNN-slug`. Das Skript vertont Kapitel für Kapitel mit Kontext zum Nachbarkapitel, damit Betonung und Tempo zusammenpassen, schreibt `voice.mp3`, `timestamps.json`, `voice_text.md`, trägt die Kosten in `costs.csv` ein und setzt den Status `vertont`.
4. Stichprobe: Anfang, eine Kapitelgrenze und das Ende anhören (Aussprache von Namen und Fachbegriffen). Falsch ausgesprochene Wörter im Skript umschreiben (z. B. „„Optimus“ notfalls phonetisch schreiben) und nur das betroffene Kapitel neu erzeugen.

## Stimme testen

`python scripts/voiceover.py videos/NNN-slug --test --voice-id ID --max-chars 400` vertont nur den Anfang nach `voice-test/`, auch vor Freigabe 2, ohne den Status zu ändern.

## Regeln

- `[PAUSE]` wird zu einer Pause von 0,8 Sekunden.
- Eine Stimme pro Kanal. Wechsel nur nach Rücksprache, weil die Stimme Teil der Wiedererkennung ist.
- `voice.mp3` bleibt lokal (nicht im Repo).
