"""G001 render: drei Clips, bewegte Titelkarte über Clip 1, Untertitel zum gesprochenen Wort, Klick beim Drücken. Den Ampelton bringt Clip 3 selbst mit.
    python scripts/sprechzeiten.py --modell medium <Ordner>/clips/clip1.mp4 clip2.mp4 clip3.mp4     # zuerst
    python channels/fettnapf/videos/G001-legion-ampel/render.py
zeiten.json (optional) korrigiert von Hand: {"schnitt": {"2": [[0, 6]]}, "worte": {"3": [[start, ende], ...]}, "klick": 0.8, "gruen": [1.2, 3.5]}
"schnitt" sind die behaltenen Bereiche eines Clips, optional mit Tempo ([1.9, 4.3, 2.2] = 2,2-fach, kürzt Stille ohne Bildsprung), "worte" die Zeilen in Reihenfolge, "klick"/"gruen" Sekunden in Clip 3.
"""
import json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = next(f for f in ("C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if pathlib.Path(f).exists())
LEN = {1: 9.0, 2: 6.0, 3: 9.0}
LINES = {1: ["Warum geht ihr nicht?", "Es ist rot.", "Wie lange schon?", "Seit zweitausend Jahren."],
         2: ["Habt ihr gedrückt?", "… Drücken?"],
         3: ["Vorwärts!", "… Halt.", "Drückst du noch mal?"]}
KEY = {"rot.", "zweitausend", "gedrückt?", "Drücken?", "Halt.", "noch"}  # ein Schlüsselwort pro Satz in Napf-Rot
SUB_Y = {1: 1390, 2: 900, 3: 1390}  # Clip 2: über der Brust des Zenturios, nicht auf Kind oder Knopf
HOOK, HOOK_END = [("Würdest du hier", "white"), ("warten?", RED)], 2.4
HOOK_X = -80  # Titel nach links, damit das rote Ampelmännchen frei bleibt
ENG_ZOOM, ENG = 1.22, {1: (4.0, 8.0), 3: (2.4, 4.4)}  # Clip: voll enger bis, zurück auf ganzes Bild ab (Sekunden im Clip)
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
    counts = [len(l.replace("… ", "").split()) for l in LINES[n]]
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


def ausschnitt(n, a, v):
    """Clip füllt das Bild. Wo Füße auf der Fahrbahn zu sehen wären, enger und oben angelegt, dann weich zurück auf das volle Bild."""
    if n not in ENG:
        return f"scale={W}:{H}:flags=lanczos"
    von, bis = ENG[n]
    w = f"clip(({a}+t*{v}-{von})/{bis-von},0,1)"; z = f"(1+{ENG_ZOOM-1:.2f}*(1-{w}*{w}*(3-2*{w})))"
    return (f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=lanczos,"
            f"crop={W}:{H}:x='0.6*(iw-{W})':y=0")


TOTAL = sum((b - a) / v for n in KEEP for a, b, v in KEEP[n])
# 1. Grundspur
fc, tags, k = [], "", 0
for n in KEEP:
    for a, b, v in KEEP[n]:
        fc.append(f"[{n-1}:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{v},fps=30,{ausschnitt(n, a, v)},format=yuv420p,setsar=1[v{k}]")
        fc.append(f"[{n-1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={v},aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{(b-a)/v}[a{k}]")
        tags += f"[v{k}][a{k}]"; k += 1
klick, (g0, g1) = T.get("klick", 0.8), T.get("gruen", [1.5, 3.5])
kl, ga, gb = to_out(3, klick), to_out(3, g0), to_out(3, g1)
fc.append(tags + f"concat=n={k}:v=1:a=1[base][mix0]")
fc.append(f"aevalsrc='0.5*sin(2*PI*1700*t)*exp(-90*t)':d=0.08:s=48000,aformat=channel_layouts=stereo,adelay={int(kl*1000)}:all=1[klick]")
fc.append("[mix0][klick]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000[aout]")
# 2. Einblendungen: (png, y, start, ende)
subs = []
for n, lines in LINES.items():
    times = line_times(n)
    for i, ((s, e), line) in enumerate(zip(times, lines)):
        nxt = times[i + 1][0] if i + 1 < len(times) else LEN[n]
        parts = [(w, RED if w in KEY else "white") for w in line.split()]
        subs.append((text_png(f"sub{n}{i}", parts, 76), SUB_Y[n], to_out(n, s), to_out(n, min(e + 0.4, nxt - 0.03, LEN[n]))))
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
