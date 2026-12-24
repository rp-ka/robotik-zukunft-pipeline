"""G003 render: drei Clips mit Ton-Vorlauf an den Schnitten, bewegte Titelkarte, Namensschild, Untertitel zum gesprochenen Wort.
    python scripts/sprechzeiten.py --modell medium <Ordner>/clips/clip1.mp4 clip2.mp4 clip3.mp4     # zuerst
    python channels/fettnapf/videos/G003-trex-parkplatz/render.py
zeiten.json (optional) korrigiert von Hand: {"schnitt": {"2": [[0, 6]]}, "worte": {"3": [[start, ende], ...]}, "muenze": 6.5}
"schnitt" sind die behaltenen Bereiche eines Clips, optional mit Tempo ([1.9, 4.3, 2.2] = 2,2-fach, kürzt Stille ohne Bildsprung), "worte" die Zeilen in Reihenfolge, "muenze" Sekunde des Einwurfs in Clip 3 (das Klappern aus dem Clip wird dort angehoben).
"flicken" ersetzt Ton: {"1": [[von, bis, quelle]]} legt ab "quelle" gleich langen Raumton über von..bis (Clip 1: überzähliges „Zwei“).
Mit --stimme <name> ersetzt die neue Sprachaufnahme aus stimme/<name>/ (siehe stimme.py) Bergers Clip-Ton, Ausgabe render_<name>.mp4.
"winseln" [von, bis] aus Clip 3 erklingt zusätzlich, etwas tiefer, als Tonbrücke über den Schnitt 2 auf 3.
"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = next(f for f in ("C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if pathlib.Path(f).exists())
LEN = {1: 7.0, 2: 6.0, 3: 10.0}
LINES = {1: ["Quer auf zwei Plätzen.", "Und kein Parkschein."],
         2: ["Davon wird's auch nicht billiger."],
         3: ["Ach so.", "Und jetzt noch mal.", "Sind ja immerhin zwei Plätze."]}
KEY = {"zwei", "billiger.", "immerhin"}  # Schlüsselwörter in Napf-Rot
SUB_Y = {1: 1270, 2: 1300, 3: 1490}  # nach dem Dreh prüfen: nie auf Gesicht, Kralle oder Münzschlitz
VORLAUF = {2: 0.2, 3: 0.3}  # Ton von Clip n beginnt so viel vor dem Bild, soweit in Clip n davor Material ist
HOOK, HOOK_END = [("Das wird jetzt", "white"), ("teuer.", RED)], 1.7
HOOK_X = 0
SCHILD, SCHILD_Y = "Dr. Berger · Ordnungsamt", 1500
GAG, GAG_X, GAG_Y = (0.8, 2.5), -290, 330  # „KOMMT NICHT RAN.“ in Clip 3, dreizeilig links auf dem Rumpf, nicht auf dem Kopf
NAH = (0.55, 1.3, 0.48, 0.58)  # Clip 3: nah bis, aufgezogen ab (Sekunden im ersten Schnittbereich), Mitte des Ausschnitts
T = json.loads((HERE / "zeiten.json").read_text(encoding="utf-8")) if (HERE / "zeiten.json").exists() else {}
STIMME = sys.argv[sys.argv.index("--stimme") + 1] if "--stimme" in sys.argv else None
# Neue Stimme: Satz -> (Clip, Mund beginnt, Mund endet); Clip-Ton weg in (von, bis), gefüllt mit Raumton aus (von, bis)
EINSATZ = [(1, 2.72, 3.2), (1, 3.78, 5.0), (1, 5.84, 6.98), (2, 2.56, 4.16), (3, 2.72, 3.42), (3, 6.66, 7.66), (3, 8.22, 9.4)]  # am Bild nachgemessen
PEGEL = [-1, 0, 1, 4, -1, 2, 2]  # dB je Satz: nach dem Brüllen lauter, „Ach sooo“ weicher
STILLE = {1: [(2.3, 3.3, 5.02, 5.42), (3.7, 5.0, 5.02, 5.42), (5.74, 7.0, 5.02, 5.42)], 2: [(2.35, 4.65, 4.9, 5.3)], 3: [(2.62, 3.75, 3.8, 4.4), (6.5, 7.8, 3.8, 4.4), (8.1, 10.0, 3.8, 4.4)]}
if STIMME:  # das überzählige Wort in Clip 1 wird zum „So.“; wo die Betonung Zeit braucht, läuft das Bild etwas langsamer statt die Stimme schneller
    LINES[1][0] = "So. " + LINES[1][0]
    T["schnitt"]["1"] = [[0, 1.0], [1.0, 2.4, 1.6], [2.4, 3.7, 1.2], [3.7, 5.1, 0.9], [5.1, 5.7, 1.2], [5.7, 7.0, 0.74]]; T["flicken"] = {}
    T["schnitt"]["3"] = [[0.3, 1.6], [1.6, 2.6, 1.5], [2.6, 3.45, 0.8], [3.45, 4.3, 2.0], [4.3, 5.75, 1.5], [5.75, 8.1], [8.1, 9.75, 0.9]]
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


# Mitte und Unterkante des Napfs in Clip 1 je Bild (24 B/s, 1080x1920) ab Bild 23, gemessen; davor steht die Kamera
NAPF = [(789, 1124), (788, 1125), (785, 1128), (782, 1132), (777, 1137), (771, 1144), (764, 1151), (756, 1161), (747, 1171), (739, 1182),
        (729, 1193), (719, 1205), (709, 1218), (697, 1230), (686, 1244), (674, 1257), (661, 1270), (648, 1286), (638, 1300), (625, 1314),
        (612, 1328), (602, 1341), (589, 1355), (578, 1369), (568, 1382), (554, 1395), (544, 1406), (535, 1417), (528, 1428), (520, 1438),
        (511, 1448), (502, 1456), (496, 1464), (490, 1471), (487, 1476), (483, 1481), (481, 1484), (479, 1486), (478, 1487)]
HECKE_OBEN = 161  # Oberkante der Hecke unter dem Napf im weiten Bild: Münzschlitz frei, Fuß des Automaten (249) verdeckt


def hecke():
    """Hecke im Vordergrund für den weiten Anfang (RP: Automat stand sonst mitten auf der Fahrbahn). Wächst mit dem Zoom und gleitet unten hinaus."""
    q = Image.open(HERE.parents[1] / "cast/orte/hecke.png").convert("RGB")
    alpha = q.convert("L").point(lambda v: max(0, min(255, (225 - v) * 5))).filter(ImageFilter.MinFilter(3))
    top = round(q.height * 0.322); alpha.paste(255, (0, top + 50, q.width, q.height))
    q = ImageEnhance.Brightness(ImageEnhance.Color(q).enhance(0.55)).enhance(1.15); q.putalpha(alpha)
    q = q.crop((0, top - 20, q.width, q.height))
    for i in range(63):
        cx, unten = NAPF[min(max(0, i - 23), len(NAPF) - 1)]
        z = 1 + 2.2 * (789 - cx) / 311; y = round(unten + HECKE_OBEN * z) - round(20 * z)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if y < H:
            g = q.resize((round(W * 1.1 * z), round(q.height * W * 1.1 / q.width * z)), Image.LANCZOS)
            x = round(cx - 789 * z - 0.05 * W * z)  # derselbe Fluchtpunkt wie das Bild
            x = max(W - g.width, min(0, x)); img.paste(g.crop((0, 0, g.width, min(g.height, H - y + 40))), (x, y))
            img = img.convert("RGBa").filter(ImageFilter.GaussianBlur(3 + 2.5 * (z - 1))).convert("RGBA")
        img.save(TMP / f"hecke_{i:03d}.png", compress_level=1)
    return TMP / "hecke_%03d.png"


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
saetze = []  # (Datei, Beginn im Video, Tempo, Verstärkung)
if STIMME:
    ton = []
    for i in range(len(EINSATZ)):
        with wave.open(str(HERE / "stimme" / STIMME / f"z{i}.wav")) as w:
            ton.append((np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768, w.getframerate()))
    enden = []
    for i, (n, a, b) in enumerate(EINSATZ):
        dauer = len(ton[i][0]) / ton[i][1]; mund = to_out(n, b) - to_out(n, a); tempo = min(1.2, max(0.9, dauer / mund)); v = (b - a) / mund
        laut = 10 ** ((-17 + PEGEL[i]) / 20) / np.sqrt(np.mean(ton[i][0][np.abs(ton[i][0]) > 0.01] ** 2))
        saetze.append((HERE / "stimme" / STIMME / f"z{i}.wav", to_out(n, a), tempo, laut)); enden.append(a + dauer / tempo * v)
        print(f"Satz {i}: {dauer:.2f} s, Mund {mund:.2f} s, Tempo {tempo:.2f}, endet {dauer / tempo - mund:+.2f} s nach dem Mund")
    T["worte"] = {"1": [[EINSATZ[0][1], enden[1]], [EINSATZ[2][1], enden[2]]], "2": [[EINSATZ[3][1], enden[3]]], "3": [[EINSATZ[i][1], enden[i]] for i in (4, 5, 6)]}
# 1. Grundspur
fc, tags, atags, k = [], "", "", 0
fc.append(f"[0:v]scale={W}:{H}:flags=lanczos[c1];[c1][{len(KEEP)}:v]overlay=eof_action=pass,split={len(KEEP[1])}" + "".join(f"[h{j}]" for j in range(len(KEEP[1]))))
for n in KEEP:
    q = f"[{n-1}:a]"
    for j, (a, b, von) in enumerate(T.get("flicken", {}).get(str(n), [])):
        fc.append(f"{q}asplit[p{n}{j}][r{n}{j}]")
        fc.append(f"[p{n}{j}]volume=0:enable='between(t,{a},{b})'[pm{n}{j}]")
        fc.append(f"[r{n}{j}]atrim={von}:{von+b-a},asetpts=PTS-STARTPTS,adelay={int(a*1000)}:all=1[rd{n}{j}]")
        fc.append(f"[pm{n}{j}][rd{n}{j}]amix=inputs=2:duration=first:normalize=0[f{n}{j}]"); q = f"[f{n}{j}]"
    for j, (a, b, r0, r1) in enumerate(STILLE[n] if STIMME else []):
        fc.append(f"{q}aresample=48000,aformat=channel_layouts=stereo,asplit[sp{n}{j}][sr{n}{j}]")
        fc.append(f"[sp{n}{j}]volume=0:enable='between(t,{a},{b})'[sm{n}{j}]")
        fc.append(f"[sr{n}{j}]atrim={r0}:{r1},asetpts=PTS-STARTPTS,asplit[va{n}{j}][vb{n}{j}];[vb{n}{j}]areverse[vc{n}{j}];[va{n}{j}][vc{n}{j}]concat=v=0:a=1,"
                  f"aloop=loop=-1:size={int((r1-r0)*96000)},atrim=0:{b-a},asetpts=PTS-STARTPTS,adelay={int(a*1000)}:all=1[sd{n}{j}]")
        fc.append(f"[sm{n}{j}][sd{n}{j}]amix=inputs=2:duration=first:normalize=0[sf{n}{j}]"); q = f"[sf{n}{j}]"
    if n == 3 and "muenze" in T:
        fc.append(f"{q}volume=2.5:enable='between(t,{T['muenze']-0.03},{T['muenze']+0.3})'[mz]"); q = "[mz]"
    fc.append(f"{q}asplit={len(KEEP[n])}" + "".join(f"[t{k+j}]" for j in range(len(KEEP[n]))))
    for a, b, v in KEEP[n]:
        bild = f"scale={W}:{H}:flags=lanczos"
        if n == 3 and (a, b, v) == KEEP[n][0]:  # Schnitt auf die Kralle: nah beginnen, dann aufziehen, bis man die Lücke zum Automaten sieht
            nah, zu, x, y = NAH
            w = f"clip((t-{nah})/{zu-nah},0,1)"; z = f"(1+0.7*(1-{w}*{w}*(3-2*{w})))"
            bild = (f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=lanczos,"
                    f"crop={W}:{H}:x='clip({x}*iw-{W//2},0,iw-{W})':y='clip({y}*ih-{H//2},0,ih-{H})'")
        quelle = f"h{k}" if n == 1 else f"{n-1}:v"
        fc.append(f"[{quelle}]trim={a}:{b},setpts=(PTS-STARTPTS)/{v},fps=30,{bild},format=yuv420p,setsar=1[v{k}]")
        vor = min(VORLAUF.get(n, 0), a) if (a, b, v) == KEEP[n][0] else 0  # Ton früher als Bild
        nach = min(VORLAUF.get(n + 1, 0), KEEP[n + 1][0][0]) if n + 1 in KEEP and (a, b, v) == KEEP[n][-1] else 0
        fc.append(f"[t{k}]atrim={a-vor}:{b-nach*v},asetpts=PTS-STARTPTS,atempo={v},aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{(b-a)/v+vor-nach}[a{k}]")
        tags += f"[v{k}]"; atags += f"[a{k}]"; k += 1
fc.append(tags + f"concat=n={k}:v=1:a=0[base]")
fc.append(atags + f"concat=n={k}:v=0:a=1[mix0]")
# Leiser Raumton unter allem: verdeckt die tonlose Stelle in Clip 2 und die Schnitte
fc.append(f"anoisesrc=c=brown:a=0.03:r=48000:d={TOTAL},lowpass=f=900,aformat=channel_layouts=stereo[raum]")
wa, wb = T.get("winseln", [0, 0.05])
wt = int((sum((b - a) / v for n in (1, 2) for a, b, v in KEEP[n]) - 0.25) * 1000)
fc.append(f"[2:a]atrim={wa}:{wb},asetpts=PTS-STARTPTS,aresample=48000,asetrate=43200,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,volume=2,adelay={wt}:all=1[wins]")
erste_stimme = len(KEEP) + 1
for i, (p, ab, tempo, laut) in enumerate(saetze):  # leichter Nachhall wie draußen vor den Häusern
    fc.append(f"[{erste_stimme+i}:a]atempo={tempo:.3f},volume={laut:.3f},highpass=f=90,aecho=0.9:0.9:31|57:0.10|0.05,aresample=48000,aformat=channel_layouts=stereo,adelay={int(ab*1000)}:all=1[z{i}]")
fc.append("[mix0][raum][wins]" + "".join(f"[z{i}]" for i in range(len(saetze))) + f"amix=inputs={3+len(saetze)}:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000[aout]")
# 2. Einblendungen: (png, y, start, ende)
subs = []
for n, lines in LINES.items():
    times = line_times(n)
    for i, ((s, e), line) in enumerate(zip(times, lines)):
        nxt = times[i + 1][0] if i + 1 < len(times) else LEN[n]
        parts = [(w, RED if w in KEY else "white") for w in line.split()]
        subs.append((text_png(f"sub{n}{i}", parts, 76, 760 if n == 3 else 880), SUB_Y[n], to_out(n, s), to_out(n, min(e + 0.4, nxt - 0.03, LEN[n]))))
subs.append((text_png("schild", [(SCHILD, "white")], 46), SCHILD_Y, HOOK_END, to_out(1, LEN[1])))
subs.append((text_png("gag", [("KOMMT NICHT RAN.", RED)], 100, 420), GAG_Y, to_out(3, GAG[0]), to_out(3, GAG[1])))
inputs = [x for n in KEEP for x in ("-i", C / f"clip{n}.mp4")] + ["-framerate", "24", "-i", hecke()] + [x for z in saetze for x in ("-i", z[0])]
last, idx = "[base]", len(KEEP) + 1 + len(saetze)
for i, (p, y, a, b) in enumerate(subs):
    x = GAG_X if p.stem == "gag" else 0
    inputs += ["-loop", "1", "-framerate", "30", "-t", f"{TOTAL:.2f}", "-i", p]
    fc.append(f"{last}[{idx}:v]overlay={x}:{y}:enable='between(t,{a:.2f},{b:.2f})'[o{i}]"); last = f"[o{i}]"; idx += 1
inputs += ["-loop", "1", "-framerate", "30", "-t", "3", "-i", text_png("hook", HOOK, 118),
           "-loop", "1", "-framerate", "30", "-t", "3", "-i", text_png("reihe", [("Ganz normal in Deutschland", "white")], 44)]
# Zoom-Punch: 12 % größer in den ersten 0,25 s, steht ab dem allerersten Bild
fc.append(f"[{idx}:v]scale=w='trunc({W}*(1+0.12*max(0,1-t/0.25))/2)*2':h=-2:eval=frame[hk]")
fc.append(f"{last}[hk]overlay=x='(W-w)/2{HOOK_X:+d}':y=230:eval=frame:enable='lt(t,{HOOK_END})'[h1]")
fc.append(f"[h1][{idx+1}:v]overlay={HOOK_X}:150:enable='lt(t,{HOOK_END})'[vout]")
out = HERE / (f"render_{STIMME}.mp4" if STIMME else "render.mp4")
run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{TOTAL:.2f}",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
if STIMME:  # feste Verstärkung auf -14,5 LUFS
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    db = -14.5 - float(m.rsplit("I:", 1)[1].split()[0]); roh = TMP / "ton_roh.mp4"; out.replace(roh)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", roh, "-c:v", "copy", "-af", f"volume={db:.2f}dB,alimiter=limit=0.82:level=false", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
print("Fertig:", out, f"{TOTAL:.1f} s")
