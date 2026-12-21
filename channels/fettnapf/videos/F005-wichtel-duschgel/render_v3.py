"""F005 render v3 (Hook als Titelkarte vor dem Video, Namen der Figuren eingeblendet; Clip 3 v2): Clips + Mitmach-Standbild + Endbild, Einblendungen und Untertitel (Zeiten aus whisper), Texte im unteren Drittel.
    python channels/fettnapf/videos/F005-wichtel-duschgel/render.py
"""
import json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp_v3"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = "C:/Windows/Fonts/arialbd.ttf"
SRC = {1: "clip1.mp4", 2: "clip2.mp4", 3: "clip3_v2.mp4", 4: "clip4.mp4"}
LEN = {1: 10, 2: 10, 3: 10, 4: 8}
FREEZE, END = 2.0, 1.5
YEAR_AT = 4.5  # „2023“ in Clip 3 v2 (whisper)
INTRO = 2.0  # Titelkarte mit Hook vor dem ersten Clip
OFF = {1: INTRO, 2: INTRO + 10}  # Clip 3 beginnt nach dem 2-s-Standbild
OFF[3] = INTRO + 20 + FREEZE; OFF[4] = OFF[3] + 10
TOTAL = OFF[4] + 8 + END
# Dialog im Wortlaut des Drehbuchs, Zeiten aus clipN_words.json (Segment i -> Zeile i)
LINES = {1: ["Duschgel. „Winterzauber“. Da ist 'ne Karte drin. „Für Tim. Frohe Weihnachten, deine Tante Gabi.“",
             "Ich … das ist … Upcycling, wa?"],
         2: ["Schätzelein. Zeig mal das Kärtchen.", "Ganz ehrlich? Ich kann das erklären."],
         3: ["Moment … hinten drauf steht ja noch was!", "„Für Gabi, von Jonas. Weihnachten 2023!“", "… Digga."],
         4: ["Das Ding ist seit drei Jahren unterwegs, Schätzelein. Benutzt hat es noch keiner!", "… Safe."]}


def text_png(name, parts, size, max_w=960, box=False):
    """parts = [(wort, farbe)], umbrechen, weiß/rot mit schwarzer Kontur, transparent."""
    f = ImageFont.truetype(FONT, size); sw = max(4, size // 12)
    words = [(w, c) for t, c in parts for w in t.split()]
    lines, cur = [], []
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for w in words:
        test = " ".join(x for x, _ in cur + [w])
        if cur and d.textlength(test, font=f) > max_w:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    lh = int(size * 1.2); img = Image.new("RGBA", (W, lh * len(lines) + 2 * sw), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        full = " ".join(x for x, _ in ln); x = (W - d.textlength(full, font=f)) / 2
        for w, c in ln:
            d.text((x, sw + i * lh), w, font=f, fill=c, stroke_width=sw, stroke_fill="black")
            x += d.textlength(w + " ", font=f)
    p = TMP / f"{name}.png"; img.save(p); return p


def run(cmd):
    subprocess.run(cmd, check=True)


# 1. Grundspur: Clips skaliert, Standbild nach Clip 2 (abgedunkelt), Endbild
segs = []
vf = f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,setsar=1"
first = HERE / "titlecard.png"  # erstes Bild = Startbild im Feed (make_cards.py)
intro = TMP / "intro.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(INTRO), "-i", str(first), "-f", "lavfi", "-t", str(INTRO), "-i", "anullsrc=r=48000:cl=stereo",
     "-vf", vf, "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-shortest", str(intro)])
segs.append(intro)
for n in (1, 2, 3, 4):
    out = TMP / f"s{n}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(C / SRC[n]), "-vf", vf, "-af", "aresample=48000,aformat=channel_layouts=stereo",
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", str(out)])
    segs.append(out)
    if n in (2, 4):
        still = TMP / f"last{n}.png"
        run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", str(C / SRC[n]), "-frames:v", "1", "-update", "1", str(still)])
        dur = FREEZE if n == 2 else END
        dark = ",eq=brightness=-0.12" if n == 2 else ""
        fz = TMP / f"f{n}.mp4"
        run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(dur), "-i", str(still), "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
             "-vf", vf + dark, "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-shortest", str(fz)])
        segs.append(fz)
lst = TMP / "list.txt"; lst.write_text("".join(f"file '{s.as_posix()}'\n" for s in segs))
base = TMP / "base.mp4"
n = len(segs)
ins = [x for sg in segs for x in ("-i", str(sg))]
fc = "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", str(base)])

# 2. Einblendungen: (png, y, start, ende)
ov = []
for key, parts, a, b in [("jonas", [("COUSIN", "white"), ("JONAS", RED)], OFF[1] + 0.2, OFF[1] + 2.6), ("tim", [("TIM", RED)], OFF[1] + 4.4, OFF[1] + 6.8),
                         ("gabi", [("TANTE", "white"), ("GABI", RED)], OFF[2] + 0.2, OFF[2] + 2.8)]:
    ov.append((text_png("name_" + key, parts, 72), 900, a, b))
ov.append((text_png("mitmach", [("Was würdest du jetzt sagen?", "white")], 88), 1190, INTRO + 20, INTRO + 20 + FREEZE))
ov.append((text_png("jahr", [("2023", RED)], 140), 1140, OFF[3] + YEAR_AT, OFF[3] + YEAR_AT + 2.0))
ov.append((text_png("ende", [("Wer kriegt es nächstes Jahr?", "white")], 88), 1190, OFF[4] + 8, TOTAL))
k = 0
for n, lines in LINES.items():
    segsw = json.loads((C / SRC[n].replace(".mp4", "_words.json")).read_text(encoding="utf-8"))
    if len(segsw) != len(lines):  # Zeilen gleichmäßig über die Sprechzeit verteilen
        a0, a1 = segsw[0]["start"], segsw[-1]["end"]; step = (a1 - a0) / len(lines)
        segsw = [{"start": a0 + i * step, "end": a0 + (i + 1) * step - 0.1} for i in range(len(lines))]
        print(f"Clip {n}: whisper-Segmente passen nicht zu den Zeilen, gleichmäßig verteilt")
    for i, (s, line) in enumerate(zip(segsw, lines)):
        nxt = segsw[i + 1]["start"] if i + 1 < len(segsw) else LEN[n]
        end = min(s["end"] + 0.5, nxt - 0.05, LEN[n])
        ov.append((text_png(f"sub{k}", [(line, "white")], 64), 1385, OFF[n] + max(0, s["start"] - 0.1), OFF[n] + end)); k += 1

inputs, chain, last = [], [], "[0:v]"
for i, (p, y, a, b) in enumerate(ov, 1):
    inputs += ["-loop", "1", "-framerate", "30", "-i", str(p)]
    tag = f"[v{i}]"
    chain.append(f"{last}[{i}:v]overlay=0:{y}:enable='between(t,{a:.2f},{b:.2f})'{tag}"); last = tag
out = HERE / "render_v3.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), *inputs, "-filter_complex", ";".join(chain), "-map", last, "-map", "0:a", "-t", f"{TOTAL:.2f}",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)])
print("Fertig:", out, f"{TOTAL:.1f} s")
