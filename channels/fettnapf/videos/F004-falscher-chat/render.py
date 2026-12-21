"""F004 Render: Titelkarte (Zoom-Punch + Ton) → Chat 1 → Clip A (v2, ab 1,5 s) → Mitmach-Standbild → Chat 2 → Clip B → Endbild.
Einblendungen und Untertitel (Zeiten aus whisper) im unteren Drittel, „DAS“ groß in Napf-Rot, Namensschilder beim ersten Auftritt.
    python channels/fettnapf/videos/F004-falscher-chat/make_cards.py
    python channels/fettnapf/videos/F004-falscher-chat/render.py
"""
import pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_cards as mc  # noqa: E402
C = HERE / "clips"; TMP = HERE / "render_tmp"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = "C:/Windows/Fonts/arialbd.ttf"
A_SRC, A_IN, A_LEN = "clipA_v2.mp4", 1.5, 6.5   # Clip A v2 ab 1,5 s (davor Hintergrundstimme)
B1_SRC, B1_LEN, B2_SRC, B2_LEN = "clipB1_4s.mp4", 4.0, "clipB2.mp4", 4.0  # Stand 77f43bd: Folie 81 statt Schlaftabletten
PAN, SLIDE = 0.4, 2.8  # Whip Pan auf die Folie, Folie stehen lassen
INTRO, FREEZE, END = 2.0, 2.0, 1.6
VF = f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,setsar=1"
AF = "aresample=48000,aformat=channel_layouts=stereo"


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


# Benachrichtigungston (selbst erzeugt)
DING = TMP / "ding.wav"
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
     "aevalsrc='0.35*sin(2*PI*1318*t)*exp(-14*t)+0.25*sin(2*PI*1975*t)*exp(-18*t)':s=48000:d=0.45", "-ac", "2", str(DING)])

segs = []
# 1. Titelkarte mit Zoom-Punch (1,15 → 1,0 in 0,3 s) und Ton
intro = TMP / "intro.mp4"
punch = (f",scale=w='trunc({W}*(1+0.15*max(0\\,1-t/0.3))/2)*2':h='trunc({H}*(1+0.15*max(0\\,1-t/0.3))/2)*2':eval=frame,"
         f"crop={W}:{H}")
still_seg(HERE / "titlecard.png", INTRO, intro, punch, audio=DING); segs.append(intro)

one, two = mc.chat_frames()


def chat_segs(frames, tag):
    out = []
    for i, (png, dur, ding) in enumerate(frames):
        out.append(still_seg(png, dur, TMP / f"{tag}_{i}.mp4", audio=DING if ding else None))
    return out


segs += chat_segs(one, "c1"); T_A = sum(f[1] for f in one) + INTRO
a = TMP / "a.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(A_IN), "-t", str(A_LEN), "-i", str(C / A_SRC), "-vf", VF, "-af", AF,
     "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", str(a)]); segs.append(a)
lastA = TMP / "lastA.png"
run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", str(C / A_SRC), "-frames:v", "1", "-update", "1", str(lastA)])
segs.append(still_seg(lastA, FREEZE, TMP / "freeze.mp4", ",eq=brightness=-0.12"))
T_F = T_A + A_LEN
segs += chat_segs(two, "c2"); T_B = T_F + FREEZE + sum(f[1] for f in two)
def clip_seg(src, dur, out):
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(C / src), "-t", str(dur), "-vf", VF, "-af", AF + ",apad", "-t", str(dur),
         "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", str(out)])
    return out


def last_png(src, name):
    p = TMP / name
    run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", str(C / src), "-frames:v", "1", "-update", "1", str(p)])
    return p


segs.append(clip_seg(B1_SRC, B1_LEN, TMP / "b1.mp4"))
# Whip Pan: letztes Bild B1 nach links raus, Folie von rechts rein, mit Bewegungsunschärfe
from PIL import Image, ImageChops
slide = Image.open(mc.slide81()).convert("RGB")
fromB1 = Image.open(last_png(B1_SRC, "lastB1.png")).convert("RGB").resize((W, H))
pan_dir = TMP / "pan"; pan_dir.mkdir(exist_ok=True)
nf = int(PAN * 30)
for i in range(nf):
    k = (i + 1) / nf; k = k * k * (3 - 2 * k)
    strip = Image.new("RGB", (2 * W, H)); strip.paste(fromB1, (0, 0)); strip.paste(slide, (W, 0))
    acc = None; taps = 9; spread = 260 * (1 - abs(2 * k - 1))
    for t in range(taps):
        off = int(k * W + (t - taps // 2) * spread / taps)
        off = max(0, min(W, off)); fr = strip.crop((off, 0, off + W, H))
        acc = fr if acc is None else Image.blend(acc, fr, 1 / (t + 1))
    acc.save(pan_dir / f"p{i:03d}.png")
WHOOSH, CLICK = TMP / "whoosh.wav", TMP / "click.wav"
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anoisesrc=d={PAN}:c=pink:a=0.5", "-af",
     f"highpass=f=600,lowpass=f=5000,afade=t=in:d={PAN/2}:curve=exp,afade=t=out:st={PAN/2}:d={PAN/2},volume=0.8", "-ac", "2", "-ar", "48000", str(WHOOSH)])
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "aevalsrc='0.6*sin(2*PI*2400*t)*exp(-90*t)+0.3*sin(2*PI*900*t)*exp(-60*t)':s=48000:d=0.12", "-ac", "2", str(CLICK)])
pan = TMP / "pan.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", str(pan_dir / "p%03d.png"), "-i", str(WHOOSH), "-vf", VF,
     "-af", AF, "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-shortest", str(pan)]); segs.append(pan)
