"""Schneidet Shorts (9:16) aus dem gerenderten Langvideo (Stufe vor `distribute`).

Liest videos/NNN-slug/shorts/shorts.json. Jeder Eintrag braucht zusätzlich zu
den Feldern für distribute.py:
  "start": 19.6, "end": 59.9      Sekunden im Langvideo
  "headline": "Das Moravec-Paradox" Text oben im Clip
Ergebnis: shorts/<id>.mp4 in 1080x1920, Bild mittig beschnitten auf Papierton, Untertitel
eingebrannt, am Ende 2 Sekunden Funke (winkend) mit Kanalname.

Aufruf:
  python scripts/shorts.py videos/001-roboterhaende
Nur Standardbibliothek plus Pillow; braucht ffmpeg im PATH.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1080, 1920
PAPER = (242, 236, 222)
INK = (17, 17, 17)
NEON = (0, 229, 255)
FONT = "C:/Windows/Fonts/arialbd.ttf"
OUTRO = 2.0


def srt_time(s):
    h, m = divmod(int(s), 3600)
    m, sec = divmod(m, 60)
    return f"{h:02}:{m:02}:{sec:02},{int(round((s - int(s)) * 1000)):03}"


def parse_srt(path):
    blocks = re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip())
    out = []
    for b in blocks:
        lines = b.strip().splitlines()
        if len(lines) < 3:
            continue
        a, z = lines[1].split(" --> ")
        to_s = lambda t: sum(float(x) * f for x, f in zip(t.replace(",", ".").split(":"), (3600, 60, 1)))
        out.append((to_s(a), to_s(z), " ".join(lines[2:])))
    return out


def cut_srt(cues, start, end, dst):
    rows, n = [], 0
    for a, z, text in cues:
        if z <= start or a >= end:
            continue
        n += 1
        rows.append(f"{n}\n{srt_time(max(a, start) - start)} --> {srt_time(min(z, end) - start)}\n{text}\n")
    dst.write_text("\n".join(rows), encoding="utf-8")


def fit_font(draw, text, max_w, size):
    while size > 30:
        f = ImageFont.truetype(FONT, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(FONT, size)


def frame_png(headline, dst):
    """Hintergrund: Papier, Überschrift oben, Neon-Linie."""
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    f = fit_font(d, headline, W - 120, 92)
    tw = d.textlength(headline, font=f)
    d.text(((W - tw) / 2, 250), headline, font=f, fill=INK)
    d.rectangle([(W - tw) / 2, 370, (W + tw) / 2, 382], fill=NEON)
    # Bildfläche 1080x911 ab y=470 (16:9-Bild auf 1620 skaliert, mittig beschnitten)
    im.save(dst)


def outro_png(dst):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    funke = Image.open(ROOT / "channel/mascot/poses/waving.png").convert("RGBA")
    funke.thumbnail((760, 1000))
    im.paste(funke, ((W - funke.width) // 2, 420), funke)
    f = ImageFont.truetype(FONT, 96)
    for text, y, color in (("Maschinen", 1480, INK), ("morgen", 1590, NEON)):
        tw = d.textlength(text, font=f)
        d.text(((W - tw) / 2, y), text, font=f, fill=color, stroke_width=3 if color == NEON else 0, stroke_fill=INK)
    f2 = ImageFont.truetype(FONT, 46)
    t = "Ganzes Video auf dem Kanal"
    d.text(((W - d.textlength(t, font=f2)) / 2, 1730), t, font=f2, fill=INK)
    im.save(dst)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    video = (ROOT / sys.argv[1]).resolve()
    shorts_dir = video / "shorts"
    shorts = json.loads((shorts_dir / "shorts.json").read_text(encoding="utf-8"))
    src = video / "render" / "video.mp4"
    cues = parse_srt(video / "render" / "captions.srt")
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg fehlt im PATH.")
    work = shorts_dir / "_work"
    work.mkdir(exist_ok=True)
    outro_png(work / "outro.png")
    for s in shorts:
        sid, start, end = s["id"], float(s["start"]), float(s["end"])
        frame_png(s["headline"], work / f"{sid}_bg.png")
        cut_srt(cues, start, end, work / f"{sid}.srt")
        dur = end - start
        # Untertitel im ffmpeg-Filter: Pfad relativ, weil Laufwerksbuchstaben stören.
        style = ("FontName=Arial,Bold=1,FontSize=12,PrimaryColour=&H00111111,OutlineColour=&H00DEECF2,"
                 "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=36,MarginL=12,MarginR=12")
        main_part = work / f"{sid}_main.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
                        "-i", str(src), "-i", f"{sid}_bg.png", "-filter_complex",
                        f"[0:v]scale=1620:-2,crop={W}:ih[v];[1:v][v]overlay=0:470,"
                        f"subtitles={sid}.srt:force_style='{style}'[out]",
                        "-map", "[out]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                        main_part.name], check=True, cwd=work)
        outro_part = work / f"{sid}_outro.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", f"{OUTRO}", "-i", "outro.png",
                        "-f", "lavfi", "-t", f"{OUTRO}", "-i", "anullsrc=r=44100:cl=stereo",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-b:a", "160k", outro_part.name], check=True, cwd=work)
        (work / f"{sid}_list.txt").write_text(f"file '{main_part.name}'\nfile '{outro_part.name}'\n", encoding="utf-8")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{sid}_list.txt",
                        "-c", "copy", str(shorts_dir / s["file"])], check=True, cwd=work)
        print(f"{sid}: {s['file']} ({dur + OUTRO:.1f} s)")


if __name__ == "__main__":
    main()
