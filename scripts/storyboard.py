"""Storyboard-Entwurf aus Skript und Zeitstempeln (Stufe `storyboard`).

Liest videos/NNN-slug/script.md und timestamps.json und legt jede
Regieanweisung auf die Zeitachse der Sprachspur:

  [BILD: …]         beginnt eine neue Einstellung beim nächsten gesprochenen Wort
  [NEON: …]         was in der aktuellen Einstellung leuchtet
  [FUNKE: …]        Funke als Pose aus der Bibliothek, über die Einstellung gelegt
  [FUNKE-SZENE: …]  eigene Einstellung, Bild mit Funke-Referenzbildern
  [TEXT: …]         Texteinblendung ab dem nächsten Wort
  [ZAHL: …]         große Zahl, die im Render hochzählt (ab dem nächsten Wort)
  [KAMERA: …]       Kamerabewegung der aktuellen Einstellung: rein, raus, links, rechts, Ruck, Wackeln
  [REAL: …]         eigene Einstellung als realistischer Videoclip (Muse Video 2, scripts/muse_video.py),
                    wird nicht geteilt; sparsam, 20 bis 30 s pro Video
  [PAUSE]           nur Sprachspur, hier ignoriert

Einstellungen länger als --max-shot Sekunden werden geteilt (Satzanfang,
sonst nach Komma, sonst an einem Wort), ein Kapitel ohne eigenes BILD bekommt
trotzdem ein neues Bild. BILD, FUNKE oder TEXT direkt vor einer Kapitelüberschrift
beginnen mit dem letzten Satz davor.
Die neuen Teile bekommen `"prompt": null` und `"derived_from"`: Für sie schreibt
Claude im Skill `storyboard` eine eigene Bildidee (Nahaufnahme, anderer
Ausschnitt), damit alle 4 bis 10 Sekunden ein neues Bild kommt.

Ausgabe: storyboard.json (Maschine) und storyboard.md (zum Gegenlesen).

Aufruf:
  python scripts/storyboard.py videos/001-roboterhaende           # Entwurf bauen
  python scripts/storyboard.py videos/001-roboterhaende --finish  # prüfen, Status storyboard
"""
import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from voiceover import SPOKEN_END, clean_line  # gleiche Textbereinigung wie bei der Vertonung

TAG = re.compile(r"\[(BILD|NEON|FUNKE-SZENE|FUNKE|TEXT|ZAHL|KAMERA|REAL|PAUSE)(?::\s*([^\]]*))?\]")
POSES = sorted(p.stem for p in (ROOT / "channel" / "mascot" / "poses").glob("*.png"))
POSE_HINTS = {  # deutsches Stichwort im Skript → Datei in channel/mascot/poses/
    "wink": "waving", "zeigt nach links": "point_left", "zeigt nach rechts": "point_right",
    "staun": "amazed", "erschr": "startled", "erstarrt": "startled", "freut": "cheering",
    "jubel": "cheering", "denkt": "thinking", "nachdenk": "thinking", "sitzt": "sitting",
    "läuft": "walk_1", "traurig": "sad", "schild": "holding_sign", "schaut": "neutral",
}
SCENE_USD = 0.004    # Higgsfield Soul 2 (Schätzung, visuals.py fragt den echten Preis ab)
MASCOT_USD = 0.075   # Qwen Image 3 Edit über Higgsfield, mit Referenzbildern
CLIP_USD_PER_S = 0.08  # Muse Video 2 über fal.ai, offizieller Preis, Clips 4 bis 30 s
CLIP_SECONDS = (4, 30)
REAL_SECONDS_TARGET = 30  # höchstens so viele realistische Sekunden pro Langvideo


CAMERA_HINTS = {"ruck": "punch", "wackel": "shake", "rein": "zoom_in", "raus": "zoom_out",
                "links": "pan_left", "rechts": "pan_right"}


def camera_move(text):
    low = text.lower()
    return next((move for hint, move in CAMERA_HINTS.items() if hint in low), None)


def guess_pose(text):
    low = text.lower()
    for hint, pose in POSE_HINTS.items():
        if hint in low and pose in POSES:
            return pose
    return None


def parse(script_path):
    """Liefert Ereignisse in Sprechreihenfolge: ("chapter", titel) | ("words", n, text) | (tag, inhalt)."""
    events, started = [], False
    for raw in script_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if SPOKEN_END.match(line):
            break
        if line.startswith("## "):
            started = True
            events.append(("chapter", line[3:].strip()))
            continue
        if not started or not line or line.startswith("#") or line == "---":
            continue
        pos = 0
        for m in TAG.finditer(line):
            before = clean_line(line[pos:m.start()])
            if before:
                events.append(("words", len(before.split()), before))
            events.append((m.group(1), (m.group(2) or "").strip()))
            pos = m.end()
        rest = clean_line(line[pos:])
        if rest:
            events.append(("words", len(rest.split()), rest))
    return events


