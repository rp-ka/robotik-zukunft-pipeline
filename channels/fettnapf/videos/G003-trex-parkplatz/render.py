"""G003 render: drei Clips mit Ton-Vorlauf an den Schnitten, bewegte Titelkarte, Namensschild, Untertitel zum gesprochenen Wort, Münzklappern.
    python scripts/sprechzeiten.py --modell medium <Ordner>/clips/clip1.mp4 clip2.mp4 clip3.mp4     # zuerst
    python channels/fettnapf/videos/G003-trex-parkplatz/render.py
zeiten.json (optional) korrigiert von Hand: {"schnitt": {"2": [[0, 6]]}, "worte": {"3": [[start, ende], ...]}, "muenze": 6.5}
"schnitt" sind die behaltenen Bereiche eines Clips, optional mit Tempo ([1.9, 4.3, 2.2] = 2,2-fach, kürzt Stille ohne Bildsprung), "worte" die Zeilen in Reihenfolge, "muenze" Sekunde des Einwurfs in Clip 3.
"""
import json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = next(f for f in ("C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if pathlib.Path(f).exists())
LEN = {1: 7.0, 2: 6.0, 3: 10.0}
LINES = {1: ["Quer auf zwei Plätzen.", "Und kein Parkschein."],
         2: ["Davon wird's auch nicht billiger."],
         3: ["Ach so.", "Und jetzt noch mal.", "Sind ja immerhin zwei Plätze."]}
KEY = {"zwei", "billiger.", "immerhin"}  # Schlüsselwörter in Napf-Rot
SUB_Y = {1: 1270, 2: 1300, 3: 1300}  # nach dem Dreh prüfen: nie auf Gesicht, Kralle oder Münzschlitz
VORLAUF = {2: 0.2, 3: 0.3}  # Ton von Clip n beginnt so viel vor dem Bild, soweit in Clip n davor Material ist
HOOK, HOOK_END = [("Das wird jetzt", "white"), ("teuer.", RED)], 2.3
HOOK_X = 0
SCHILD, SCHILD_Y = "Dr. Berger · Ordnungsamt", 1500
GAG, GAG_Y = (0.8, 2.3), 260  # „KOMMT NICHT RAN.“ in Clip 3
T = json.loads((HERE / "zeiten.json").read_text(encoding="utf-8")) if (HERE / "zeiten.json").exists() else {}
KEEP = {n: [(*x, 1.0)[:3] for x in T.get("schnitt", {}).get(str(n), [[0, LEN[n]]])] for n in LEN}  # (von, bis, Tempo)


def run(cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def text_png(name, parts, size, max_w=880):
    f = ImageFont.truetype(FONT, size); sw = max(4, size // 8)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines, cur = [], []
    for w, c in [(w, c) for t, c in parts for w in t.split()]:
        if cur and d.textlength(" ".join(x for x, _ in cur + [(w, c)]), font=f) > max_w:
            lines.append(cur); cur = []
        cur.append((w, c))
    lines.append(cur)
    lh = int(size * 1.2); img = Image.new("RGBA", (W, lh * len(lines) + 2 * sw), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        x = (W - d.textlength(" ".join(w for w, _ in ln), font=f)) / 2
        for w, c in ln:
            d.text((x, sw + i * lh), w, font=f, fill=c, stroke_width=sw, stroke_fill="black")
            x += d.textlength(w + " ", font=f)
    p = TMP / f"{name}.png"; img.save(p); return p


def line_times(n):
    """Start und Ende je Zeile in Clip n: von Hand, sonst aus den Whisper-Wörtern der Reihe nach."""
    if str(n) in T.get("worte", {}):
        return T["worte"][str(n)]
    words = [w for s in json.loads((C / f"clip{n}_words.json").read_text(encoding="utf-8")) for w in s["words"]]
    counts = [len(l.split()) for l in LINES[n]]
    if len(words) != sum(counts):
        raise SystemExit(f"Clip {n}: Whisper hört {len(words)} Wörter statt {sum(counts)}. Zeiten in zeiten.json unter worte eintragen.")
    out, i = [], 0
    for c in counts:
        out.append([words[i]["start"], words[i + c - 1]["end"]]); i += c
    return out


def to_out(n, t):
    """Zeit in Clip n auf die geschnittene Zeitachse, None wenn weggeschnitten."""
    pos = sum((b - a) / v for m in range(1, n) for a, b, v in KEEP[m])
    for a, b, v in KEEP[n]:
        if t < a:
            return pos
        if t <= b:
            return pos + (t - a) / v
        pos += (b - a) / v
    return pos


TOTAL = sum((b - a) / v for n in KEEP for a, b, v in KEEP[n])
# 1. Grundspur
fc, tags, atags, k = [], "", "", 0
for n in KEEP:
    for a, b, v in KEEP[n]:
        fc.append(f"[{n-1}:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{v},scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,setsar=1[v{k}]")
        vor = min(VORLAUF.get(n, 0), a) if (a, b, v) == KEEP[n][0] else 0  # Ton früher als Bild
        nach = min(VORLAUF.get(n + 1, 0), KEEP[n + 1][0][0]) if n + 1 in KEEP and (a, b, v) == KEEP[n][-1] else 0
        fc.append(f"[{n-1}:a]atrim={a-vor}:{b-nach*v},asetpts=PTS-STARTPTS,atempo={v},aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{(b-a)/v+vor-nach}[a{k}]")
        tags += f"[v{k}]"; atags += f"[a{k}]"; k += 1
mz = to_out(3, T.get("muenze", 6.5))
fc.append(tags + f"concat=n={k}:v=1:a=0[base]")
fc.append(atags + f"concat=n={k}:v=0:a=1[mix0]")
fc.append(f"aevalsrc='(0.16*sin(2*PI*3100*t)+0.12*sin(2*PI*4700*t))*(exp(-28*t)+0.7*gte(t,0.12)*exp(-34*(t-0.12))+0.4*gte(t,0.21)*exp(-40*(t-0.21)))':d=0.5:s=48000,aformat=channel_layouts=stereo,adelay={int(mz*1000)}:all=1[muenze]")
fc.append("[mix0][muenze]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000[aout]")
# 2. Einblendungen: (png, y, start, ende)
subs = []
for n, lines in LINES.items():
    times = line_times(n)
    for i, ((s, e), line) in enumerate(zip(times, lines)):
        nxt = times[i + 1][0] if i + 1 < len(times) else LEN[n]
        parts = [(w, RED if w in KEY else "white") for w in line.split()]
        subs.append((text_png(f"sub{n}{i}", parts, 76), SUB_Y[n], to_out(n, s), to_out(n, min(e + 0.4, nxt - 0.03, LEN[n]))))
subs.append((text_png("schild", [(SCHILD, "white")], 46), SCHILD_Y, HOOK_END, to_out(1, LEN[1])))
subs.append((text_png("gag", [("KOMMT NICHT RAN.", RED)], 100), GAG_Y, to_out(3, GAG[0]), to_out(3, GAG[1])))
inputs = [x for n in KEEP for x in ("-i", C / f"clip{n}.mp4")]
last, idx = "[base]", len(KEEP)
for i, (p, y, a, b) in enumerate(subs):
    inputs += ["-loop", "1", "-framerate", "30", "-t", f"{TOTAL:.2f}", "-i", p]
    fc.append(f"{last}[{idx}:v]overlay=0:{y}:enable='between(t,{a:.2f},{b:.2f})'[o{i}]"); last = f"[o{i}]"; idx += 1
inputs += ["-loop", "1", "-framerate", "30", "-t", "3", "-i", text_png("hook", HOOK, 118),
           "-loop", "1", "-framerate", "30", "-t", "3", "-i", text_png("reihe", [("Ganz normal in Deutschland", "white")], 44)]
# Zoom-Punch: 12 % größer in den ersten 0,25 s, steht ab dem allerersten Bild
fc.append(f"[{idx}:v]scale=w='trunc({W}*(1+0.12*max(0,1-t/0.25))/2)*2':h=-2:eval=frame[hk]")
fc.append(f"{last}[hk]overlay=x='(W-w)/2{HOOK_X:+d}':y=230:eval=frame:enable='lt(t,{HOOK_END})'[h1]")
fc.append(f"[h1][{idx+1}:v]overlay={HOOK_X}:150:enable='lt(t,{HOOK_END})'[vout]")
out = HERE / "render.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{TOTAL:.2f}",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
print("Fertig:", out, f"{TOTAL:.1f} s")
