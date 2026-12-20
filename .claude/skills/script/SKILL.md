---
name: script
description: Schreibt aus brief.md und sources.md ein sprechfertiges deutsches Skript mit Regieanweisungen, prüft Fakten und Varianz. Nutzen, wenn ein Video den Status recherchiert hat.
---

# Skript

## Voraussetzung

Status `recherchiert`, `sources.md` vorhanden.

## Schritte

1. `channel/bible.md`, `channel/hooks.md`, `channel/growth.md`, `brief.md`, `sources.md` lesen, außerdem die `script.md` der letzten 10 Videos.
2. **Verpackung lesen:** Titel-Idee, Thumbnail-Idee und Versprechen aus `brief.md` übernehmen (fehlt der Abschnitt, zuerst ergänzen und melden). Das ganze Skript dient diesem Versprechen; Titelvorschläge in Schritt 12 bleiben nah an der Titel-Idee.
3. **Hook:** 3 Varianten mit unterschiedlichen Hook-Typen schreiben. Jeder Hook ist höchstens 20 Sekunden lang (rund 45 Wörter), kommt ohne Vorrede aus und macht spätestens im letzten Satz das Versprechen klar: Was weiß oder versteht man am Ende? Keinen Typ wählen, der in den letzten 2 Videos benutzt wurde. Die stärkste nehmen, die anderen beiden unter „Alternative Hooks" ablegen.
4. **Struktur** aus den Strukturtypen der Bibel wählen, nicht dieselbe wie im letzten Video. Gliederung mit Kapitelnamen und Ziel-Sekunden.
5. **Quest-Karte** vor dem Volltext, als Tabelle oben im Skript: die große Frage (Hauptquest, Auflösung nach 70 %) und 3 bis 5 Etappen. Pro Etappe: Frage, Teilantwort (Payoff), Ziel-Sekunde. Jede Teilantwort öffnet die nächste Frage. Zwischen zwei Payoffs höchstens 90 Sekunden.
6. **Volltext** schreiben: 140 Wörter pro Minute, Ziel aus `brief.md`. Regieanweisungen in eckigen Klammern:
   - `[BILD: …]` was zu sehen ist (für das Storyboard)
   - `[NEON: …]` was aufleuchtet
   - `[FUNKE: …]` Pose aus der Posen-Bibliothek in `channel/mascot.md` (z. B. `[FUNKE: zeigt nach rechts]`), wird im Render eingesetzt
   - `[FUNKE-SZENE: …]` nur wenn Funke mit der Szene interagiert; Bild entsteht mit Referenzbildern
   - `[REAL: …]` realistischer Videoclip (Muse Video 2) für die eine Stelle, die echt wirken muss, z. B. ein Roboter in einer echten Küche. 1 bis 3 Stellen pro Video, zusammen 20 bis 30 Sekunden Sprechtext; am besten Stellen, die später als Short taugen. Keine echten Personen, Marken oder nachgestellten Ereignisse.
   - `[PAUSE]` kurze Sprechpause
   - `[TEXT: …]` Texteinblendung, höchstens 4 Wörter
   - `[ZAHL: …]` große Zahl, die hochzählt (z. B. `[ZAHL: 4,3 Millionen]`), für jede Kernzahl
   - `[KAMERA: …]` rein, raus, nach links, nach rechts, Ruck oder Wackeln; Ruck für Pointen, sparsam
7. Jede Tatsachenbehauptung mit `[Q#]` belegen.
8. **Faktencheck** als zweiter Durchgang: jeden `[Q#]`-Satz gegen `sources.md` prüfen. Nicht belegbare Sätze streichen oder umformulieren. Ergebnis als Tabelle am Ende.
9. **Spannungsbogen-Check** nach `channel/bible.md`: Welche Frage hält bis zum Ende? An welcher Sekunde wird sie aufgelöst (Ziel: nach 70 % der Länge)? Kommt danach noch mehr als 60 Sekunden? Ergebnis in zwei Sätzen unter „Spannungsbogen" ins Skript, bei Verstoß die Gliederung umbauen.
10. **Fremden-Test und Brücke** (`channel/growth.md`): Versteht jemand das Video, der den Kanal nie gesehen hat? Kein Verweis auf frühere Videos als Voraussetzung, keine Abo-Bitte vor dem Ende, jeder Fachbegriff erklärt. Hält das Video das Versprechen aus der Verpackung ein, und wo genau? Der letzte gesprochene Satz ist eine Brücke zu einem passenden eigenen Video (Titel als `next_video` notieren), keine Verabschiedungsformel. Ergebnis als kurze Liste unter „Fremden-Test" ins Skript.
11. **Varianzcheck:** Einstieg, Schluss und Struktur mit den letzten 10 Skripten vergleichen, Ergebnis notieren.
12. Am Ende: Titelvorschläge (3, nah an der Titel-Idee aus dem Brief, jeder verständlich ohne Kanalwissen), Thumbnail-Text (3 Varianten, je höchstens 3 Wörter), Kapitelmarken.
13. **Short-Passagen:** 2 bis 3 Stellen markieren, die als Short taugen, weil sie für sich Situation → Wendung → Aha haben. Keine Passage, die mit der Botschaft beginnt. Als Abschnitt „Shorts" mit Zeitbereich im Skript.
14. Status auf `skript-entwurf` setzen. Nie selbst auf `skript-freigegeben`.

## Stilregeln

- Gesprochene Sprache, kurze Sätze, Du-Form.
- Mindestens ein „Was bedeutet das für uns?"-Moment.
- Am Ende eine klar markierte eigene Einschätzung.
- Call-to-Action höchstens ein Satz, und nur mit echter Frage an das Publikum.
- Kein „Tschüss, bis zum nächsten Mal": Das Video endet mit der Brücke zum nächsten Video, nicht mit einem Abschied, nach dem man wegklickt.
