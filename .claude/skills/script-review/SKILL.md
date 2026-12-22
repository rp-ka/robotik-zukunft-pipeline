---
name: script-review
description: Prüft ein Fettnapf-Drehbuch oder einen Wochenrückblick mit dem unabhängigen Agenten script-reviewer, lässt Fehler beheben und schreibt review.md. Immer nutzen, bevor ein Skript RP zur Freigabe vorgelegt wird, auch nach größeren Änderungen.
---

# Skript-Review vor Freigabe 2

Kein Drehbuch geht zu RP, bevor dieser Skill durchgelaufen ist. Das gilt für `muse.md` (falls vorhanden, sonst `script.md`) unter `channels/fettnapf/videos/` und für `script.md` unter `channels/fettnapf/rueckblicke/`.

## Schritte

1. **Zählbares prüfen** (kostenlos):

   ```bash
   python3 scripts/script_lint.py channels/fettnapf/videos/FNNN-slug
   ```

   Fehler zuerst beheben. Hinweise ansehen und entscheiden.
2. **Agent starten:** Agent-Werkzeug mit `subagent_type: script-reviewer`. In den Auftrag gehören nur der Pfad zum Drehbuch und die Ausgabe aus Schritt 1. Keine Erklärungen, keine Absichten, keine Liste bekannter Schwächen, sonst prüft er deine Begründung statt das Drehbuch. Für mehrere Folgen je einen eigenen Agenten starten. Ist der Typ in der Sitzung nicht verfügbar, einen allgemeinen Agenten nehmen und ihn anweisen, `.claude/agents/script-reviewer.md` zu befolgen und nichts zu ändern.
3. **Befunde bewerten:** Jeden Blocker am Text nachprüfen. Trifft er zu, beheben. Trifft er nicht zu, mit einem Satz Begründung in `review.md` ablehnen. Von RP ausdrücklich gewünschte Dinge nie wegen eines Befunds ändern, sondern als Frage an RP geben.
4. **Zweite Runde** nur, wenn Blocker behoben wurden: Schritt 1 und 2 mit einem neuen Agenten. Danach ist Schluss. Bleibt ein Blocker offen, geht das Drehbuch mit genau dieser Frage zu RP.
5. **`review.md`** neben das Drehbuch schreiben (Vorlage unten).
6. **Status** von `skript-entwurf` auf `skript-geprueft` setzen, wenn kein Blocker offen ist. Steht die Folge noch auf `idee`, weil RP Idee und Drehbuch zusammen freigibt, bleibt der Status und `review.md` ist der Nachweis. Nie selbst auf `skript-freigegeben`.
7. **An RP:** Drehbuch plus höchstens drei Zeilen: geprüft, was dadurch besser wurde, was RP entscheiden muss. Den Bericht nicht nacherzählen.

## Vorlage `review.md`

```markdown
# Review FNNN

- **Fassung:** `<Wert aus script_lint.py>`
- **Datum:** TT.MM.JJJJ · **Runden:** 1
- **Ergebnis:** bereit für RP

## Behoben
| Regel | Stelle | Vorher | Jetzt |

## Abgelehnt oder offen
| Regel | Befund | Begründung |

## Entscheidungen für RP
keine
```

## Nach dem Review

- **Vor dem Dreh** prüfen, ob die geprüfte Fassung noch die aktuelle ist:

  ```bash
  python3 scripts/script_lint.py --gate channels/fettnapf/videos/FNNN-slug
  ```

  Hat sich das Drehbuch geändert, auch durch RPs Wünsche, Schritt 1 und 2 noch einmal. Kleine Wünsche von RP brauchen danach keine neue Freigabe, nur neue Blocker gehen zurück an RP.
- **RP findet trotzdem etwas:** Zeile in „Durchgerutscht“ in `channels/fettnapf/review-regeln.md` eintragen und die passende Regel schärfen oder ergänzen. Das gehört zur Korrektur dazu.
