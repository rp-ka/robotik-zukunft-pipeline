# Raspberry Pi statt PC

Der Pi übernimmt alles, wofür bisher der PC laufen musste. Er ist immer an, und Claude erreicht ihn wie den PC über Remote Control.

| Aufgabe | Auf dem Pi |
| --- | --- |
| Dreh (fal.ai), Stimmen (ElevenLabs), YouTube-Upload | gleiche Skripte, gleiche Zugänge |
| Rendern mit ffmpeg | gleiche Skripte, langsamer als am PC (`python pi/check.py --tempo` misst es) |
| Untertitel-Zeiten mit Whisper | `scripts/sprechzeiten.py` |
| Instagram und TikTok im Browser | Google Chrome mit Claude-Erweiterung auf dem Pi-Desktop |

Emojis in Einblendungen sehen etwas anders aus: Auf dem Pi zeichnet Twemoji, am PC Segoe UI Emoji. Alle anderen Schriften von Kanal 2 sind dieselben. Die Skripte von Kanal 1 (`render.py`, `thumbnail.py`) nehmen auf dem Pi DejaVu Sans.

## Voraussetzungen

- Raspberry Pi 4 oder 5 mit mindestens 4 GB RAM, für Chrome und Rendern besser 8 GB
- Raspberry Pi OS **64-bit mit Desktop**
- genug freier Speicher: Umfang der PC-Daten (zeigt Schritt 2) plus etwa 10 GB
- SSH eingeschaltet, Desktop meldet sich automatisch an (beides in `sudo raspi-config`)

## Einrichten

1. Am PC im Repo-Ordner den neuesten Stand holen: `git pull` auf `main`.
2. Ansehen, was kopiert wird (Benutzer und Name des Pi anpassen):
   `python pi/umzug.py --pi pi@raspberrypi.local --nur-zeigen`
   Unter „Nicht committet“ stehen Dateien, die nicht mitkommen. Was davon gebraucht wird, vorher committen.
3. Kopieren und einrichten: `python pi/umzug.py --pi pi@raspberrypi.local`
   Danach startet die Einrichtung auf dem Pi von selbst. Sie fragt nach der Anmeldung bei Claude und GitHub (jeweils ein Link, der auch am Handy geht) und lässt dich den Fernzugriff einmal bestätigen.
4. Pi neu starten. Auf seinem Desktop (Bildschirm oder [Raspberry Pi Connect](https://www.raspberrypi.com/documentation/services/connect.html)) in Chrome:
   - [Claude-Erweiterung](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) installieren und mit demselben Claude-Konto anmelden
   - bei Instagram (`fettnapf.shorts`) und TikTok (`maschinenmorgen`) anmelden
5. Prüfen: `cd ~/contentpipeline/robotik-zukunft-pipeline && .venv/bin/python pi/check.py --tempo`

Die Einrichtung lässt sich jederzeit wiederholen (`bash pi/setup.sh`), der Umzug auch: Neuere Dateien auf dem Pi bleiben.

## Umschalten

Zugänge liegen danach auf beiden Geräten. Damit nichts doppelt gepostet wird, arbeitet immer nur eines: der **Arbeitsrechner** aus `CLAUDE.md`. Umgestellt wird erst, wenn `pi/check.py` nichts mehr offen meldet, ein Probe-Render auf dem Pi stimmt und RP zustimmt.

## Wenn etwas hängt

| Problem | Lösung |
| --- | --- |
| Pi erscheint offline | `systemctl --user restart claude-pipeline`, Meldungen: `journalctl --user -u claude-pipeline -n 50` |
| `Workspace not trusted` oder keine Bestätigung | `rm ~/.local/state/contentpipeline/rc-bestaetigt`, dann `bash pi/setup.sh` |
| Claude abgemeldet | `claude auth login`, danach den Dienst neu starten |
| Claude findet Chrome nicht | Ist Chrome offen? Ist die Erweiterung mit demselben Konto angemeldet? Dann Chrome und den Dienst neu starten |
| YouTube-Anmeldung abgelaufen | `secrets/youtube_token_fettnapf.json` löschen, dann im Terminal **auf dem Pi-Desktop**: `.venv/bin/python scripts/publish.py channels/fettnapf/videos/F010-silvester-kuss --auth-only` und den Kanal Fettnapf wählen |
