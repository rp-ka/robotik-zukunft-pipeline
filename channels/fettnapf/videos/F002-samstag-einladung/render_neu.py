"""F002 Neu-Render (RP 23.12.2026, Karte „Ja, neu rendern“): ohne Standbilder. Hook-Text ab dem ersten Bild über die laufende Szene
von Clip 1a (Zoom-Punch), kein Frage-Standbild nach Clip 2, kein Endstandbild, Ende als Loop. Untertitel satzweise ab dem gesprochenen
Wort (Whisper medium, Abweichung höchstens 0,2 s), Pointen eigene Blöcke, „UMZUG“ und „KRASS.“ erst zum Wort.
Schreibt render_neu.mp4; render.mp4 und distribute/upload.mp4 bleiben unverändert.
    python channels/fettnapf/videos/F002-samstag-einladung/render_neu.py
"""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp_neu"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = "C:/Windows/Fonts/arialbd.ttf"; IMPACT = "C:/Windows/Fonts/impact.ttf"
VF = f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,setsar=1"
AF = "aresample=48000,aformat=channel_layouts=stereo"
INTRO, FREEZE, END = 2.0, 2.0, 1.8
# (Clip, Start, Länge): 1b ohne die Fremdstimme am Anfang, 4 ohne das Anschlussbild von Jonas
CUTS = [("clip1a.mp4", 0.0, 5.0), ("clip1b.mp4", 2.25, 2.75), ("clip2.mp4", 0.0, 8.0),
        ("clip3.mp4", 0.0, 10.0), ("clip4.mp4", 1.0, 7.0), ("clip4b.mp4", 0.0, 4.0)]


def run(cmd):
    subprocess.run(cmd, check=True)


def text_png(name, parts, size, max_w=960):
    """parts = [(text, farbe)] oder [(text, farbe, größe)]; umbrechen, Kontur schwarz, transparent."""
    words = [(w, p[1], p[2] if len(p) > 2 else size) for p in parts for w in p[0].split()]
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    F = lambda s: ImageFont.truetype(FONT, s)
    wl = lambda ln: sum(d.textlength(w + " ", font=F(s)) for w, _, s in ln) - d.textlength(" ", font=F(ln[-1][2]))
    lines, cur = [], []
    for w in words:
        if cur and wl(cur + [w]) > max_w: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur)
    lhs = [int(max(s for _, _, s in ln) * 1.2) for ln in lines]
    sw = max(4, size // 12)
    img = Image.new("RGBA", (W, sum(lhs) + 2 * sw), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y = sw
    for ln, lh in zip(lines, lhs):
        x = (W - wl(ln)) / 2
        for w, c, s in ln:
            d.text((x, y + lh - s * 1.2 + (lh - s * 1.2) * 0 ), w, font=F(s), fill=c, stroke_width=max(4, s // 12), stroke_fill="black")
            x += d.textlength(w + " ", font=F(s))
        y += lh
    p = TMP / f"{name}.png"; img.save(p); return p


def still_seg(png, dur, out, extra_vf="", audio=None):
    a = ["-i", str(audio)] if audio else ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]
    af = ["-af", f"{AF},apad", "-t", str(dur)] if audio else []
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(dur), "-i", str(png), *a, "-vf", VF + extra_vf, *af,
         "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)])
    return out




def cut(src, ss, dur, out):
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-t", str(dur), "-i", str(C / src), "-vf", VF, "-af", AF + ",apad", "-t", str(dur),
         "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", str(out)])
    return out


def last_png(src, name):
    p = TMP / name
    run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", str(C / src), "-frames:v", "1", "-update", "1", str(p)])
    return p


POP = TMP / "pop.wav"
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "aevalsrc='0.5*sin(2*PI*(300+2200*t)*t)*exp(-22*t)':s=48000:d=0.25", "-ac", "2", str(POP)])
segs = []
T = {}; t = 0.0; prev = None
for i, c in enumerate(CUTS):
    if c == "FREEZE":
        segs.append(still_seg(last_png(prev, "last2.png"), FREEZE, TMP / "freeze.mp4", ",eq=brightness=-0.12")); T["freeze"] = t; t += FREEZE
    elif c == "END":
        segs.append(still_seg(last_png(prev, "last4b.png"), END, TMP / "end.mp4")); T["end"] = t; t += END
    else:
        src, ss, dur = c; segs.append(cut(src, ss, dur, TMP / f"s{i}.mp4")); T[src.split(".")[0][4:]] = t; t += dur; prev = src
TOTAL = t
base = TMP / "base.mp4"
ins = [x for s in segs for x in ("-i", str(s))]
fc = "".join(f"[{i}:v][{i}:a]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", str(base)])


