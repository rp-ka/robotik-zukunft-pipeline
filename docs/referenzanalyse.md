# Referenzanalyse: Vorlage

Für die Recherche (Skill `research`, Schritt 6) und für neue Formate. Funktioniert mit Claude auf Basis von Transkript und Beschreibung, oder kostenlos mit Gemini, das Videos direkt ansehen kann. Dann die Videos hochladen oder verlinken und diesen Prompt mitgeben.

## Prompt

```text
Analysiere die folgenden Videos eines Kanals. Ziel ist, Muster zu verstehen, nicht Inhalte zu kopieren.

Für jedes Video:
1. Hook: Was passiert in den ersten 1, 3 und 15 Sekunden (Bild, Ton, erster Satz sinngemäß)? Welcher Hook-Typ ist es (Paradox, Zahl, Wissenslücke, Szenario, Mythos-Check, Vorher/Nachher, Alltagssituation)?
2. Spannungsbogen: Welche Frage hält den Zuschauer? Wann (Sekunde, Prozent der Länge) wird sie aufgelöst? Gibt es eine Wendung, wann?
3. Takt: Durchschnittliche Länge einer Einstellung, Kamerabewegung, Texteinblendungen.
4. Ton: Stimme, Musik, Soundeffekte, Tempo.
5. Figur und Stil: Was bleibt von Video zu Video gleich (Wiedererkennung)?
6. Schluss: Wie endet das Video, gibt es eine Aufforderung?

Dann vergleiche die Videos mit den meisten und den wenigsten Aufrufen: Was unterscheidet sie im Aufbau? Nenne die 3 wichtigsten Unterschiede.

Zum Schluss: 5 Regeln, die ein anderer Kanal übernehmen könnte, ohne Inhalte, Figuren oder Formulierungen zu kopieren.
```

## Auswahl der Videos

- 3 bis 6 Videos desselben Kanals, darunter mindestens ein Ausreißer nach oben und eins, das schwach lief.
- Bevorzugt junge Kanäle (unter 6 Monaten) mit vielen Aufrufen.
- Ergebnis als Abschnitt „Referenzen" in `sources.md` oder bei Formatfragen in `docs/`.
