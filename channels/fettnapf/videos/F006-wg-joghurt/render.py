"""F006 Render nach muse.md: Hook-Text über Clip 1 (kein Standbild davor), Zeitangaben oben links,
Clip 1 → Clip 3 bis 1,6 s → Clip 2 im Kamera-App-Look → Rest Clip 3 → Clip 4. Kein Endtext.
    python channels/fettnapf/videos/F006-wg-joghurt/render.py            # render.mp4 und render_ohne_hook.mp4
"""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = "C:/Windows/Fonts/arialbd.ttf"; EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
VF = f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,setsar=1"
AF = "aresample=48000,aformat=channel_layouts=stereo"
CUT3 = 1.6  # nach Tims „Der Dieb.“
NIGHT = ",format=gray,format=yuv420p,colorchannelmixer=rr=0.55:gg=1.0:bb=0.6,eq=contrast=1.15:brightness=0.03,noise=alls=18:allf=t,vignette=PI/4"
CUTS = [("1", "clip1.mp4", 0.0, 6.0, ""), ("3a", "clip3.mp4", 0.0, CUT3, ""), ("2", "clip2.mp4", 0.0, 5.0, NIGHT),
        ("3b", "clip3.mp4", CUT3, 7.0 - CUT3, ""), ("4", "clip4.mp4", 0.0, 4.0, "")]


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





def cut(src, ss, dur, out, extra=""):
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-t", str(dur), "-i", str(C / src), "-vf", VF + extra, "-af", AF + ",apad", "-t", str(dur),
         "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", str(out)])
    return out