def sticker(name, scale):
    f = ImageFont.truetype(IMPACT, int(170 * scale)); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = d.textlength("KRASS.", font=f); pad = int(30 * scale)
    img = Image.new("RGBA", (int(w + 2 * pad), int(170 * scale * 1.3 + 2 * pad)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), int(30 * scale), fill="white", outline="black", width=int(10 * scale))
    d.text((pad, pad), "KRASS.", font=f, fill=RED, stroke_width=int(6 * scale), stroke_fill="black")
    img = img.rotate(12, expand=True, resample=Image.BICUBIC)
    full = Image.new("RGBA", (W, img.height), (0, 0, 0, 0)); full.alpha_composite(img, ((W - img.width) // 2 + 120, 0))
    p = TMP / f"{name}.png"; full.save(p); return p


ov = []
ov.append((text_png("name_sophie", [("KOLLEGIN", "white"), ("SOPHIE", RED)], 72), 900, T["1a"] + 2.5, T["1a"] + 4.9))
ov.append((text_png("name_tim", [("TIM", RED)], 72), 900, T["1b"] + 0.0, T["1b"] + 2.0))
ov.append((text_png("name_jonas", [("JONAS", RED)], 72), 900, T["3"] + 6.2, T["3"] + 8.2))
ov.append((text_png("umzug", [("UMZUG", RED)], 150), 1130, T["3"] + 3.94, T["3"] + 5.6))
KRASS = 2.15  # „Krass“ laut Whisper 1,8 s, hörbarer Einsatz 2,1 s
ov.append((sticker("krass_big", 1.25), 760, T["4b"] + KRASS, T["4b"] + KRASS + 0.12))
ov.append((sticker("krass", 1.0), 780, T["4b"] + KRASS + 0.12, TOTAL))
SUB = [("1a", 0.0, 2.2, [("Du, hast du Samstag Zeit?", "white")]),
       ("1a", 2.38, 3.5, [("Ich bräuchte dich.", "white")]),
       ("1a", 3.54, 5.0, [("Zieh was Bequemes an.", "white")]),
       ("1b", 0.0, 1.05, [("Ganz ehrlich?", "white")]),
       ("1b", 1.6, 2.75, [("… Safe.", "white")]),
       ("2", 3.16, 5.6, [("Bequem heißt: Sie will's entspannt.", "white")]),
       ("2", 5.78, 7.6, [("Hemd geht immer, wa?", "white")]),
       ("3", 2.14, 3.0, [("… Mei.", "white")]),
       ("3", 3.1, 3.92, [("Sind die Blumen …", "white")]),
       ("3", 3.94, 5.6, [("… für die Umzugskisten?", "white")]),
       ("3", 7.0, 8.5, [("… Digga.", "white")]),
       ("3", 8.54, 9.9, [("Im Hemd.", "white")]),
       ("4", 2.45, 4.56, [("Nächsten Samstag hab ich übrigens frei.", "white")]),
       ("4", 4.58, 6.2, [("Ohne Kisten.", "white")]),
       ("4", 6.35, 7.0, [("… Safe.", "white")]),
       ("4b", KRASS, 4.0, [("… Krass.", "white")])]
for k, (c, s_, e, parts) in enumerate(SUB):
    ov.append((text_png(f"sub{k}", parts, 64), 1385, T[c] + s_, T[c] + e))
HOOK = text_png("hook", [("Ich", "white", 70), ("dachte,", "white", 70), ("es", "white", 70), ("ist", "white", 70), ("ein", "white", 70), ("Date.", RED, 84),
                         ("Ich", "white", 70), ("hatte", "white", 70), ("Blumen", "white", 70), ("dabei.", "white", 70)], 70, max_w=1050)
inputs, chain, last = ["-loop", "1", "-framerate", "30", "-i", str(HOOK)], [], "[0:v]"
hh = Image.open(HOOK).height
chain.append("[1:v]scale=w='trunc(iw*(1+0.18*max(0\\,1-t/0.3))/2)*2':h=-2:eval=frame[hk]")
chain.append(f"[0:v][hk]overlay=x='(W-w)/2':y='24-(h-{hh})/2':enable='between(t,0,2.5)'[vh]"); last = "[vh]"
OFF = 1
for i, (p, y, s, e) in enumerate(ov, 1 + OFF):
    inputs += ["-loop", "1", "-framerate", "30", "-i", str(p)]
    chain.append(f"{last}[{i}:v]overlay=0:{y}:enable='between(t,{s:.2f},{e:.2f})'[v{i}]"); last = f"[v{i}]"
pop_ms = int((T["4b"] + KRASS) * 1000)
inputs += ["-i", str(POP)]; ip = len(ov) + 1 + OFF
out = HERE / "render_neu.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), *inputs, "-filter_complex",
     ";".join(chain) + f";[{ip}:a]adelay={pop_ms}|{pop_ms}[p];[0:a][p]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
     "-map", last, "-map", "[a]", "-t", f"{TOTAL:.2f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
print("Fertig:", out, f"{TOTAL:.1f} s", {k: round(v, 2) for k, v in T.items()})
