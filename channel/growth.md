# Wachstumsregeln

Stand: 19.12.2026. Abgeleitet aus einem Erfahrungsbericht eines Faceless-Creators (Transkript von RP, 19.12.2026). Das sind Praxisregeln, keine belegten Plattformdaten. Sie gelten für beide Kanäle und werden mit unseren eigenen Zahlen überprüft (Abschnitt „Messen").

## Die sechs Regeln

| # | Erkenntnis | Was wir daraus machen | Wo es greift |
| --- | --- | --- | --- |
| 1 | YouTube bewertet jedes Video einzeln. Abonnenten garantieren keine Aufrufe. | Jedes Video muss für jemanden funktionieren, der den Kanal nie gesehen hat (**Fremden-Test**). Kein „wie im letzten Video", kein Insiderwissen, keine Abo-Bitte im Hook. | Skill `script`, Schritt Fremden-Test |
| 2 | Ein Video wird erst einer kleinen Gruppe gezeigt, dann immer größeren. Die frühen Zuschauer kennen den Kanal oft, die späten nicht. | Titel, Thumbnail und erste Sekunden müssen ohne Kanalwissen neugierig machen. | Brief „Verpackung", Skill `thumbnail` |
| 3 | Zwei Hürden: Klick und Dranbleiben. Gutes Video ohne Klick sieht keiner, guter Klick ohne Einlösung verliert alle. | **Verpackung zuerst:** Titel-Idee, Thumbnail-Idee und das Versprechen in einem Satz stehen im Brief und werden mit dem Thema freigegeben. Das Skript löst genau dieses Versprechen ein. | Freigabe 1, Skill `script` Schritt 2 |
| 4 | Ein Spiel mit nur einer Quest langweilt. Ein Video, das nur am Ende einlöst, auch. | **Quest-Karte:** neben der großen Frage 3 bis 5 Etappen mit eigener Frage und eigener Teilantwort. Höchstens 90 Sekunden ohne Teilantwort. | Skill `script`, Quest-Karte |
| 5 | Der Hook ist das Tutorial: kurz, und er sagt, warum man bleiben soll. | Hook höchstens 20 Sekunden, keine Vorrede. Spätestens am Ende des Hooks ist klar, was man am Schluss weiß oder versteht. | `channel/hooks.md`, Skill `script` |
| 6 | YouTube will, dass Zuschauer auf der Plattform bleiben. Ein Video, nach dem man weiterschaut, wird belohnt. | **Brücke statt Abschied:** Der letzte Satz führt zu einem passenden eigenen Video, keine Verabschiedungsformel. Endscreen und Playlist zeigen auf dieses Video. | Skill `script` Schluss, Skill `publish` |

Dazu zwei Haltungen:

- **Beständigkeit statt Viral-Jagd.** Ziel ist, dass jedes Video verlässlich ähnlich viele Aufrufe holt und der Durchschnitt langsam steigt. Ein Ausreißer nach oben ist schön, aber kein Maßstab.
- **Das Video ist der Kern.** Titel und Thumbnail holen den Klick, aber Geschichte, Stimme und Bilder halten. Wenn etwas nicht läuft, zuerst Aufbau und Tempo prüfen, dann die Verpackung, Tags und Beschreibung zuletzt.

Was wir bewusst nicht übernehmen: Werbung für Animations-Tools aus dem Transkript. Unser Bildstil bleibt die eigene Pipeline.

## Messen

Nach 7 Tagen pro Video in `channel/hooks.md` (Protokoll) eintragen, aus YouTube Studio:

Aufrufe, Wiedergabedauer und Bindung liefert `python scripts/stats.py` (Kanal 2 mit `--channel fettnapf`). Klickrate und „Weggewischt“ gibt es nur in Studio.

- **Aufrufe nach 7 Tagen**
- **Klickrate (CTR)** der Impressionen
- **Ø angesehene Dauer in Prozent**
- **Anteil nach 30 Sekunden** (Zuschauerbindung)

Bewertet wird immer gegen den **Median der letzten 10 Videos**, nicht gegen das beste Video. Alle 10 Videos läuft der Ausreißer-Vergleich aus `channel/hooks.md`. Schwache Klickrate bei guter Bindung heißt: Verpackung verbessern. Gute Klickrate bei schwacher Bindung heißt: Video hält das Versprechen nicht ein, Hook und Quest-Karte prüfen.
