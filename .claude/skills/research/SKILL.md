---
name: research
description: Recherchiert Quellen und Kernfakten für ein freigegebenes Video und schreibt sources.md. Nutzen, wenn ein Video den Status thema-freigegeben hat.
---

# Recherche

## Voraussetzung

`videos/NNN-slug/status` ist `thema-freigegeben`, und `brief.md` enthält Thema, Blickwinkel, Format und den Abschnitt „Verpackung“ (Vorlage: `docs/brief-vorlage.md`). Sonst abbrechen und melden.

## Schritte

1. `channel/bible.md` und `brief.md` lesen. Die Leitfrage des Videos in einem Satz notieren.
2. Mit der Websuche 8 bis 15 Kandidaten finden. Bevorzugt: Primärquellen (Herstellerseiten, Patente, Studien, Pressemitteilungen), dann seriöse Fachmedien, dann Übersichtsartikel. Deutsche Quellen bevorzugen, wenn es sie gibt (z. B. DFKI, KIT, Fraunhofer).
3. Jede Quelle, aus der ein Fakt übernommen wird, tatsächlich öffnen. Ein Suchergebnis-Schnipsel ist keine Quelle.
4. Pro Quelle in `sources.md` eintragen: Kürzel `Q#`, Titel mit Link, Herausgeber, Datum, 2 bis 6 Kernfakten mit Zahlen, Einordnung (Primärquelle, Herstellerangabe, Sekundärquelle).
5. Widersprüche zwischen Quellen in einem eigenen Abschnitt „Widersprüche" festhalten.
6. **Referenzanalyse (Muster übernehmen, nie Inhalte):** 3 erfolgreiche Videos zum selben oder einem ähnlichen Thema suchen (gern englischsprachig).
   - Bevorzugt Kanäle, die jung sind (unter 6 Monaten) und trotzdem viele Aufrufe haben: Dort liegt der Erfolg am Inhalt, nicht an jahrelanger Reichweite.
   - Wenn möglich einen Ausreißer (weit über dem Kanalschnitt) mit einem schwachen Video **desselben** Kanals vergleichen: Was ist im Aufbau anders (Hook, Zeitpunkt der Auflösung, Wendung)?
   - Pro Video nur Muster notieren, nach `docs/referenzanalyse.md`: Titel- und Thumbnail-Muster, Hook-Typ, erster Satz sinngemäß, Spannungsbogen (wann kommt die Auflösung?), Zahl der Etappen mit eigener Teilantwort (Quests), Bildwechsel-Takt, Schluss und wohin er weiterleitet. Keine Texte, Bilder oder Formulierungen übernehmen.
   - Ergebnis als Abschnitt „Referenzen" in `sources.md`.
7. Abschnitt „Was bedeutet das für uns?": 2 bis 4 Fakten mit Bezug zu Deutschland, Österreich oder der Schweiz.
8. Status auf `recherchiert` setzen.

## Qualitätsregeln

- Herstellerangaben immer als solche markieren.
- Jede Zahl mit Einheit und Datum.
- Keine Quelle älter als 3 Jahre für aktuelle Produktangaben; für Grundlagen (Anatomie, Geschichte) egal.
