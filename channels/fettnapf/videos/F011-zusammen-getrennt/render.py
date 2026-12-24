"""F011 Render nach muse.md (zwei Takes): Hook-Text mit Reihenname „Typisch deutsch“ ganz oben über Take 1, Namensschilder
„Tim“ und „Sophie · Tims Freundin“ ab 2,5 s, „GETRENNT.“ als einzige rote Einblendung, Kellner aus dem Off (make_kellner.py),
Untertitel satzweise ab dem gesprochenen Wort (Whisper medium). Loop, kein Endtext.
    python channels/fettnapf/videos/F011-zusammen-getrennt/render.py        # render.mp4 und render_ohne_hook.mp4
"""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
C = HERE / "clips"; TMP = HERE / "render_tmp"; TMP.mkdir(exist_ok=True)
W, H, RED = 1080, 1920, (0xE8, 0x41, 0x2C)
FONT = "C:/Windows/Fonts/arialbd.ttf"; EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
VF = f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,setsar=1"
AF = "aresample=48000,aformat=channel_layouts=stereo"
CUTS = [("1", "clip1_k.mp4", 0.0, 11.0, "", ""), ("2", "clip2_k.mp4", 0.0, 8.0, "", "")]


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





def cut(src, ss, dur, out, extra="", aextra=""):
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-t", str(dur), "-i", str(C / src), "-vf", VF + extra, "-af", aextra + AF + ",apad", "-t", str(dur),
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


segs, T, t = [], {}, 0.0
for key, src, ss, dur, extra, aextra in CUTS:
    segs.append(cut(src, ss, dur, TMP / f"s_{key}.mp4", extra, aextra)); T[key] = t; t += dur
TOTAL = t
base = TMP / "base.mp4"
ins = [x for s in segs for x in ("-i", str(s))]
run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", "".join(f"[{i}:v][{i}:a]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(base)])

ov = []  # (png, y, start, ende)
ov.append((text_png("name_tim", [("TIM", RED)], 64), 1250, 2.5, 5.4))
ov.append((text_png("name_sophie", [("SOPHIE", RED), ("·", "white"), ("Tims", "white"), ("Freundin", "white")], 60), 1250, 5.5, 8.6))
ov.append((text_png("getrennt", [("GETRENNT.", RED)], 130), 1080, T["2"] + 1.6, T["2"] + 2.6))
ov.append((text_png("reihe", [("TYPISCH", "white"), ("DEUTSCH", "white")], 42), 20, 0.0, 2.5))
SUB = [(0.35, 2.1, "Zusammen oder getrennt?"), (2.2, 3.15, "Zusammen."), (3.2, 5.3, "Seit acht Tagen."),
       (5.5, 6.5, "Tim."), (6.6, 8.6, "Er meint die Rechnung."),
       (T["2"] + 1.6, T["2"] + 3.6, "… Getrennt."), (T["2"] + 5.85, TOTAL, "Also getrennt?")]
for k, (s_, e, txt) in enumerate(SUB):
    ov.append((text_png(f"sub{k}", [(txt, "white")], 64), 1385, s_, e))
hook = text_png("hook", [("Beim", "white", 76), ("Date", RED, 76), ("komplett", "white", 76), ("falsch", "white", 76), ("geantwortet.", "white", 76)], 76, max_w=1000)


def lufs(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r.rsplit("I:", 1)[1].split("LUFS")[0])


def render(out, with_hook, gain=0.0):
    items = ov + ([(hook, None, 0.0, 2.5)] if with_hook else [])
    inputs, chain, last = [], [], "[0:v]"
    for i, (p, y, s, e) in enumerate(items, 1):
        inputs += ["-loop", "1", "-framerate", "30", "-t", f"{TOTAL:.2f}", "-i", str(p)]
        if y is None:  # Hook oben, mit Zoom-Punch
            chain.append(f"[{i}:v]scale=w='trunc(iw*(1+0.18*max(0\\,1-t/0.3))/2)*2':h=-2:eval=frame[hk]")
            chain.append(f"{last}[hk]overlay=x='(W-w)/2':y='95-(h-{Image.open(p).height})/2':enable='between(t,{s:.2f},{e:.2f})'[v{i}]")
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