# Folie: kleiner Zoom-Punch, Klick + Ding
sl = TMP / "slide.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(SLIDE), "-i", str(HERE / "folie81.png"), "-i", str(CLICK), "-i", str(DING),
     "-filter_complex", f"[0:v]scale=w='trunc({W}*(1.06-0.06*min(1\\,t/0.25))/2)*2':h='trunc({H}*(1.06-0.06*min(1\\,t/0.25))/2)*2':eval=frame,crop={W}:{H},{VF}[v];"
     f"[1:a]{AF}[c];[2:a]{AF},adelay=120|120[d];[c][d]amix=inputs=2:normalize=0,apad,atrim=0:{SLIDE}[a]",
     "-map", "[v]", "-map", "[a]", "-t", str(SLIDE), "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", str(sl)]); segs.append(sl)
segs.append(clip_seg(B2_SRC, B2_LEN, TMP / "b2.mp4"))
segs.append(still_seg(last_png(B2_SRC, "lastB2.png"), END, TMP / "end.mp4"))
T_B1 = T_B; T_S = T_B1 + B1_LEN + PAN; T_B2 = T_S + SLIDE; T_E = T_B2 + B2_LEN; TOTAL = T_E + END

base = TMP / "base.mp4"
ins = [x for s in segs for x in ("-i", str(s))]
fc = "".join(f"[{i}:v][{i}:a]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", str(base)])

# 2. Einblendungen (png, y, start, ende); Zeiten in Clip A relativ zum Schnitt bei 1,5 s
ov = []
ov.append((text_png("name_jonas", [("JONAS", RED)], 72), 900, T_A + 0.1, T_A + 1.9))
ov.append((text_png("name_tim", [("TIM", RED)], 72), 900, T_A + 1.9, T_A + 3.6))
ov.append((text_png("name_berger", [("DR. BERGER", RED), ("· Chefin", "white")], 72), 900, T_B1 + 0.1, T_B1 + 2.4))
ov.append((text_png("mitmach", [("Was würdest du jetzt schreiben?", "white")], 88), 1190, T_F, T_F + FREEZE))
ov.append((text_png("ende", [("Hättest du die Nachricht gelöscht?", "white")], 88), 1190, T_E, TOTAL))
SUB = [  # (start, ende, parts) Clip A v2 (whisper minus 1,5 s) und Clip B (whisper)
    (T_A + 0.3, T_A + 2.35, [("… Tim. … Digga.", "white")]),
    (T_A + 2.4, T_A + 4.7, [("DAS", RED, 120), ("ist der Teamchat.", "white")]),
    (T_A + 4.8, T_A + A_LEN, [("… Wa?", "white")]),
    (T_B1 + 0.0, T_B1 + 3.6, [("Folie", "white"), ("81.", RED), ("Kuchendienst. Ab sofort jede Woche.", "white")]),
    (T_B2 + 0.0, T_B2 + 1.6, [("… Krass.", "white")]),
]
for k, (s, e, parts) in enumerate(SUB):
    ov.append((text_png(f"sub{k}", parts, 64), 1385, s, e))

inputs, chain, last = [], [], "[0:v]"
for i, (p, y, s, e) in enumerate(ov, 1):
    inputs += ["-loop", "1", "-framerate", "30", "-i", str(p)]
    chain.append(f"{last}[{i}:v]overlay=0:{y}:enable='between(t,{s:.2f},{e:.2f})'[v{i}]"); last = f"[v{i}]"
out = HERE / "render.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), *inputs, "-filter_complex", ";".join(chain) + f";[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]",
     "-map", last, "-map", "[a]", "-t", f"{TOTAL:.2f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
print("Fertig:", out, f"{TOTAL:.1f} s", "| Clip A ab", round(T_A, 2), "| Clip B1 ab", round(T_B1, 2), "| Folie ab", round(T_S, 2), "| B2 ab", round(T_B2, 2))
