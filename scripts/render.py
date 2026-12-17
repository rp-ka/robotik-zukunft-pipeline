"""Video aus Storyboard, Bildern und Sprachspur rendern (Stufe `gerendert`), mit ffmpeg.

Pro Einstellung aus storyboard.json:
  - Bild aus assets/NNN.png, Farbsperre (alles außer Neon-Cyan wird entsättigt, damit
    blaue Linien oder rosa Flecken aus dem Bildmodell verschwinden), optional Zuschnitt
  - langsamer Zoom (abwechselnd hinein und heraus), 30 fps
  - Funke als Pose aus channel/mascot/poses/ unten rechts, ab dem Zeitpunkt im Skript
  - Texteinblendungen als Tafel oben links
Dann alle Teile aneinander, Sprachspur darunter, dazu captions.srt für YouTube.

Ausgabe: render/video.mp4 und render/captions.srt im Videoordner.

Aufruf:
  python scripts/render.py videos/001-roboterhaende --preview              # 540p, schnell
  python scripts/render.py videos/001-roboterhaende --preview --from 95 --to 140
  python scripts/render.py videos/001-roboterhaende                       # 1080p, Status gerendert

Je Einstellung optional in storyboard.json: "render": {"crop": [links, oben, rechts, unten]}
(Anteile 0 bis 0.2, z. B. [0.04, 0, 0, 0]) und "color_lock": false.
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSES = ROOT / "channel" / "mascot" / "poses"
FPS = 30
PAPER = (246, 241, 230)
CYAN = (0, 229, 255)
INK = (20, 20, 20)
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
# Neon-Cyan liegt in PIL-HSV bei Farbton ~133 (0 bis 255). Alles außerhalb dieses Bandes,
# das kräftiger als SAT_LIMIT gesättigt ist, wird grau. Papier (wenig Sättigung) bleibt warm.
CYAN_HUE = (118, 148)
SAT_LIMIT = 70


def font(size):
    from PIL import ImageFont
    for path in FONT_CANDIDATES:
        if pathlib.Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def color_lock(im):
    from PIL import Image
    hsv = im.convert("HSV")
    h, s, v = hsv.split()
    lo, hi = CYAN_HUE
    keep = h.point(lambda x: 255 if lo <= x <= hi else 0)
    strong = s.point(lambda x: 255 if x > SAT_LIMIT else 0)
    from PIL import ImageChops
    kill = ImageChops.subtract(strong, keep)           # kräftig und nicht cyan
    s2 = Image.composite(Image.new("L", s.size, 0), s, kill)
    return Image.merge("HSV", (h, s2, v)).convert("RGB")


def prepare_image(src, shot, size):
    from PIL import Image
    im = Image.open(src).convert("RGB")
    opts = shot.get("render") or {}
    crop = opts.get("crop")
    if crop:
        w, h = im.size
        l, t, r, b = crop
        box = (round(w * l), round(h * t), round(w * (1 - r)), round(h * (1 - b)))
        im = im.crop(box)
        # Seitenverhältnis wiederherstellen, mittig
        w, h = im.size
        want = 16 / 9
        if w / h > want:
            nw = round(h * want)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = round(w / want)
            im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    if opts.get("color_lock", True):
        im = color_lock(im)
    return im.resize(size, Image.LANCZOS)


def funke_layer(pose, size):
    from PIL import Image
    path = POSES / f"{pose}.png"
    if not path.exists():
        return None
    p = Image.open(path).convert("RGBA")
    target_h = round(size[1] * 0.42)
    p = p.resize((round(p.width * target_h / p.height), target_h), Image.LANCZOS)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    margin = round(size[0] * 0.04)
    canvas.paste(p, (size[0] - p.width - margin, size[1] - p.height - round(size[1] * 0.03)), p)
    return canvas


def text_layer(text, size):
    from PIL import Image, ImageDraw
    scale = size[0] / 1920
    f = font(round(76 * scale))
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    pad = round(28 * scale)
    x0, y0 = round(110 * scale), round(110 * scale)
    bbox = d.textbbox((0, 0), text, font=f)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.rounded_rectangle((x0, y0, x0 + w + 2 * pad, y0 + h + 2 * pad + round(14 * scale)),
                        radius=round(14 * scale), fill=PAPER + (240,), outline=INK + (255,),
                        width=max(2, round(4 * scale)))
    d.text((x0 + pad - bbox[0], y0 + pad - bbox[1]), text, font=f, fill=INK + (255,))
    bar_y = y0 + h + pad + round(8 * scale)
    d.rectangle((x0 + pad, bar_y, x0 + pad + w, bar_y + round(8 * scale)), fill=CYAN + (255,))
    return canvas


def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit("ffmpeg-Fehler:\n" + res.stderr[-2000:])


def render_shot(i, shot, start, end, video, tmp, size, preview):
    frames = max(1, round(end * FPS) - round(start * FPS))
    dur = frames / FPS
    base = tmp / f"{shot['id']}_base.png"
    img = video / shot["image"]
    if not img.exists():
        raise SystemExit(f"Bild fehlt: {img}")
    prepare_image(img, shot, (size[0] * 2, size[1] * 2)).save(base)

    inputs = ["-i", str(base)]
    zoom_in = i % 2 == 0
    z = f"1+0.06*on/{frames}" if zoom_in else f"1.06-0.06*on/{frames}"
    chains = [f"[0:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={frames}:s={size[0]}x{size[1]}:fps={FPS},setsar=1[v0]"]
    last, n = "v0", 1
    overlays = []
    if shot["kind"] == "scene" and shot.get("funke") and shot["funke"].get("pose"):
        layer = funke_layer(shot["funke"]["pose"], size)
        if layer:
            overlays.append((layer, max(0.0, shot["funke"]["start"] - shot["start"]), dur))
    for x in shot.get("texts", []):
        t0 = max(0.0, x["start"] - shot["start"])
        overlays.append((text_layer(x["text"], size), t0, min(dur, t0 + max(2.5, min(4.0, dur - t0)))))
    for layer, a, b in overlays:
        path = tmp / f"{shot['id']}_ov{n}.png"
        layer.save(path)
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(path)]
        chains.append(f"[{n}:v]format=rgba,fade=in:st={a:.3f}:d=0.25:alpha=1[o{n}]")
        chains.append(f"[{last}][o{n}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{n}]")
        last, n = f"v{n}", n + 1
    out = tmp / f"seg_{i:03d}.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(chains),
         "-map", f"[{last}]", "-frames:v", str(frames), "-r", str(FPS),
         "-c:v", "libx264", "-preset", "ultrafast" if preview else "medium",
         "-crf", "28" if preview else "19", "-pix_fmt", "yuv420p", str(out)])
    return out


def write_srt(words, path, t_from=0.0, t_to=None):
    def ts(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    groups, cur = [], []
    for w in words:
        if t_to is not None and w["start"] >= t_to or w["start"] < t_from:
            continue
        cur.append(w)
        if len(cur) >= 7 or w["word"].endswith((".", "?", "!", ":")) or w["end"] - cur[0]["start"] > 3.5:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    lines = []
    for n, g in enumerate(groups, 1):
        lines += [str(n), f"{ts(g[0]['start'] - t_from)} --> {ts(g[-1]['end'] - t_from)}",
                  " ".join(w["word"] for w in g), ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Video rendern")
    ap.add_argument("video")
    ap.add_argument("--preview", action="store_true", help="960×540, schnell, Status bleibt")
    ap.add_argument("--from", dest="t_from", type=float, default=0.0, help="ab Sekunde (nur Vorschau)")
    ap.add_argument("--to", dest="t_to", type=float, default=None, help="bis Sekunde (nur Vorschau)")
    args = ap.parse_args()
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg fehlt. Windows: winget install Gyan.FFmpeg, danach neues Terminal.")

    video = pathlib.Path(args.video)
    video = video if video.is_absolute() else (ROOT / video).resolve()
    status_file = video / "status"
    status = status_file.read_text(encoding="utf-8").strip() if status_file.exists() else ""
    if status not in ("bebildert", "gerendert"):
        raise SystemExit(f"Status ist '{status}', erwartet 'bebildert'.")
    if (args.t_from or args.t_to is not None) and not args.preview:
        raise SystemExit("--from/--to nur zusammen mit --preview.")
    data = json.loads((video / "storyboard.json").read_text(encoding="utf-8"))
    words = json.loads((video / "timestamps.json").read_text(encoding="utf-8"))["words"]
    voice = video / data.get("voice", "voice.mp3")
    if not voice.exists():
        raise SystemExit(f"Sprachspur fehlt: {voice}")

    size = (960, 540) if args.preview else (1920, 1080)
    t_to = args.t_to if args.t_to is not None else data["duration"]
    shots = [s for s in data["shots"] if s["end"] > args.t_from and s["start"] < t_to]
    out_dir = video / "render"
    out_dir.mkdir(exist_ok=True)
    name = "preview.mp4" if args.preview else "video.mp4"

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        segs = []
        for i, s in enumerate(shots):
            a, b = max(s["start"], args.t_from), min(s["end"], t_to)
            segs.append(render_shot(i, s, a - args.t_from, b - args.t_from, video, tmp, size, args.preview))
            print(f"{s['id']} ok ({b - a:.1f} s)", flush=True)
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf-8")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
             "-ss", f"{args.t_from:.3f}", "-t", f"{t_to - args.t_from:.3f}", "-i", str(voice),
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", str(out_dir / name)])

    write_srt(words, out_dir / ("preview.srt" if args.preview else "captions.srt"), args.t_from, t_to)
    print(f"Fertig: {out_dir / name}")
    if not args.preview:
        status_file.write_text("gerendert\n", encoding="utf-8")
        print("Status: gerendert. Jetzt ansehen, dann Skill thumbnail.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
