"""Installiert die Schriften der Render-Skripte auf dem Raspberry Pi.

Die Skripte öffnen Schriften über Windows-Pfade wie C:/Windows/Fonts/arialbd.ttf. Pillow sucht
unter Linux bei einem unbekannten Pfad nach dem Dateinamen in ~/.local/share/fonts. Liegen die
Schriften dort unter ihrem Windows-Namen, laufen alle Skripte unverändert.

  arial.ttf, arialbd.ttf, impact.ttf, comicbd.ttf   Microsoft Core Fonts (Originalpakete, SourceForge)
  seguiemj.ttf                                      Ersatz: Twemoji (CC-BY 4.0, Mozilla-Build), denn
                                                    Segoe UI Emoji darf nur unter Windows genutzt werden

Aufruf: python pi/fonts.py      (braucht cabextract)
"""
import hashlib
import pathlib
import subprocess
import sys
import tempfile
import urllib.request

TARGET = pathlib.Path.home() / ".local" / "share" / "fonts" / "contentpipeline"
CORE = "https://downloads.sourceforge.net/corefonts/"
PACKAGES = {  # Paket: (SHA-256, benötigte Dateien)
    "arial32.exe": ("85297a4d146e9c87ac6f74822734bdee5f4b2a722d7eaa584b7f2cbf76f478f6", ["arial.ttf"]),
    "arialb32.exe": ("a425f0ffb6a1a5ede5b979ed6177f4f4f4fdef6ae7c302a7b7720ef332fec0a8", ["arialbd.ttf"]),
    "impact32.exe": ("6061ef3b7401d9642f5dfdb5f2b376aa14663f6275e60a51207ad4facf2fccfb", ["impact.ttf"]),
    "comic32.exe": ("9c6df3feefde26d4e41d4a4fe5db2a89f9123a772594d7f59afd062625cd204e", ["comicbd.ttf"]),
}
TWEMOJI = "https://github.com/mozilla/twemoji-colr/releases/download/v0.7.0/Twemoji.Mozilla.ttf"
TWEMOJI_SHA = "6d90152ee0d29e82fe2a87793af5aa4b7ad13e6538360889e141e81ed299ee8e"


def download(url, sha, dst):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()
            break
        except OSError as e:
            if attempt == 3:
                raise SystemExit(f"Download fehlgeschlagen: {url} ({e})") from None
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"Prüfsumme stimmt nicht: {url}. Nichts installiert.")
    dst.write_bytes(data)


def convert_emoji(src, dst):
    """Gibt den farbigen Zeichen einen Umriss.

    In Twemoji ist das Grundzeichen leer, nur die Farbebenen haben Umrisse. Pillow misst das
    Grundzeichen und zeichnet deshalb nichts. Ein Rechteck um alle Ebenen behebt das; sichtbar
    wird es nicht, weil beim farbigen Zeichnen nur die Ebenen zählen.
    """
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont

    font = TTFont(src)
    glyphs = font["glyf"]
    for name, layers in font["COLR"].ColorLayers.items():
        boxes = [glyphs[la.name] for la in layers if glyphs[la.name].numberOfContours]
        if glyphs[name].numberOfContours or not boxes:
            continue
        x0, y0 = min(b.xMin for b in boxes), min(b.yMin for b in boxes)
        x1, y1 = max(b.xMax for b in boxes), max(b.yMax for b in boxes)
        pen = TTGlyphPen(None)
        pen.moveTo((x0, y0))
        for point in ((x0, y1), (x1, y1), (x1, y0)):
            pen.lineTo(point)
        pen.closePath()
        glyphs[name] = pen.glyph()
        font["hmtx"][name] = (font["hmtx"][name][0], x0)
    font.save(dst)


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for package, (sha, files) in PACKAGES.items():
            if all((TARGET / f).exists() for f in files):
                continue
            download(CORE + package, sha, tmp / package)
            subprocess.run(["cabextract", "-q", "-L", "-d", str(tmp), str(tmp / package)], check=True)
            for f in files:
                (TARGET / f).write_bytes((tmp / f).read_bytes())
            print(f"{', '.join(files)} installiert")
        if not (TARGET / "seguiemj.ttf").exists():
            download(TWEMOJI, TWEMOJI_SHA, tmp / "twemoji.ttf")
            convert_emoji(tmp / "twemoji.ttf", tmp / "seguiemj.ttf")
            (TARGET / "seguiemj.ttf").write_bytes((tmp / "seguiemj.ttf").read_bytes())
            print("seguiemj.ttf (Twemoji) installiert")
    subprocess.run(["fc-cache", "-f", str(TARGET)], check=False)
    print(f"Schriften vollständig: {TARGET}")


if __name__ == "__main__":
    sys.exit(main())
