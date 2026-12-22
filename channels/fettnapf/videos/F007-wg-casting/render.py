"""F007 Render nach muse.md: Hook-Text ganz oben über dem Schild „WG-CASTING“ (kein Standbild davor), Namensschilder im
unteren Drittel, „EIGENTÜMERIN.“ und „ZIMMER.“ in Napf-Rot, Clip 1 → 2 → 3 → 4, Loop zurück ins Startbild. Kein Endtext.
Das Schild ist in Clip 1, 2 und 4 im Muse-Bild lesbar, deshalb keine Überlagerung mit dem Referenzbild.
    python channels/fettnapf/videos/F007-wg-casting/render.py            # render.mp4 und render_ohne_hook.mp4
"""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = "C:/Windows/Fonts/arialbd.ttf"; EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
VF = f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,setsar=1"
AF = "aresample=48000,aformat=channel_layouts=stereo"
CUTS = [("1", "clip1_sts.mp4", 0.0, 7.0, ""), ("2", "clip2.mp4", 0.0, 3.3, ""), ("3", "clip3_sts.mp4", 0.0, 6.0, ""), ("4", "clip4_sts.mp4", 0.0, 5.0, "")]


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


segs, T, t = [], {}, 0.0
for key, src, ss, dur, extra in CUTS:
    segs.append(cut(src, ss, dur, TMP / f"s_{key}.mp4", extra)); T[key] = t; t += dur
TOTAL = t
base = TMP / "base.mp4"
ins = [x for s in segs for x in ("-i", str(s))]
run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", "".join(f"[{i}:v][{i}:a]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(base)])

ov = []  # (png, y, start, ende)
ov.append((text_png("name_tim", [("TIM", RED)], 64), 1250, 2.6, 3.9))
ov.append((text_png("name_berger", [("DR.", RED), ("BERGER", RED), ("·", "white"), ("Tims", "white"), ("Chefin", "white")], 60), 1250, 3.9, 7.0))
ov.append((text_png("name_sophie", [("SOPHIE", RED), ("·", "white"), ("Tims", "white"), ("Freundin", "white")], 60), 1250, T["2"] + 0.2, T["2"] + 2.4))
ov.append((text_png("eigen", [("EIGENTÜMERIN.", RED)], 120), 220, T["3"] + 2.66, T["3"] + 4.3))
ov.append((text_png("name_berger2", [("DR.", RED), ("BERGER", RED), ("·", "white"), ("Eigentümerin", "white")], 60), 1250, T["3"] + 2.66, T["3"] + 6.0))
ov.append((text_png("zimmer", [("ZIMMER.", RED)], 130), 1080, T["4"] + 1.38, T["4"] + 2.4))
SUB = [(0.0, 3.9, "Chefin hin oder her: Helga, hier duzen wir uns. Und der Vermieter hat null Ahnung, wa."), (4.1, 7.0, "Interessant."),
       (T["2"], T["2"] + 2.4, "Du, der Vermieter hat's Haus verkauft."), (T["2"] + 2.45, T["3"], "Später."),
       (T["3"] + 1.5, T["3"] + 6.0, "Ich bin die neue Eigentümerin, Herr Okafor. Und ich hab Ahnung."),
       (T["4"] + 0.4, T["4"] + 3.3, "Und ich nehm das Zimmer. Hier duzen wir uns, gell, Tim?"), (T["4"] + 3.7, TOTAL, "… Willkommen, Helga.")]
for k, (s_, e, txt) in enumerate(SUB):
    ov.append((text_png(f"sub{k}", [(txt, "white")], 64), 1385, s_, e))
hook = text_png("hook", [("Meine", "white", 54), ("Chefin", RED, 54), ("will", "white", 54), ("unser", "white", 54), ("WG-Zimmer.", "white", 54)], 54, max_w=1000)


def lufs(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r.rsplit("I:", 1)[1].split("LUFS")[0])


def render(out, with_hook, gain=0.0):
    items = ov + ([(hook, None, 0.0, 2.5)] if with_hook else [])
    inputs, chain, last = [], [], "[0:v]"
    for i, (p, y, s, e) in enumerate(items, 1):
        inputs += ["-loop", "1", "-framerate", "30", "-t", f"{TOTAL:.2f}", "-i", str(p)]
        if y is None:  # Hook oben, mit Zoom-Punch
            chain.append(f"[{i}:v]scale=w='trunc(iw*(1+0.06*max(0\\,1-t/0.3))/2)*2':h=-2:eval=frame[hk]")
            chain.append(f"{last}[hk]overlay=x='(W-w)/2':y='12-(h-{Image.open(p).height})/2':enable='between(t,{s:.2f},{e:.2f})'[v{i}]")
        else:
            chain.append(f"{last}[{i}:v]overlay=0:{y}:enable='between(t,{s:.2f},{e:.2f})'[v{i}]")
        last = f"[v{i}]"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), *inputs, "-filter_complex", ";".join(chain) + f";[0:a]acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=3dB,alimiter=limit=0.8,loudnorm=I=-14:TP=-1.5:LRA=11,volume={gain:.1f}dB,alimiter=limit=0.89:level=false[a]",
         "-map", last, "-map", "[a]", "-t", f"{TOTAL:.2f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
    l = lufs(out)
    if abs(l + 14) > 0.4 and abs(gain) < 6:  # Lautheit auf −14 LUFS nachziehen
        return render(out, with_hook, gain + (-14 - l))
    print("Fertig:", out.name, f"{TOTAL:.1f} s", f"{l:.1f} LUFS")


render(HERE / "render.mp4", True)
render(HERE / "render_ohne_hook.mp4", False)
print({k: round(v, 2) for k, v in T.items()})