def build(events, words, duration, max_shot):
    shots, chapter, idx = [], None, 0
    pending_text, sentence_starts = [], []
    chapter_open = False  # Kapitel begonnen, aber noch keine eigene Einstellung

    def t(i):
        return words[min(i, len(words) - 1)]["start"] if words else 0.0

    def new_shot(kind, desc, parent=None):
        shots.append({"kind": kind, "description": desc, "neon": None, "funke": None,
                      "chapter": chapter, "start_word": idx, "texts": [], "numbers": [],
                      "camera": None, "parent": parent})

    def tail_start():
        """Beginn des letzten Satzes vor idx: dort startet ein TEXT vom Kapitelende."""
        before = [w for w in sentence_starts if w < idx]
        return before[-1] if before else max(idx - 1, 0)

    # Anweisungen direkt vor einer Kapitelüberschrift (ohne Wörter dazwischen) gehören
    # zum Ende des Kapitels davor: sie beginnen mit dessen letztem Satz.
    tail = set()
    for i, ev in enumerate(events):
        if ev[0] == "chapter":
            j = i - 1
            while j >= 0 and events[j][0] not in ("words", "chapter"):
                tail.add(j)
                j -= 1

    for n_ev, ev in enumerate(events):
        kind = ev[0]
        real_idx = idx
        if n_ev in tail and kind != "PAUSE":
            idx = tail_start()
            if kind in ("TEXT", "ZAHL"):
                shots[-1]["texts" if kind == "TEXT" else "numbers"].append({"text": ev[1], "at_word": idx})
                idx = real_idx
                continue
        if kind == "chapter":
            chapter, chapter_open = ev[1], True
        elif kind in ("BILD", "FUNKE-SZENE", "REAL"):
            new_shot({"BILD": "scene", "FUNKE-SZENE": "mascot_scene", "REAL": "real_clip"}[kind], ev[1])
            chapter_open = False
        elif kind == "NEON" and shots:
            shots[-1]["neon"] = ev[1]
        elif kind == "FUNKE" and shots:
            shots[-1]["funke"] = {"action": ev[1], "pose": guess_pose(ev[1]), "at_word": idx}
        elif kind == "TEXT":
            pending_text.append({"text": ev[1], "at_word": idx})
        elif kind == "ZAHL":
            pending_text.append({"text": ev[1], "at_word": idx, "number": True})
        elif kind == "KAMERA" and shots:
            shots[-1]["camera"] = camera_move(ev[1])
        elif kind == "words":
            if not shots:
                new_shot("scene", "")
            elif chapter_open and shots[-1]["start_word"] < idx:
                # neues Kapitel ohne eigenes BILD: trotzdem neues Bild am Kapitelanfang
                new_shot("scene", "", parent=shots[-1])
            chapter_open = False
            n, text = ev[1], ev[2]
            for m in re.finditer(r"(?:^|(?<=[.!?:]\s))\S", text):
                sentence_starts.append(idx + len(text[:m.start()].split()))
            for p in pending_text:
                shots[-1]["numbers" if p.pop("number", False) else "texts"].append(p)
            pending_text = []
            idx += n
            continue
        idx = real_idx
    if shots and pending_text:
        for p in pending_text:
            shots[-1]["numbers" if p.get("number") else "texts"].append({"text": p["text"], "at_word": tail_start()})

    # Einstellungen ohne eigenes Wort (zwei BILD direkt hintereinander) fallen weg
    dropped = []
    for i in range(len(shots) - 1, -1, -1):
        nxt = shots[i + 1]["start_word"] if i + 1 < len(shots) else len(words)
        if shots[i]["start_word"] >= nxt and len(shots) > 1:
            gone = shots.pop(i)
            dropped.append(gone["description"])
            target = shots[i] if i < len(shots) else shots[i - 1]
            target["texts"] = gone["texts"] + target["texts"]
            target["numbers"] = gone["numbers"] + target["numbers"]
            target["camera"] = target["camera"] or gone["camera"]
            target["funke"] = target["funke"] or gone["funke"]

    for i, s in enumerate(shots):
        s["start"] = round(0.0 if i == 0 else t(s["start_word"]), 3)
    for i, s in enumerate(shots):
        s["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else round(duration, 3)

    # Lange Einstellungen teilen: am liebsten an Satzanfängen, sonst nach Komma, sonst an irgendeinem Wort
    def cut_candidates(cur):
        lo, hi = cur["start"] + 4, cur["end"] - 4
        target = cur["start"] + min(max_shot - 1, (cur["end"] - cur["start"]) / 2)
        in_range = [w for w in range(cur["start_word"] + 1, len(words)) if lo <= t(w) <= hi]
        for pick in (lambda w: w in sentence_starts,
                     lambda w: words[w - 1]["word"].endswith((",", ";", "–")),
                     lambda w: True):
            cands = [w for w in in_range if pick(w) and t(w) <= cur["start"] + max_shot]
            if cands:
                return min(cands, key=lambda w: abs(t(w) - target))
        return None

    result = []
    for s in shots:
        pieces = [s]
        limit = CLIP_SECONDS[1] if s["kind"] == "real_clip" else max_shot
        while pieces[-1]["end"] - pieces[-1]["start"] > limit:
            cur = pieces[-1]
            cut = cut_candidates(cur)
            if cut is None:
                break
            child = {"kind": "scene", "description": "", "neon": None, "funke": None,
                     "chapter": cur["chapter"], "start_word": cut, "texts": [], "numbers": [], "camera": None,
                     "start": round(t(cut), 3), "end": cur["end"], "parent": s}
            cur["end"] = child["start"]
            pieces.append(child)
        result.extend(pieces)

    out, ids = [], {}
    for n, s in enumerate(result, 1):
        sid = f"{n:03d}"
        ids[id(s)] = sid
        entry = {
            "id": sid, "start": s["start"], "end": s["end"], "chapter": s["chapter"],
            "kind": s["kind"], "description": s["description"], "neon": s["neon"],
            "prompt": None, "image": f"assets/{sid}.png", "funke": None, "texts": [], "numbers": [],
            "camera": s["camera"],
            "spoken": " ".join(w["word"] for w in words if s["start"] <= w["start"] < s["end"]),
        }
        if s["kind"] == "real_clip":
            entry["image"] = None
            entry["clip"] = f"assets/{sid}.mp4"
        if s["parent"] is not None:
            entry["derived_from"] = ids.get(id(s["parent"]))
        out.append(entry)
        s["_entry"] = entry

    # Funke und Texte der Einstellung zuordnen, in deren Zeit sie fallen
    def owner(time):
        return next((e for e in reversed(out) if e["start"] <= time), out[0])
    for s in shots:
        if s["funke"]:
            start = round(max(s["start"], t(s["funke"]["at_word"])), 3)
            owner(start)["funke"] = {"action": s["funke"]["action"], "pose": s["funke"]["pose"], "start": start}
        for key in ("texts", "numbers"):
            for x in s[key]:
                start = round(t(x["at_word"]), 3)
                owner(start)[key].append({"text": x["text"], "start": start})
    return out, dropped


def write_md(path, shots, duration):
    lines = [f"# Storyboard ({duration / 60:.1f} min, {len(shots)} Einstellungen)", "",
             "| # | Zeit | Länge | Art | Bild | Funke | Text |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for s in shots:
        m, sec = divmod(int(s["start"]), 60)
        desc = s["description"] or f"*(neu, abgeleitet von {s.get('derived_from')})*"
        if s["prompt"]:
            scene = s["prompt"].split("Scene: ", 1)[-1].split(" Avoid:", 1)[0]
            desc += f"<br>`{scene[:110]}{'…' if len(scene) > 110 else ''}`"
        funke = f"{s['funke']['pose'] or '?'}: {s['funke']['action']}" if s["funke"] else ""
        texts = " · ".join([x["text"] for x in s["texts"]] + [f"**{x['text']}**" for x in s.get("numbers", [])])
        lines.append(f"| {s['id']} | {m}:{sec:02d} | {s['end'] - s['start']:.1f} s | {s['kind']} | {desc} | {funke} | {texts} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Storyboard-Entwurf aus Skript und Zeitstempeln")
    ap.add_argument("video")
    ap.add_argument("--max-shot", type=float, default=10.0, help="längste Einstellung in Sekunden")
    ap.add_argument("--force", action="store_true", help="vorhandenes storyboard.json überschreiben")
    ap.add_argument("--finish", action="store_true",
                    help="fertiges storyboard.json prüfen (Prompts, Posen) und Status storyboard setzen")
    args = ap.parse_args()

    video = pathlib.Path(args.video)
    video = video if video.is_absolute() else (ROOT / video).resolve()
    status_file = video / "status"
    status = status_file.read_text(encoding="utf-8").strip() if status_file.exists() else ""
    if status not in ("vertont", "storyboard"):
        raise SystemExit(f"Status ist '{status}', erwartet 'vertont'.")
    if args.finish:
        return finish(video, status_file)
    ts = json.loads((video / "timestamps.json").read_text(encoding="utf-8"))
    target = video / "storyboard.json"
    if target.exists() and not args.force:
        raise SystemExit("storyboard.json existiert schon (Prompts von Claude?). Mit --force neu bauen.")

    events = parse(video / "script.md")
    spoken_words = sum(e[1] for e in events if e[0] == "words")
    if abs(spoken_words - len(ts["words"])) > 3:
        print(f"Warnung: Skript hat {spoken_words} Wörter, Zeitstempel {len(ts['words'])}. "
              "Wurde das Skript nach der Vertonung geändert?")

    shots, dropped = build(events, ts["words"], ts["duration"], args.max_shot)
    lengths = [s["end"] - s["start"] for s in shots]
    n_scene = sum(1 for s in shots if s["kind"] == "scene")
    n_mascot = sum(1 for s in shots if s["kind"] == "mascot_scene")
    open_prompts = sum(1 for s in shots if not s["description"])
    real = [s for s in shots if s["kind"] == "real_clip"]
    real_s = sum(min(CLIP_SECONDS[1], max(CLIP_SECONDS[0], round(s["end"] - s["start"] + 0.45))) for s in real)
    cost = n_scene * SCENE_USD + n_mascot * MASCOT_USD
    clip_cost = real_s * CLIP_USD_PER_S

    target.write_text(json.dumps({
        "duration": ts["duration"], "voice": "voice.mp3", "max_shot": args.max_shot,
        "estimated_image_cost_usd": round(cost, 3),
        "estimated_clip_cost_usd": round(clip_cost, 2), "shots": shots}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    write_md(video / "storyboard.md", shots, ts["duration"])
    print(f"{len(shots)} Einstellungen, {min(lengths):.1f} bis {max(lengths):.1f} s, "
          f"{open_prompts} ohne Bildidee, Bildkosten ca. {cost:.2f} $")
    if real:
        print(f"{len(real)} realistische Clips, {real_s} s, Muse Video 2 ca. {clip_cost:.2f} $ (offizieller Preis)")
        if real_s > REAL_SECONDS_TARGET:
            print(f"Warnung: mehr als {REAL_SECONDS_TARGET} s realistisch, REAL-Stellen kürzen (Kosten).")
    for d in dropped:
        print(f"Ohne Sprechtext, entfernt (Bildidee ggf. in die nächste Einstellung): {d[:70]}")
    too_long = [s["id"] for s in shots if s["end"] - s["start"] > args.max_shot and s["kind"] != "real_clip"]
    if too_long:
        print(f"Länger als {args.max_shot:.0f} s (nicht teilbar): {', '.join(too_long)}")
    no_pose = [s["id"] for s in shots if s["funke"] and not s["funke"]["pose"]]
    if no_pose:
        print(f"Funke ohne passende Pose (im Skill wählen oder FUNKE-SZENE): {', '.join(no_pose)}")


def finish(video, status_file):
    data = json.loads((video / "storyboard.json").read_text(encoding="utf-8"))
    problems = []
    for s in data["shots"]:
        if s["kind"] == "real_clip":
            secs = s.get("clip_seconds") or (s["end"] - s["start"])
            if not s.get("prompt"):
                problems.append(f"{s['id']}: kein Prompt für den Clip")
            if not CLIP_SECONDS[0] - 0.5 <= secs <= CLIP_SECONDS[1]:
                problems.append(f"{s['id']}: Clip {secs:.1f} s, erlaubt {CLIP_SECONDS[0]} bis {CLIP_SECONDS[1]} s")
            continue
        if not s.get("prompt"):
            problems.append(f"{s['id']}: kein Prompt")
        elif "no text" not in s["prompt"].lower():
            problems.append(f"{s['id']}: Stil-Präfix fehlt")
        if s["kind"] == "scene" and s["funke"] and s["funke"]["pose"] not in POSES:
            problems.append(f"{s['id']}: Funke-Pose '{s['funke']['pose']}' gibt es nicht")
        if s["end"] - s["start"] > data["max_shot"] + 0.01:
            problems.append(f"{s['id']}: länger als {data['max_shot']:.0f} s")
    if problems:
        print("Noch nicht fertig:\n  " + "\n  ".join(problems))
        return 1
    status_file.write_text("storyboard\n", encoding="utf-8")
    print(f"Storyboard fertig, {len(data['shots'])} Einstellungen. Status: storyboard")
    return 0


if __name__ == "__main__":
    sys.exit(main())
