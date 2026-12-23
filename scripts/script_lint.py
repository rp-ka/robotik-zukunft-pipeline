"""Prüft an Fettnapf-Drehbüchern alles, was sich zählen lässt. Keine API, keine Kosten.

    python3 scripts/script_lint.py channels/fettnapf/videos/F007-wg-casting
    python3 scripts/script_lint.py --gate channels/fettnapf/videos/F007-wg-casting

Exit-Code 1 bei Fehlern bzw. wenn --gate keine gültige Prüfung findet.
Was Urteil braucht, prüft der Agent script-reviewer (channels/fettnapf/review-regeln.md).
"""
import argparse
import collections
import datetime
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CHANNEL = ROOT / "channels" / "fettnapf"

FIGURES = ("Tim", "Berger", "Sophie", "Jonas", "Gabi", "Lena", "Mo")
WEEKDAYS = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")
SHORT_SECONDS = (18, 25)
CLIP_SECONDS = (4, 12)
HOOK_MAX_WORDS = 6
SPOKEN_WORDS = (45, 65)
MAX_WORDS_PER_SECOND = 3.2
PRICE_PER_SECOND = 0.08

CROSS_REFERENCES = r"Langfassung|Kurzfassung|gegenüber `?muse|wie in `?muse|\b(?:same|as) (?:as )?in clip \d|\b(?:wie|siehe) (?:in )?Clip \d"
BANNED_PHRASES = ("Stell dir vor", "Diese Geschichte ist verrückt", "Wartet bis zum Ende", "Ihr werdet nicht glauben")
REQUIRED_IN_PROMPT = ("No on-screen text", "no subtitles", "no logos")


def script_path(target):
    path = pathlib.Path(target)
    if path.is_file():
        return path
    for name in ("muse.md", "script.md"):
        if (path / name).exists():
            return path / name
    raise SystemExit(f"Kein muse.md oder script.md in {path}")


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def words(text):
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)*", text)


def normalize(text):
    text = re.sub(r"\([^)]*\)", " ", text)
    return " ".join(words(text)).lower()


def table_rows(text):
    """Zellen aller Tabellenzeilen ohne Trennzeilen."""
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s\-|:]+\|$", line):
            yield [cell.strip() for cell in line.strip().strip("|").split("|")]


def split_clips(text):
    """Liste aus (Name, Sekunden, Abschnitt) für Überschriften wie '### Clip 3 (7 s): ...'."""
    heads = list(re.finditer(r"^#{2,3} Clip (\w+) \((\d+) (?:s|Sek\.?)\).*$", text, re.M))
    clips = []
    for head in heads:
        following = re.search(r"^#{1,3} ", text[head.end():], re.M)
        end = head.end() + following.start() if following else len(text)
        clips.append((head[1], int(head[2]), text[head.end():end]))
    return clips


def prompt_dialogue(prompt):
    match = re.search(r"^Dialogue:\n(.*?)(?=^(?:VOICES|Voices|Camera|Sound)\b)", prompt, re.S | re.M)
    if not match:
        return []
    return re.findall(r'^([^:"\n(]+?)\s*(?:\([^)]*\))?:\s*"(.*)"\s*$', match[1], re.M)


def check_clip(name, seconds, section, errors, hints, repeated):
    where = f"Clip {name}"
    low, high = CLIP_SECONDS
    if not low <= seconds <= high:
        hints.append(f"{where}: {seconds} s liegt außerhalb von {low} bis {high} s (pipeline.yaml).")

    prompts = re.findall(r"```text\n(.*?)```", section, re.S)
    if len(prompts) != 1:
        errors.append(f"{where}: {len(prompts)} Prompts gefunden, erwartet genau einer.")
        return 0
    prompt = prompts[0]
    german = section.replace(prompt, "")

    for phrase in REQUIRED_IN_PROMPT:
        if phrase.lower() not in prompt.lower():
            errors.append(f"{where}: Im Prompt fehlt „{phrase}“.")
    if not re.search(r"\bno music\b", prompt, re.I):
        repeated["Im Prompt fehlt „No music“, Musik kommt aus dem Render."].append(name)

    lines = prompt_dialogue(prompt)
    spoken = 0
    for speaker, line in lines:
        count = len(words(line))
        spoken += count
        last = words(line)[-1:] or [""]
        if len(last[0]) == 1:
            errors.append(f"{where}: {speaker}s Satz endet auf „{last[0]}“, das wird verschluckt (F002).")
    if spoken / seconds > MAX_WORDS_PER_SECOND:
        hints.append(f"{where}: {spoken} Wörter in {seconds} s sind sehr schnell gesprochen.")

    rows = [r for r in table_rows(german) if len(r) == 3 and r[0] != "Figur"]
    if rows:
        in_table = [normalize(r[1]) for r in rows]
        in_prompt = [normalize(line) for _, line in lines]
        if in_table != in_prompt:
            errors.append(f"{where}: Dialogtabelle und Prompt sind verschieden: {in_table} / {in_prompt}")

    references = re.search(r"\*\*Referenzen für Muse:\*\*(.*)", german)
    used = {int(n) for n in re.findall(r"@Image(\d+)", prompt)}
    if references:
        listed = {int(n) for n in re.findall(r"@Image(\d+)", references[1])}
        if used - listed:
            errors.append(f"{where}: Im Prompt benutzt, aber nicht als Referenz gelistet: @Image {sorted(used - listed)}")
        if listed - used:
            errors.append(f"{where}: Als Referenz gelistet, aber nie im Prompt benutzt: @Image {sorted(listed - used)}")
        voices = re.findall(r"@Audio\d+ ([^\W\d_]+)", references[1])
        for speaker, _ in lines:
            figure = next((f for f in FIGURES if re.search(rf"\b{f}\b", speaker)), speaker)
            if figure not in voices:
                errors.append(f"{where}: {figure} spricht, hat aber keine @Audio-Referenz.")
    elif used:
        repeated["Keine Zeile „Referenzen für Muse“, die Bildnummern sind nicht zugeordnet."].append(name)

    in_shot = {f for f in FIGURES if re.search(rf"\b{f} is exactly\b", prompt)}
    if len(in_shot) > 2:
        errors.append(f"{where}: {len(in_shot)} Figuren im Prompt ({', '.join(sorted(in_shot))}), erlaubt sind zwei.")
    return spoken


