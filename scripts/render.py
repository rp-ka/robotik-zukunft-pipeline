"""Video aus Storyboard, Bildern und Sprachspur rendern (Stufe `gerendert`), mit ffmpeg.

Jedes Bild wird Bild für Bild in Python animiert und als Rohvideo an ffmpeg gereicht:
  - Farbsperre (alles außer Neon-Cyan wird entsättigt), optional Zuschnitt
  - Aufzeichnen: In der ersten halben Sekunde erscheinen erst die kräftigen Tuschelinien,
    dann Schraffur und Details, als würde gezeichnet
  - Neon flackert an und pulsiert danach leicht mit einem Glühen
  - Kamera: zoom_in, zoom_out, pan_left, pan_right, punch (Ruck nach vorn), shake (Wackeln);
    aus storyboard.json "camera", sonst abwechselnd automatisch
  - Funke springt mit Überschwinger ins Bild und wippt danach (Pose aus channel/mascot/poses/)
  - Texteinblendungen ploppen auf, der Neon-Balken wächst von links
  - Zahlen ("numbers") zählen groß in der Bildmitte hoch und rasten mit einem Stoß ein
Dann alle Teile aneinander, Sprachspur darunter, dazu captions.srt für YouTube.

Ausgabe: render/video.mp4 und render/captions.srt im Videoordner.

Aufruf:
  python scripts/render.py videos/002-roboter-jobs --preview              # 540p, schnell
  python scripts/render.py videos/002-roboter-jobs --preview --from 0 --to 30
  python scripts/render.py videos/002-roboter-jobs                       # 1080p, Status gerendert
  python scripts/render.py videos/002-roboter-jobs --still 12.5          # ein Einzelbild als PNG

Einstellungen mit "kind": "real_clip" (Muse Video 2, scripts/muse_video.py) laufen als Videoclip
aus "clip" (assets/NNN.mp4): auf die Bildgröße skaliert (720p → 1080p), ohne Ton, ohne Farbsperre
und ohne Animationen; ist der Clip kürzer als die Einstellung, steht das letzte Bild.

Je Einstellung optional in storyboard.json: "render": {"crop": [links, oben, rechts, unten]}
(Anteile 0 bis 0.2), "color_lock": false, "animate": false (nur langsamer Zoom wie bei 001).
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

import numpy as np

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


def prepare_image(src, shot, size):  # noqa: C901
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



# ---------------------------------------------------------------------------
# Animation
# ---------------------------------------------------------------------------
DRAW_ON = 0.55          # Sekunden, in denen sich das Bild aufzeichnet
NEON_FLICKER = [(0.00, 0.0), (0.10, 1.0), (0.16, 0.15), (0.24, 1.0), (0.30, 0.4), (0.38, 1.0)]
AUTO_MOVES = ["zoom_in", "pan_right", "zoom_out", "pan_left"]
OVERSCAN = 1.14         # Bild ist größer als der Ausschnitt, damit die Kamera Platz hat


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = min(max(x, 0.0), 1.0)
    return 3 * x * x - 2 * x * x * x


def ease_out_back(x, s=1.9):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def neon_level(t):
    """Neon-Helligkeit 0..1 nach dem Einschalten (Flackern), t ab Beginn der Einstellung."""
    t -= DRAW_ON * 0.6
    if t <= 0:
        return 0.0
    level = 0.0
    for at, val in NEON_FLICKER:
        if t >= at:
            level = val
    return level


def camera_box(move, p, t, big, out):
    """Ausschnitt (links, oben, Breite, Höhe) im großen Bild für Fortschritt p (0..1)."""
    bw, bh = big
    full_w = bw / OVERSCAN                      # Breite bei Zoom 1
    if move == "zoom_out":
        z = 1.10 - 0.10 * ease_in_out(p)
    elif move == "punch":
        z = 1.0 + 0.16 * ease_out(t / 0.28) + 0.03 * p
    elif move in ("pan_left", "pan_right"):
        z = 1.06
    else:                                       # zoom_in, shake
        z = 1.0 + 0.10 * ease_in_out(p)
    w = full_w / z
    h = w * out[1] / out[0]
    cx, cy = bw / 2, bh / 2
    if move in ("pan_left", "pan_right"):
        room = (bw - w) / 2 * 0.9
        d = -1 if move == "pan_left" else 1
        cx += d * room * (ease_in_out(p) * 2 - 1)
    if move == "shake" or move == "punch":
        amp = (bw * 0.006) * max(0.0, 1 - t / 0.6)
        cx += amp * np.sin(t * 61)
        cy += amp * np.cos(t * 47)
    x0 = min(max(cx - w / 2, 0), bw - w)
    y0 = min(max(cy - h / 2, 0), bh - h)
    return (x0, y0, x0 + w, y0 + h)


class ShotAnimator:
    """Erzeugt die Einzelbilder einer Einstellung als uint8-Arrays (H, W, 3)."""

    def __init__(self, i, shot, dur, video, size, chapter_start):
        from PIL import Image, ImageFilter
        self.size, self.dur = size, dur
        self.animate = (shot.get("render") or {}).get("animate", True)
        big = (round(size[0] * OVERSCAN), round(size[1] * OVERSCAN))
        img = video / shot["image"]
        if not img.exists():
            raise SystemExit(f"Bild fehlt: {img}")
        self.big = prepare_image(img, shot, big)
        self.move = shot.get("camera") or AUTO_MOVES[i % len(AUTO_MOVES)]
        if not self.animate:
            self.move = "zoom_in" if i % 2 == 0 else "zoom_out"
        self.draw_on = DRAW_ON * (1.5 if chapter_start else 1.0) if self.animate else 0.0

        arr = np.asarray(self.big)
        # Neon-Maske: Cyan-Farbton, kräftig gesättigt
        hsv = np.asarray(self.big.convert("HSV"))
        lo, hi = CYAN_HUE
        mask = ((hsv[..., 0] >= lo) & (hsv[..., 0] <= hi) & (hsv[..., 1] > 90)).astype(np.uint8) * 255
        self.has_neon = self.animate and mask.mean() > 0.3
        if self.has_neon:
            m = Image.fromarray(mask).filter(ImageFilter.MaxFilter(3))
            gray = self.big.convert("L").convert("RGB")
            self.off = Image.composite(gray, self.big, m)          # Neon aus: grau
            small = m.resize((big[0] // 4, big[1] // 4), Image.BILINEAR)
            glow = small.filter(ImageFilter.GaussianBlur(radius=max(4, big[0] // 220)))
            self.glow = glow.resize(big, Image.BILINEAR)           # 0..255
            self.neon_mask = m
            self.cyan_solid = Image.new("RGB", size, CYAN)
        # Dunkelheit für das Aufzeichnen (0 = Papier, 255 = tiefschwarz)
        lum = np.asarray(self.big.convert("L")).astype(np.int16)
        self.dark = np.clip(240 - lum, 0, 240).astype(np.uint8)
        self.paper = np.empty_like(arr)
        self.paper[:] = PAPER

        self.funke = None
        if shot["kind"] == "scene" and shot.get("funke") and shot["funke"].get("pose"):
            path = POSES / f"{shot['funke']['pose']}.png"
            if path.exists():
                p = Image.open(path).convert("RGBA")
                th = round(size[1] * 0.40)
                self.funke = p.resize((round(p.width * th / p.height), th), Image.LANCZOS)
                self.funke_t0 = max(0.0, shot["funke"]["start"] - shot["start"])
                # Zeigt Funke nach rechts, steht er links (zeigt ins Bild)
                self.funke_left = shot["funke"]["pose"] == "point_right"
        self.texts = [(text_layer(x["text"], size), max(0.0, x["start"] - shot["start"]))
                      for x in shot.get("texts", [])]
        self.numbers = [(x["text"], max(0.0, x["start"] - shot["start"])) for x in shot.get("numbers", [])]

    def frame(self, t):
        from PIL import Image
        p = t / self.dur if self.dur > 0 else 1.0
        box = camera_box(self.move, p, t, self.big.size, self.size)
        cur = self.big.resize(self.size, Image.BILINEAR, box=box)
        if self.has_neon:
            lvl = neon_level(t)
            if lvl < 1.0:
                off = self.off.resize(self.size, Image.BILINEAR, box=box)
                cur = Image.blend(off, cur, lvl)
            pulse = lvl * (0.55 + 0.25 * np.sin(t * 2 * np.pi / 1.8))
            if pulse > 0.02:
                k = pulse * 0.55
                g = self.glow.resize(self.size, Image.BILINEAR, box=box).point(lambda v: round(v * k))
                cur = Image.composite(self.cyan_solid, cur, g)
        if t < self.draw_on:
            k = ease_out(t / self.draw_on)
            thr = 240 * (1 - k)                       # erst dunkle Linien, dann Details
            d = np.asarray(Image.fromarray(self.dark).resize(self.size, Image.BILINEAR, box=box)).astype(np.float32)
            a = np.clip((d - thr) / 40.0 + (k - 0.85) * 6, 0, 1)[..., None]
            base = np.asarray(cur).astype(np.float32)
            cur = Image.fromarray((np.array(PAPER, np.float32) * (1 - a) + base * a).astype(np.uint8))
        cur = cur.convert("RGBA")
        if self.funke is not None and t >= self.funke_t0:
            self._paste_funke(cur, t - self.funke_t0)
        for layer, t0 in self.texts:
            if t0 <= t < t0 + max(2.5, min(4.0, self.dur - t0)):
                self._paste_pop(cur, layer, t - t0)
        for text, t0 in self.numbers:
            if t >= t0:
                cur.alpha_composite(number_layer(text, t - t0, self.size))
        return np.asarray(cur.convert("RGB"))

    def _paste_funke(self, cur, dt):
        from PIL import Image
        s = max(0.05, ease_out_back(dt / 0.35)) if self.animate else 1.0
        bob = np.sin(dt * 2 * np.pi / 1.6) * self.size[1] * 0.008 if self.animate else 0
        tilt = np.sin(dt * 2 * np.pi / 2.3) * 2.5 if self.animate else 0
        f = self.funke
        img = f.resize((max(1, round(f.width * s)), max(1, round(f.height * s))), Image.BILINEAR)
        if tilt:
            img = img.rotate(tilt, resample=Image.BILINEAR, expand=True)
        margin = round(self.size[0] * 0.04)
        foot = self.size[1] - round(self.size[1] * 0.03)
        cx = margin + f.width // 2 if self.funke_left else self.size[0] - margin - f.width // 2
        x = round(cx - img.width / 2)
        y = round(foot - img.height + bob)
        cur.alpha_composite(img, (max(0, x), max(0, y)))

    def _paste_pop(self, cur, layer, dt):
        from PIL import Image
        if not self.animate or dt >= 0.3:
            cur.alpha_composite(layer)
            return
        s = max(0.05, ease_out_back(dt / 0.3))
        bbox = layer.getbbox()
        if not bbox:
            return
        part = layer.crop(bbox)
        part = part.resize((max(1, round(part.width * s)), max(1, round(part.height * s))), Image.BILINEAR)
        cur.alpha_composite(part, (bbox[0], bbox[1] + round((bbox[3] - bbox[1]) * (1 - s) / 2)))


NUM = __import__("re").compile(r"[+-]?\d{1,3}(?:\.\d{3})+(?:,\d+)?|[+-]?\d+(?:,\d+)?")


def _fmt_de(value, template):
    """Zahl im Format der Vorlage: Tausenderpunkt nur wenn die Vorlage einen hat, Dezimalkomma, Vorzeichen."""
    body = template.lstrip("+-")
    decimals = len(body.split(",")[1]) if "," in body else 0
    sep = "," if "." in body else ""
    txt = f"{abs(value):{sep}.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("+" if template.startswith("+") else "") + txt


def number_layer(text, dt, size, count=0.8):
    """Große Zahl in der Bildmitte: zählt hoch, rastet mit Stoß ein, Neon-Unterstrich."""
    from PIL import Image, ImageDraw
    found = list(NUM.finditer(text))
    m = found[-1] if found else None          # die letzte Zahl zählt hoch ("1 Roboter = 2 Jobs")
    shown = text
    if m:
        target = float(m.group().lstrip("+").replace(".", "").replace(",", "."))
        val = target * ease_out(dt / count)
        shown = text[:m.start()] + _fmt_de(val, m.group()) + text[m.end():]
    scale = size[0] / 1920
    hit = max(0.0, 1 - abs(dt - count) / 0.12) if dt < count + 0.12 else 0.0
    f = font(round((150 if len(text) <= 8 else 110) * scale * (1 + 0.10 * hit)))
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    bbox = d.textbbox((0, 0), shown, font=f, stroke_width=round(6 * scale))
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (size[0] - w) // 2 - bbox[0]
    y = round(size[1] * 0.10) - bbox[1]
    pad = round(30 * scale)
    d.rounded_rectangle((x + bbox[0] - pad, y + bbox[1] - pad, x + bbox[0] + w + pad, y + bbox[1] + h + pad * 1.6),
                        radius=round(18 * scale), fill=PAPER + (235,), outline=INK + (255,), width=max(2, round(5 * scale)))
    d.text((x, y), shown, font=f, fill=INK + (255,))
    grow = ease_out(dt / count)
    bar_y = y + bbox[1] + h + round(pad * 0.5)
    d.rectangle((x + bbox[0], bar_y, x + bbox[0] + round(w * grow), bar_y + round(12 * scale)), fill=CYAN + (255,))
    if dt < 0.2:                                   # einblenden
        alpha = canvas.getchannel("A").point(lambda v: round(v * dt / 0.2))
        canvas.putalpha(alpha)
    return canvas


def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit("ffmpeg-Fehler:\n" + res.stderr[-2000:])


def clip_path(video, shot):
    path = video / (shot.get("clip") or f"assets/{shot['id']}.mp4")
    if not path.exists():
        raise SystemExit(f"Clip fehlt: {path} (python scripts/muse_video.py {video.name})")
    return path


def clip_filter(size):
    w, h = size
    return (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},"
            f"fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=30")


def render_clip(i, shot, frames, video, tmp, size, preview, offset):
    """Realistischen Clip auf Bildgröße und Länge bringen, passend zu den anderen Teilen."""
    out = tmp / f"seg_{i:03d}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{offset:.3f}", "-i", str(clip_path(video, shot)),
         "-vf", clip_filter(size), "-frames:v", str(frames), "-an",
         "-c:v", "libx264", "-preset", "ultrafast" if preview else "medium",
         "-crf", "28" if preview else "19", "-pix_fmt", "yuv420p", str(out)])
    return out


def render_shot(i, shot, start, end, video, tmp, size, preview, chapter_start=False, offset=0.0):
    frames = max(1, round(end * FPS) - round(start * FPS))
    if shot.get("kind") == "real_clip":
        return render_clip(i, shot, frames, video, tmp, size, preview, offset)
    dur_full = shot["end"] - shot["start"]
    anim = ShotAnimator(i, shot, dur_full, video, size, chapter_start)
    out = tmp / f"seg_{i:03d}.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "ultrafast" if preview else "medium",
         "-crf", "28" if preview else "19", "-pix_fmt", "yuv420p", str(out)],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for n in range(frames):
            proc.stdin.write(anim.frame(offset + n / FPS).tobytes())
        proc.stdin.close()
    except BrokenPipeError:
        pass
    if proc.wait() != 0:
        raise SystemExit("ffmpeg-Fehler:\n" + proc.stderr.read().decode(errors="replace")[-2000:])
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


def still(video, data, at):
    from PIL import Image
    ids = [x["id"] for x in data["shots"]]
    shot = next(x for x in data["shots"] if x["start"] <= at < x["end"])
    i = ids.index(shot["id"])
    out = video / "render" / f"still_{at:.1f}.png"
    out.parent.mkdir(exist_ok=True)
    if shot.get("kind") == "real_clip":
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at - shot['start']:.3f}", "-i", str(clip_path(video, shot)),
             "-vf", clip_filter((1920, 1080)), "-frames:v", "1", str(out)])
        print(f"Einzelbild: {out}")
        return 0
    prev = data["shots"][i - 1] if i else None
    anim = ShotAnimator(i, shot, shot["end"] - shot["start"], video, (1920, 1080),
                        prev is None or prev.get("chapter") != shot.get("chapter"))
    Image.fromarray(anim.frame(at - shot["start"])).save(out)
    print(f"Einzelbild: {out}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Video rendern")
    ap.add_argument("video")
    ap.add_argument("--preview", action="store_true", help="960×540, schnell, Status bleibt")
    ap.add_argument("--from", dest="t_from", type=float, default=0.0, help="ab Sekunde (nur Vorschau)")
    ap.add_argument("--to", dest="t_to", type=float, default=None, help="bis Sekunde (nur Vorschau)")
    ap.add_argument("--still", type=float, default=None, help="nur ein Einzelbild bei Sekunde X als PNG")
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
    if args.still is not None:
        return still(video, data, args.still)
    words = json.loads((video / "timestamps.json").read_text(encoding="utf-8"))["words"]
    voice = video / data.get("voice", "voice.mp3")
    if not voice.exists():
        raise SystemExit(f"Sprachspur fehlt: {voice}")

    size = (960, 540) if args.preview else (1920, 1080)
    t_to = args.t_to if args.t_to is not None else data["duration"]
    shots = [s for s in data["shots"] if s["end"] > args.t_from and s["start"] < t_to]
    for s in shots:
        if s.get("kind") == "real_clip" and (s.get("texts") or s.get("numbers") or s.get("funke")):
            print(f"Hinweis {s['id']}: Text, Zahl und Funke werden auf realistischen Clips nicht eingeblendet.")
    out_dir = video / "render"
    out_dir.mkdir(exist_ok=True)
    name = "preview.mp4" if args.preview else "video.mp4"

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        segs = []
        all_ids = [x["id"] for x in data["shots"]]
        for s in shots:
            i = all_ids.index(s["id"])
            prev = data["shots"][i - 1] if i else None
            chapter_start = prev is None or prev.get("chapter") != s.get("chapter")
            a, b = max(s["start"], args.t_from), min(s["end"], t_to)
            segs.append(render_shot(i, s, a - args.t_from, b - args.t_from, video, tmp, size,
                                    args.preview, chapter_start, offset=a - s["start"]))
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
