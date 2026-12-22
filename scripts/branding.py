#!/usr/bin/env python3
"""Kanal-Branding Maschinenmorgen: Profilbild und Banner lokal mit Pillow (keine API-Kosten).

Aufruf: python scripts/branding.py
Ergebnis: channel/branding/profile.png (800×800) und channel/branding/banner.png (2560×1440).
Text wird hier gesetzt, nie vom Bildmodell erzeugt (channel/prompts.md).
"""
import pathlib
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSES = ROOT / "channel" / "mascot" / "poses"
OUT = ROOT / "channel" / "branding"
FONTS = pathlib.Path("C:/Windows/Fonts")
PAPER = (239, 233, 221)
INK = (20, 20, 20)
NEON = (0, 229, 255)


def paper(w, h, seed=7):
    """Warmes Papier mit feiner Körnung und leichter Vignette."""
    random.seed(seed)
    base = Image.new("RGB", (w, h), PAPER)
    noise = Image.effect_noise((w // 2, h // 2), 18).resize((w, h)).filter(ImageFilter.GaussianBlur(0.6))
    grain = Image.merge("RGB", [noise] * 3)
    img = Image.blend(base, grain, 0.06)
    vign = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vign).ellipse((-w * 0.2, -h * 0.3, w * 1.2, h * 1.3), fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(min(w, h) // 6))
    dark = Image.new("RGB", (w, h), (215, 207, 192))
    return Image.composite(img, dark, vign)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def fit(im, height):
    return im.resize((int(im.width * height / im.height), height), Image.LANCZOS)


def profile():
    size = 800
    img = paper(size, size, seed=3)
    d = ImageDraw.Draw(img)
    # Neon-Ring als Akzent, liegt innerhalb des Kreis-Ausschnitts von YouTube
    d.ellipse((40, 40, size - 40, size - 40), outline=NEON, width=14)
    d.ellipse((26, 26, size - 26, size - 26), outline=INK, width=4)
    funke = Image.open(POSES / "waving.png").convert("RGBA")
    funke = fit(funke, 600)
    img.paste(funke, ((size - funke.width) // 2, 120), funke)
    img.save(OUT / "profile.png", optimize=True)


def banner():
    w, h = 2560, 1440
    sx, sy, sw, sh = (w - 1546) // 2, (h - 423) // 2, 1546, 423  # sicherer Bereich
    img = paper(w, h, seed=11)
    d = ImageDraw.Draw(img)
    # feine Tusche-Schraffur am oberen und unteren Rand (nur Deko außerhalb des sicheren Bereichs)
    for i in range(0, w, 22):
        d.line((i, 0, i + 120, 120), fill=(60, 60, 60), width=2)
        d.line((i, h, i + 120, h - 120), fill=(60, 60, 60), width=2)
    funke = fit(Image.open(POSES / "point_left.png").convert("RGBA"), sh - 10)
    part1, part2 = "Maschinen", "morgen"
    room = sw - funke.width - 80  # Platz links von Funke
    size = 150
    while d.textlength(part1 + part2, font=font("seguibl.ttf", size)) > room:
        size -= 2
    title = font("seguibl.ttf", size)
    sub = font("segoeuib.ttf", int(size * 0.36))
    tx, ty = sx + 20, sy + (sh - int(size * 1.95)) // 2
    d.text((tx, ty), part1, font=title, fill=INK)
    x2 = tx + d.textlength(part1, font=title)
    d.text((x2, ty), part2, font=title, fill=NEON, stroke_width=6, stroke_fill=INK)
    # Neon-Unterstrich wie ein Leuchtstreifen
    uy = ty + int(size * 1.37)
    d.rounded_rectangle((tx, uy, x2 + d.textlength(part2, font=title), uy + 12), radius=6, fill=NEON)
    d.text((tx + 4, uy + int(size * 0.28)), "Robotik & Zukunft, verständlich gezeichnet.", font=sub, fill=INK)
    img.paste(funke, (sx + sw - funke.width, sy + 5), funke)
    img.save(OUT / "banner.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    profile()
    banner()
    print("ok:", OUT / "profile.png", OUT / "banner.png")