def lint(path):
    text = path.read_text(encoding="utf-8")
    errors, hints = [], []
    recap = "rueckblicke" in path.resolve().parts
    special = "special" in "\n".join(text.splitlines()[:6]).lower()

    for match in re.finditer(CROSS_REFERENCES, text, re.I):
        line = text.count("\n", 0, match.start()) + 1
        errors.append(f"Zeile {line}: Querverweis „{match[0]}“. Alles gehört direkt an die Stelle.")
    for phrase in BANNED_PHRASES:
        if phrase.lower() in text.lower():
            errors.append(f"Verbotene Formulierung „{phrase}“ (bible.md).")
    for match in re.finditer(r"\b(Mo|Di|Mi|Do|Fr|Sa|So)(?:\.|ntag|enstag|ttwoch|nnerstag|eitag|mstag|nntag),? (?:den )?(\d{1,2})\.(\d{1,2})\.(\d{4})", text):
        day, month, year = (int(match[i]) for i in (2, 3, 4))
        actual = WEEKDAYS[datetime.date(year, month, day).weekday()]
        if actual != match[1]:
            errors.append(f"„{match[0]}“: Der {day}.{month}.{year} ist ein {actual}.")
    for name in sorted(set(re.findall(r"`(cast/[^`\s]+\.\w+)`", text))):
        if not (CHANNEL / name).exists():
            hints.append(f"`{name}` liegt nicht im Repo. Vor dem Dreh bauen oder vom PC übernehmen.")

    clips = split_clips(text)
    if recap:
        return errors, hints, "Wochenrückblick"
    if not clips:
        hints.append("Keine Clips im Format „### Clip 1 (6 s): …“ gefunden, Clip-Prüfungen übersprungen.")
        return errors, hints, "ohne Clips"

    repeated = collections.defaultdict(list)
    spoken = sum(check_clip(*clip, errors, hints, repeated) for clip in clips)
    hints += [f"Clip {', '.join(names)}: {message}" for message, names in repeated.items()]
    seconds = sum(clip[1] for clip in clips)
    if not special:
        low, high = SHORT_SECONDS
        if not low <= seconds <= high:
            errors.append(f"Länge {seconds} s, erlaubt sind {low} bis {high} s.")
        if spoken > SPOKEN_WORDS[1]:
            hints.append(f"{spoken} gesprochene Wörter, Richtwert höchstens {SPOKEN_WORDS[1]}.")

    totals = {int(n) for n in re.findall(r"= \**(\d+) s\b", text)} | {int(n) for n in re.findall(r"\b(\d+) s × 0,08", text)}
    for total in sorted(totals - {seconds}):
        errors.append(f"Im Text steht {total} s, die Clips ergeben zusammen {seconds} s.")
    cost = f"{seconds * PRICE_PER_SECOND:.2f}".replace(".", ",")
    if "Listenpreis" in text and cost not in text:
        errors.append(f"Kosten stimmen nicht: {seconds} s ergeben {cost} $ Listenpreis.")

    hook = re.search(r"\*\*Hook-Text[^*]*\*\*\s*„(.+?)“", text) or re.search(r"Hook-Text „(.+?)“", text)
    if not hook:
        hints.append("Kein Hook-Text gefunden.")
    elif len(words(hook[1].replace("*", ""))) > HOOK_MAX_WORDS:
        errors.append(f"Hook-Text hat mehr als {HOOK_MAX_WORDS} Wörter: „{hook[1]}“")
    if not re.search(r"red enamel bowl", text):
        errors.append("Der rote Napf kommt in keinem Prompt vor.")
    if "Zeitangabe" not in text:
        errors.append("Keine Aussage zu Zeitangaben. Zeitsprünge angeben oder festhalten, dass es keine gibt.")
    return errors, hints, f"{len(clips)} Clips, {seconds} s, {spoken} gesprochene Wörter"


def gate(path):
    review = path.parent / "review.md"
    if not review.exists():
        return f"Kein review.md neben {path.name}. Erst den Skill script-review ausführen."
    text = review.read_text(encoding="utf-8")
    if fingerprint(path) not in text:
        return f"{path.name} wurde nach dem Review geändert. Skill script-review noch einmal ausführen."
    if not re.search(r"\*\*Ergebnis:\*\* bereit für RP", text):
        return "Das Review ist nicht mit „bereit für RP“ abgeschlossen."
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", help="Ordner der Folge oder Pfad zum Drehbuch")
    parser.add_argument("--gate", action="store_true", help="nur prüfen, ob review.md zur aktuellen Fassung gehört")
    args = parser.parse_args()
    path = script_path(args.target)

    if args.gate:
        problem = gate(path)
        print(problem or f"{path.parent.name}: geprüft, Fassung {fingerprint(path)}")
        return 1 if problem else 0

    errors, hints, summary = lint(path)
    print(f"{path.parent.name}/{path.name} · Fassung {fingerprint(path)} · {summary}")
    for title, items in (("Fehler", errors), ("Hinweise", hints)):
        print(f"\n{title}: {len(items) or 'keine'}")
        for item in items:
            print(f"- {item}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
