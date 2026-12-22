"""F001 v2c render (Dialekt, Clip 4 mit umgewandelter Berger-Stimme, Texte im unteren Bereich): Clips + Mitmach-Standbild + Endbild, Einblendungen und Untertitel (Zeiten aus whisper).
    python channels/fettnapf/videos/F001-zug-telefonat/render_v2c.py
"""
import json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips" / "v2"; TMP = HERE / "render_tmp_v2c"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = "C:/Windows/Fonts/arialbd.ttf"
SRC = {1: "clip1.mp4", 2: "clip2.mp4", 3: "clip3.mp4", 4: "clip4_fix2.mp4"}
LEN = {1: 12, 2: 10, 3: 10, 4: 8}
FREEZE, END = 2.0, 1.5
OFF = {1: 0, 2: 12}  # Clip 3 beginnt nach dem 2-s-Standbild
OFF[3] = 22 + FREEZE; OFF[4] = OFF[3] + 10
TOTAL = OFF[4] + 8 + END
# Dialog im Wortlaut des Drehbuchs, Zeiten aus clipN_words.json (Segment i -> Zeile i)
LINES = {1: ["Ganz ehrlich? Die Agentur morgen klingt wie 'ne Sekte, wa.",
             "Und die Chefin hat 'n Alpaka als Profilbild. Wer macht so was?", "Interessant."],
         2: ["Sie machen Kreuzworträtsel, wa?", "Was ist ein Wort mit sieben Buchstaben für peinlich?",
             "Das fällt Ihnen morgen bestimmt ein, gell?"],
         3: ["Moin, ich bin der Tim, ich hab um zehn –", "Herr Okafor. Setzen Sie sich, gell."],
         4: ["Sieben Buchstaben. Blamage. Sie sind eingestellt.", "Ehrliches Feedback ist selten.", "… Safe."]}  # „Safe.“-Zeit von Hand (whisper überhört es im ganzen Clip)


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
ov.append((text_png("hook", [("Ich hab meine Chefin", "white"), ("beleidigt.", RED), ("Einen Tag vorher.", "white")], 72), 1190, 0, 2.0))
ov.append((text_png("mitmach", [("Hättest du's gemerkt?", "white")], 88), 1190, 22, 22 + FREEZE))
ov.append((text_png("blamage", [("B-L-A-M-A-G-E", RED)], 120), 1190, OFF[4] + 1.0, OFF[4] + 2.6))
ov.append((text_png("ende", [("Wärst du am nächsten Tag hingegangen?", "white")], 88), 1190, OFF[4] + 8, TOTAL))
k = 0
for n, lines in LINES.items():
    segsw = json.loads((C / f"clip{n}_words.json").read_text(encoding="utf-8"))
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
out = HERE / "render_v2c.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), *inputs, "-filter_complex", ";".join(chain), "-map", last, "-map", "0:a", "-t", f"{TOTAL:.2f}",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)])
print("Fertig:", out, f"{TOTAL:.1f} s")