def box_png(name, text, size=46):
    """Zeitangabe: weiße Schrift auf halbtransparentem dunklem Kästchen, oben links."""
    f = ImageFont.truetype(FONT, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(d.textlength(text, font=f)); pad = 22
    img = Image.new("RGBA", (W, size + 2 * pad + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 60, 60 + w + 2 * pad, 60 + size + 2 * pad), 16, fill=(0, 0, 0, 150))
    d.text((60 + pad, 60 + pad - 4), text, font=f, fill="white")
    p = TMP / f"{name}.png"; img.save(p); return p


def cam_hud():
    """Kamera-App-Look für die Nachtaufnahme: REC-Punkt, „Kühlschrank-Cam“, Zeitstempel in Napf-Rot, Ecken."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 44); big = ImageFont.truetype(FONT, 92)
    for x0, y0, sx, sy in ((50, 50, 1, 1), (W - 50, 50, -1, 1), (50, H - 50, 1, -1), (W - 50, H - 50, -1, -1)):
        d.line((x0, y0, x0 + 90 * sx, y0), fill="white", width=6); d.line((x0, y0, x0, y0 + 90 * sy), fill="white", width=6)
    d.ellipse((90, 150, 128, 188), fill=RED); d.text((145, 146), "REC", font=f, fill="white")
    t = "Kühlschrank-Cam"; d.text((W - 90 - d.textlength(t, font=f), 146), t, font=f, fill="white")
    t = "Dienstag, 03:12"; d.text(((W - d.textlength(t, font=big)) / 2, 1560), t, font=big, fill=RED, stroke_width=7, stroke_fill="black")
    p = TMP / "cam_hud.png"; img.save(p); return p


def sleep_png():
    f = ImageFont.truetype(FONT, 70); fe = ImageFont.truetype(EMOJI, 70)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); t = "Tim schläft. "
    w = d.textlength(t, font=f) + 90
    img = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(img); x = (W - w) / 2
    d.text((x, 20), t, font=f, fill="white", stroke_width=6, stroke_fill="black")
    d.text((x + d.textlength(t, font=f), 20), "💤", font=fe, embedded_color=True)
    p = TMP / "sleep.png"; img.save(p); return p


def note_png():
    f = ImageFont.truetype("C:/Windows/Fonts/comicbd.ttf", 50)
    img = Image.new("RGBA", (470, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle((10, 10, 460, 190), fill=(255, 228, 80, 245), outline=(120, 100, 0), width=3)
    d.text((32, 38), "Für heute", font=f, fill=(40, 40, 40)); d.text((32, 105), "Nacht. S.", font=f, fill=(40, 40, 40))
    img = img.rotate(-6, expand=True, resample=Image.BICUBIC)
    full = Image.new("RGBA", (W, img.height), (0, 0, 0, 0)); full.alpha_composite(img, (130, 0))
    p = TMP / "note.png"; full.save(p); return p


segs, T, t = [], {}, 0.0
for key, src, ss, dur, extra in CUTS:
    segs.append(cut(src, ss, dur, TMP / f"s_{key}.mp4", extra)); T[key] = t; t += dur
TOTAL = t
base = TMP / "base.mp4"
ins = [x for s in segs for x in ("-i", str(s))]
run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", "".join(f"[{i}:v][{i}:a]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(base)])

ov = []  # (png, y, start, ende)
ov.append((box_png("zeit_mo", "Montag, 16:00"), 0, 2.5, 4.0))
ov.append((box_png("zeit_di1", "Dienstag, 07:30"), 0, T["3a"], T["3a"] + 1.5))
ov.append((cam_hud(), 0, T["2"], T["2"] + 5.0))
ov.append((sleep_png(), 1440, T["2"] + 1.0, T["2"] + 5.0))
ov.append((box_png("zeit_di2", "Dienstag, 22:00"), 0, T["4"], T["4"] + 1.5))
ov.append((note_png(), 860, T["4"] + 0.6, T["4"] + 1.7))
ov.append((text_png("name_tim", [("TIM", RED)], 64), 1250, 2.4, 3.4))
ov.append((text_png("name_sophie", [("SOPHIE", RED), ("·", "white"), ("neue", "white"), ("Mitbewohnerin", "white")], 56), 1250, 3.5, 5.4))
ov.append((text_png("name_jonas", [("JONAS", RED)], 64), 1250, T["3a"] + 0.1, T["3a"] + CUT3))
SUB = [(0.7, 3.0, "Seit du hier wohnst, fehlt jeden Tag mein Joghurt."), (3.0, 5.4, "Mei, ich mag gar keinen Joghurt."),
       (T["3a"], T["3a"] + CUT3, "Guck mal. Der Dieb."), (T["3b"] + 4.2 - CUT3, T["3b"] + 5.6, "Krass. Du hast den Deckel abgeleckt."),
       (T["4"] + 0.0, T["4"] + 2.6, "Vertrau mir.")]
for k, (s, e, txt) in enumerate(SUB):
    ov.append((text_png(f"sub{k}", [(txt, "white")], 64), 1385, s, e))
hook = text_png("hook", [("Ich", "white", 100), ("überwache", RED, 100), ("meine", "white", 100), ("Mitbewohnerin.", "white", 100)], 100, max_w=980)


def render(out, with_hook):
    items = ov + ([(hook, None, 0.0, 2.5)] if with_hook else [])
    inputs, chain, last = [], [], "[0:v]"
    for i, (p, y, s, e) in enumerate(items, 1):
        inputs += ["-loop", "1", "-framerate", "30", "-t", f"{TOTAL:.2f}", "-i", str(p)]
        if y is None:  # Hook oben, mit Zoom-Punch
            chain.append(f"[{i}:v]scale=w='trunc(iw*(1+0.18*max(0\\,1-t/0.3))/2)*2':h=-2:eval=frame[hk]")
            chain.append(f"{last}[hk]overlay=x='(W-w)/2':y='170-(h-{Image.open(p).height})/2':enable='between(t,{s:.2f},{e:.2f})'[v{i}]")
        else:
            chain.append(f"{last}[{i}:v]overlay=0:{y}:enable='between(t,{s:.2f},{e:.2f})'[v{i}]")
        last = f"[v{i}]"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), *inputs, "-filter_complex", ";".join(chain) + ";[0:a]acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=3dB,alimiter=limit=0.8,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.7dB,alimiter=limit=0.89:level=false[a]",
         "-map", last, "-map", "[a]", "-t", f"{TOTAL:.2f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
    print("Fertig:", out.name, f"{TOTAL:.1f} s")


render(HERE / "render.mp4", True)
render(HERE / "render_ohne_hook.mp4", False)
print({k: round(v, 2) for k, v in T.items()})
