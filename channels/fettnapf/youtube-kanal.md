# YouTube-Kanal für Fettnapf anlegen

Stand 20.12.2026. Name noch nicht endgültig: Empfehlung **Fettnapf**. Das Handle **@fettnapf** war am 20.12.2026 auf YouTube frei (Profilseite liefert 404). Freie Handles auf TikTok und Instagram sind damit noch nicht geprüft.

## Anlegen (macht der Mensch, mit dem eigenen Google-Konto)

1. Auf youtube.com mit dem Google-Konto anmelden, das auch Maschinenmorgen besitzt.
2. Profilbild oben rechts, **Konto wechseln**, **Alle Kanäle ansehen**, **Kanal erstellen**. So entsteht ein eigener Kanal (Brand Account) neben Maschinenmorgen, mit eigenem Namen und eigenem Handle.
3. Name `Fettnapf`, Handle `@fettnapf`.
4. In YouTube Studio unter **Einstellungen, Kanal, Allgemein**: Land Deutschland, Sprache Deutsch, Keywords aus der Liste unten.
5. Unter **Einstellungen, Kanal, Erweiterte Einstellungen**: „Nein, nicht speziell für Kinder“.
6. Kanal-ID kopieren (Studio, **Einstellungen, Kanal, Erweiterte Einstellungen**, oder youtube.com/account_advanced) und in `channels/fettnapf/pipeline.yaml` bei `upload.channel_id` eintragen.

## Texte zum Einfügen

**Beschreibung**

> Kleine Fettnäppchen, große Plot-Twists. Jede Woche neue Shorts über peinliche Momente im Job, in der Familie und unterwegs, mit Tim, Frau Dr. Berger und dem roten Napf. Hättest du's gemerkt?
>
> Geschichten frei erfunden oder nach Motiven aus Online-Communitys frei nacherzählt. Personen, Orte und Details sind verändert. Video, Stimmen und Figuren mit KI erstellt.

**Keywords:** Fettnapf, Fettnäppchen, peinlich, Fremdschämen, Plot Twist, Comedy, Shorts, Sketch, Alltag, Job

**Profilbild und Banner:** folgen (roter Napf auf dunklem Grund, Prompt-Regeln in `prompts.md`).

## Upload vorbereiten

Einmalig auf dem Rechner mit `secrets/client_secret.json` (derselbe OAuth-Client wie Kanal 1):

```
python scripts/publish.py channels/fettnapf/videos/F001-zug-telefonat --auth-only
```

Im Browser das Google-Konto wählen und dann **den Kanal Fettnapf** (nicht Maschinenmorgen). Das Token landet in `secrets/youtube_token_fettnapf.json`. Ohne eingetragene `channel_id` lädt das Skript nichts hoch und zeigt nur an, welcher Kanal angemeldet ist.

Danach `--dry-run`, und erst wenn der Status `gerendert` ist, der echte Upload (immer privat, mit `publish_at`). Freigabe 3 setzt der Mensch.
