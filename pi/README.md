# Raspberry Pi als Arbeitsrechner

Der Pi (`smarthome-pi`, Raspberry Pi 4 mit 4 GB, OS Lite 64-bit) übernimmt alles außer dem Rendern. Der PC muss nur noch zum Rendern laufen.

| Aufgabe | Wo |
| --- | --- |
| Dreh (fal.ai), Stimmen (ElevenLabs), YouTube-Upload, YouTube-Zahlen | Pi, gleiche Skripte und Zugänge |
| Instagram, TikTok und YouTube Studio im Browser | Pi, Google Chrome auf einem virtuellen Bildschirm |
| Sprechzeiten mit Whisper (`scripts/sprechzeiten.py`) | Pi |
| Rendern, Titelkarten, Thumbnails, `upload.mp4` | PC |

Lite hat keinen Desktop. Ein kompletter wird nicht installiert, nur ein unsichtbarer Bildschirm für Chrome. Er läuft zusammen mit Chrome und nur bei Bedarf, damit dem Smarthome genug Speicher bleibt.

## Einrichten

1. Am PC im Repo-Ordner den neuesten Stand holen: `git pull` auf `main`.
2. Ansehen, was kopiert wird: `python pi/umzug.py --pi rp@smarthome-pi --nur-zeigen`
   Unter „Nicht committet“ stehen Dateien, die nicht mitkommen. Was davon gebraucht wird, vorher committen.
3. Kopieren und einrichten: `python pi/umzug.py --pi rp@smarthome-pi`
   Danach startet die Einrichtung auf dem Pi von selbst. Sie fragt nach dem Passwort des Pi (für die Installation) und nach der Anmeldung bei GitHub, und sie lässt dich den Fernzugriff einmal bestätigen.
4. In Chrome anmelden (einmalig):
   - Auf dem Pi: `systemctl --user start contentpipeline-chrome`
   - Am PC in einem Terminal, das offen bleibt:
     `ssh -N -L 5910:/home/rp/.local/state/contentpipeline/vnc.sock rp@smarthome-pi`
   - Am PC einen VNC-Viewer öffnen, z. B. [TigerVNC](https://tigervnc.org), und mit `localhost:5910` verbinden.
   - Dort die [Claude-Erweiterung](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) installieren und mit demselben Claude-Konto anmelden. Dann bei Google (YouTube Studio, Kanal Fettnapf), Instagram (`fettnapf.shorts`) und TikTok (`maschinenmorgen`) anmelden.
   - Danach `systemctl --user stop contentpipeline-chrome`.
5. Prüfen: `cd ~/contentpipeline/robotik-zukunft-pipeline && .venv/bin/python pi/check.py`

Einrichtung (`bash pi/setup.sh`) und Umzug lassen sich wiederholen: Neuere Dateien auf dem Pi bleiben.

## Umschalten

Zugänge liegen danach auf beiden Geräten. Damit nichts doppelt gepostet wird, arbeitet immer nur eines: der **Arbeitsrechner** aus `CLAUDE.md`. Umgestellt wird erst, wenn `pi/check.py` nichts mehr offen meldet, Claude über Chrome auf dem Pi alle drei Seiten angemeldet sieht und RP zustimmt.

## Ablauf pro Folge nach dem Umschalten

1. Pi: Dreh und Stimmen. Texte, `status` und Skripte committen und pushen.
2. PC: `git pull`, dann `python pi/abgleich.py --pi rp@smarthome-pi holen channels/fettnapf/videos/FNNN-slug`
3. PC: rendern, Ergebnis ansehen, committen und pushen.
4. PC: `python pi/abgleich.py --pi rp@smarthome-pi bringen channels/fettnapf/videos/FNNN-slug`
5. Pi: `git pull`, hochladen und verteilen.

Damit Claude Schritt 2 und 4 selbst ausführen kann, braucht der PC einen SSH-Schlüssel für den Pi.

## Wenn etwas hängt

| Problem | Lösung |
| --- | --- |
| Pi erscheint offline | `systemctl --user restart contentpipeline-claude`, Meldungen: `journalctl --user -u contentpipeline-claude -n 50` |
| `Workspace not trusted` oder keine Bestätigung | `rm ~/.local/state/contentpipeline/rc-bestaetigt`, dann `bash pi/setup.sh` |
| Claude abgemeldet | `claude auth login`, danach den Dienst neu starten |
| Claude findet Chrome nicht | Läuft `contentpipeline-chrome`? Ist die Erweiterung mit demselben Konto angemeldet? Dann beide Dienste neu starten |
| YouTube-Anmeldung abgelaufen | Chrome starten und per VNC öffnen. Auf dem Pi: `export DISPLAY=:10 XAUTHORITY=~/.local/state/contentpipeline/xauth`, dann `.venv/bin/python scripts/stats.py --channel fettnapf --auth-only`. Beim Upload-Zugang vorher `secrets/youtube_token_fettnapf.json` löschen und `scripts/publish.py … --auth-only` nehmen |
