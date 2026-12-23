"""Sophies handgemalte Folien für R001. Jedes Element ist eine Ebene mit drei leicht verwackelten Fassungen (Linien „leben“)."""
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

W, H, S = 1920, 1080, 2
INK, RED, BLUE, TEAL, HAIR, YEL, GREEN, GREY, PURP = "#2b2b2b", "#E8412C", "#3b7dd8", "#1f7f86", "#e0a94a", "#ffd84d", "#2f7d4f", "#9a9a9a", "#7a4bb5"
PAPER = "#fbf6ea"
FONT = None  # setzt render.py


class Pen:
    def __init__(self, v):
        self.r = random.Random(v * 977 + 5); self.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def j(self, a=2.2):
        return self.r.uniform(-a, a)

    def line(self, pts, c=INK, w=7, close=False):
        pts = list(pts) + ([pts[0]] if close else []); out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 45))
            out += [((x0 + (x1 - x0) * i / n + self.j()) * S, (y0 + (y1 - y0) * i / n + self.j()) * S) for i in range(n)]
        out.append((pts[-1][0] * S, pts[-1][1] * S))
        self.d.line(out, fill=c, width=w * S, joint="curve")
        for x, y in (out[0], out[-1]):
            self.d.ellipse((x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2), fill=c)

    def poly(self, pts, fill, c=INK, w=7):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill); self.line(pts, c, w, True)

    def oval(self, x, y, rx, ry, c=INK, w=7, fill=None, a0=0, a1=360):
        pts = [(x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 12)]
        if fill: self.d.polygon([(px * S, py * S) for px, py in pts], fill=fill)
        if w: self.line(pts, c, w)

    def rect(self, x, y, w_, h_, fill=None, c=INK, w=7):
        pts = [(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_)]
        if fill: self.d.polygon([(a * S, b * S) for a, b in pts], fill=fill)
        self.line(pts, c, w, True)

    def text(self, x, y, t, size, c=INK, anchor="mm", rot=0):
        f = ImageFont.truetype(FONT, size * S); x += self.j(1); y += self.j(1)
        if rot:
            l = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((x * S, y * S), t, font=f, fill=c, anchor=anchor)
            self.im.alpha_composite(l.rotate(rot, center=(x * S, y * S), resample=Image.BICUBIC)); self.d = ImageDraw.Draw(self.im)
        else:
            self.d.text((x * S, y * S), t, font=f, fill=c, anchor=anchor, stroke_width=S, stroke_fill=c)

    def heart(self, x, y, r, c=RED):
        pts = [(x + r * 16 * math.sin(t) ** 3 / 16, y - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
               for t in [i * math.pi / 20 for i in range(40)]]
        self.poly(pts, c, c, 6)

    def check(self, x, y, s=1.0):
        self.line([(x - 26 * s, y), (x - 6 * s, y + 24 * s), (x + 36 * s, y - 34 * s)], GREEN, 13)

    def bubble(self, x, y, rx, ry, tx, ty):
        self.oval(x, y, rx, ry, fill="white"); sx = x + (tx - x) * .45; sy = y + ry * .9
        self.d.polygon([((sx - 26) * S, (sy - 10) * S), ((sx + 26) * S, (sy - 10) * S), (tx * S, ty * S)], fill="white")
        self.line([(sx - 26, sy), (tx, ty), (sx + 26, sy)])

    # Figuren: Kopf (x, y), Größe k. Strichmännchen mit Erkennungszeichen
    def person(self, who, x, y, k=1.0, arm=None, coat=None):
        R = 48 * k; b = y + R + 150 * k
        coat = coat or {"tim": TEAL, "sophie": "#7fa6d6", "jonas": "#b5b5b5"}[who]; skin = {"tim": "#8a5a3c"}.get(who, "#ffe0c7")
        if who == "sophie":
            self.poly([(x - R * 1.15, y - R * .3), (x - R * 1.5, y + R * 2.2), (x - R * .5, y + R * 2), (x + R * .5, y + R * 2), (x + R * 1.5, y + R * 2.2), (x + R * 1.15, y - R * .3), (x, y - R * .6)], HAIR, INK, 5)
        self.poly([(x - 36 * k, y + R), (x + 36 * k, y + R), (x + 58 * k, b), (x - 58 * k, b)], coat, INK, 6)
        self.line([(x - 26 * k, b), (x - 32 * k, b + 95 * k)]); self.line([(x + 26 * k, b), (x + 32 * k, b + 95 * k)])
        self.line([(x - 38 * k, y + R + 30 * k), (x - 92 * k, y + R + 88 * k)])
        ax, ay = arm or (92, 88); self.line([(x + 38 * k, y + R + 30 * k), (x + ax * k, y + R + ay * k)])
        self.oval(x, y, R, R, fill=skin)
        if who == "tim":
            self.oval(x, y - R * .25, R * 1.02, R * .85, c=INK, w=5, fill="#fff3c9", a0=180, a1=360)
        if who == "sophie":
            self.oval(x, y - R * .25, R * 1.04, R * .9, c=INK, w=4, fill=HAIR, a0=180, a1=360)
        if who == "jonas":
            self.oval(x, y - R * .2, R * 1.08, R * 1.0, c=INK, w=5, fill=GREEN, a0=180, a1=360); self.line([(x - R * .4, y + R * .42), (x + R * .4, y + R * .42)], "#5b3a22", 6)
        for sx in (-1, 1):
            self.oval(x + sx * R * .36, y + R * .08, 4 * k, 5 * k, fill=INK, w=3)
        self.oval(x, y + R * (.45 if who != "jonas" else .62), R * .34, R * .22, w=5, a0=12, a1=168) if who != "jonas" else self.line([(x - R * .2, y + R * .7), (x + R * .2, y + R * .7)], w=4)

    def mug(self, x, y):
        self.rect(x, y, 44, 48, "white", w=5); self.oval(x + 50, y + 24, 14, 15, w=5)

    def box(self, x, y, s=90):
        self.rect(x, y, s, s * .8, "#d9b382", w=5); self.line([(x + s / 2, y), (x + s / 2, y + s * .3)], w=5)

    def yog(self, x, y, k=1.0):
        self.poly([(x - 34 * k, y - 40 * k), (x + 34 * k, y - 40 * k), (x + 26 * k, y + 40 * k), (x - 26 * k, y + 40 * k)], "white", INK, 5)
        self.oval(x, y - 40 * k, 38 * k, 9 * k, fill="#ff9db0", w=5); self.oval(x, y + 5 * k, 12 * k, 12 * k, fill=RED, w=0)

    def fridge(self, x, y, k=1.0):
        self.rect(x, y, 230 * k, 420 * k, "#eef5f7"); self.line([(x, y + 140 * k), (x + 230 * k, y + 140 * k)])
        self.line([(x + 200 * k, y + 60 * k), (x + 200 * k, y + 110 * k)], w=10); self.line([(x + 200 * k, y + 175 * k), (x + 200 * k, y + 250 * k)], w=10)

    def drops(self, seed, n):
        r = random.Random(seed)
        for _ in range(n):
            x, y, l, w = r.randint(120, 1800), r.randint(60, 420), r.randint(120, 460), r.randint(8, 18)
            self.d.line((x * S, y * S, x * S, (y + l) * S), fill=(90, 150, 220, 110), width=w * S)
            self.d.ellipse(((x - w) * S, (y + l - w) * S, (x + w) * S, (y + l + w * 1.4) * S), fill=(80, 140, 215, 150))
            self.d.ellipse(((x - w * 2.2) * S, (y - w * 1.6) * S, (x + w * 2.2) * S, (y + w * 1.6) * S), fill=(90, 150, 220, 90))


def bars(p, tim, sophie):
    p.line([(560, 250), (560, 800), (1360, 800)], w=9)
    for i, (n, v, c) in enumerate((("Tim", tim, TEAL), ("Sophie", sophie, HAIR))):
        x = 680 + i * 340
        if v: p.rect(x, 430, 190, 370, c)
        p.text(x + 95, 850, n, 64); p.text(x + 95, 380 if v else 750, str(v), 96, RED if v else INK)


def hat(p, x, y):
    p.poly([(x - 62, y), (x + 62, y), (x, y - 135)], YEL); p.line([(x - 38, y - 48), (x + 42, y - 36)], RED, 9); p.oval(x, y - 140, 14, 14, fill=RED, w=4)


def confetti(p, seed=3):
    r = random.Random(seed)
    for _ in range(60):
        x, y, c = r.randint(60, 1860), r.randint(40, 880), r.choice([RED, BLUE, YEL, GREEN, PURP])
        if 520 < x < 1400 and 300 < y: continue
        a = p.r.uniform(0, 3.1); p.line([(x, y), (x + 22 * math.cos(a), y + 22 * math.sin(a))], c, 9)


def ruled(p):
    p.line([(150, 185), (1770, 185)], RED, 5)


def title(t):
    def f(p): p.text(960, 115, t, 104); ruled(p)
    return f


def liste(i, t, ok):
    def f(p):
        y = 300 + i * 150; p.rect(260, y - 40, 80, 80, "white"); p.text(400, y, t, 96, anchor="lm")
        if ok: p.check(300, y)
    return f


def chefin(p):
    x, y = 1420, 420
    p.poly([(x - 100, y - 20), (x - 104, y + 90), (x - 60, y + 95), (x + 60, y + 95), (x + 104, y + 90), (x + 100, y - 20), (x, y - 80)], "#d5d8dc")
    p.oval(x, y, 80, 86, fill="#ffe0c7"); p.oval(x, y - 25, 84, 68, fill="#d5d8dc", a0=180, a1=360, w=5)
    for sx in (-1, 1): p.oval(x + sx * 36, y + 8, 28, 20, RED, 9, fill="white"); p.oval(x + sx * 36, y + 8, 5, 6, fill=INK, w=2)
    p.line([(x - 8, y + 8), (x + 8, y + 8)], RED, 8); p.line([(x - 62, y - 26), (x - 14, y - 22)], w=6); p.line([(x + 14, y - 34), (x + 62, y - 46)], w=6)
    p.line([(x - 24, y + 52), (x + 24, y + 50)], w=6)
    p.poly([(x - 90, y + 90), (x + 90, y + 90), (x + 130, y + 432), (x - 130, y + 432)], "#333333")
    p.rect(x + 150, y + 322, 150, 110, "#8b5a34"); p.oval(x + 225, y + 318, 34, 28, a0=180, a1=360)


# Folie → Element → Zeichenfunktion
E = {
    "t1": title("Wie ich zu meinem Freund kam"),
    "kaffee": lambda p: (p.rect(880, 560, 170, 250, "#c9ced3"), p.rect(905, 590, 120, 60, "#5b6670", w=5), p.mug(935, 750), [p.line([(945 + i * 18, 735), (940 + i * 18, 712), (950 + i * 18, 690)], GREY, 5) for i in range(2)], p.text(965, 900, "Kaffeeküche", 60)),
    "stumm": lambda p: (p.person("jonas", 1475, 440, 1.15), p.rect(1540, 560, 130, 110, "#9aa7b0"), p.bubble(1650, 330, 95, 62, 1545, 420), p.text(1650, 322, ". . .", 80), p.text(1475, 890, "weiß Bescheid", 58)),
    "herz5": lambda p: (p.person("sophie", 960, 470, 1.25), p.heart(1130, 330, 62), p.heart(800, 300, 40), p.heart(1200, 480, 32)),
    "tim1": lambda p: (p.person("tim", 620, 430, 1.35), p.mug(745, 610), p.text(620, 900, "Tim (Kollege)", 60)),
    "nett": lambda p: (p.text(330, 400, "nett", 84, GREEN, rot=8), p.check(330, 480, .8)),
    "laut": lambda p: (p.text(330, 640, "LAUT", 120, RED, rot=-7), [p.oval(560, 480, 90 + i * 32, 90 + i * 32, RED, 6, a0=140, a1=215) for i in range(1, 3)]),
    "ich1": lambda p: (p.person("sophie", 1330, 430, 1.35), p.mug(1455, 610), p.text(1330, 900, "Ich", 60)),
    "frage": lambda p: (p.bubble(1010, 330, 175, 95, 1240, 440), p.text(1010, 325, "ganz normale", 52), p.text(1010, 375, "Frage", 52)),
    "t2": title("Mein Umzug in Zahlen"),
    "helfer": lambda p: (p.text(230, 320, "Helfer:", 100, anchor="lm"), p.text(1000, 320, "2", 130, BLUE)),
    "spiegel": lambda p: (p.rect(1330, 260, 290, 560, "#dfeef5", w=10), p.person("tim", 1475, 420, 1.0, coat="#cfe3f7"), [p.oval(1570 + i * 26, 535 - (i % 2) * 18, 15, 19, fill=RED, w=4) for i in (-1, 0, 1)], p.line([(1570, 555), (1567, 610)], GREEN, 8), p.heart(1640, 270, 30), p.text(1475, 880, "Generalprobe", 58)),
    "kisten": lambda p: (p.text(230, 500, "Kisten:", 100, anchor="lm"), p.text(1000, 500, "34", 130, BLUE)),
    "hemd": lambda p: (p.text(230, 680, "Helfer im Hemd:", 100, anchor="lm"), p.text(1000, 680, "1", 130, RED)),
    "suess": lambda p: (p.heart(1115, 670, 58), p.text(620, 830, "(süß)", 90, RED, rot=4)),
    "stapel": lambda p: [p.box(1210 + c * 95 + r_ * 20, 800 - r_ * 78) for r_ in range(3) for c in range(5 - r_)],
    "tropf1": lambda p: p.drops(1, 7), "tropf2": lambda p: p.drops(2, 12), "tropf3": lambda p: p.drops(4, 18),
    "t3": title("Meine neue Wohnung"),
    "durch": lambda p: p.line([(560, 130), (1360, 105)], RED, 14),
    "tim3": lambda p: (p.person("tim", 430, 470, 1.15), p.text(430, 890, "Tim", 60)),
    "blase3": lambda p: (p.bubble(760, 330, 230, 85, 500, 440), p.text(760, 330, "Zieh doch zu uns!", 60)),
    "jonas3": lambda p: (p.person("jonas", 760, 540, 1.0), p.text(760, 890, "Jonas", 60)),
    "ich3": lambda p: (p.person("sophie", 1060, 540, 1.0), p.text(1060, 890, "ich", 60)),
    "kuehl": lambda p: (p.fridge(1360, 400, 1.05), p.text(1480, 890, "1 Kühlschrank", 60)),
    "yog": lambda p: [(p.yog(1680 + (i % 2) * 110, 460 + (i // 2) * 130), p.line([(1640 + (i % 2) * 110, 410 + (i // 2) * 130), (1720 + (i % 2) * 110, 510 + (i // 2) * 130)], RED, 10)) for i in range(5)],
    "kuehl4": lambda p: p.fridge(520, 330, 1.25),
    "auge": lambda p: (p.person("tim", 1250, 420, 1.2), p.text(1400, 330, "Z z z", 80, BLUE, rot=12), p.yog(1385, 600)),
    "schloss": lambda p: (p.line([(505, 560), (825, 640)], GREY, 16), p.line([(505, 640), (825, 560)], GREY, 16), p.oval(664, 570, 40, 50, a0=180, a1=360, w=12), p.rect(604, 570, 120, 100, YEL), p.oval(664, 612, 11, 11, fill=INK), p.line([(664, 612), (664, 645)], w=8)),
    "moment": lambda p: (p.heart(1010, 330, 95), p.text(1010, 325, "?", 130, "white")),
    "t5": title("Wer hat sich getraut?"),
    "bar0": lambda p: bars(p, 0, 0), "bar1": lambda p: bars(p, 1, 1),
    "geuebt": lambda p: (p.text(300, 330, "geübt:", 76, BLUE), p.text(300, 420, "ständig", 92, RED, rot=5), p.line([(400, 480), (660, 690)], RED, 7), p.line([(612, 676), (660, 690), (645, 642)], RED, 7)),
    "perueck": lambda p: (p.oval(1600, 400, 80, 100, fill=HAIR, w=5), p.poly([(1525, 400), (1505, 580), (1570, 570)], HAIR, INK, 5), p.poly([(1675, 400), (1695, 580), (1630, 570)], HAIR, INK, 5), p.person("jonas", 1600, 430, 1.1), p.text(1600, 870, "„Sophie“", 64, RED)),
    "alsich": lambda p: (p.person("jonas", 300, 430, 1.1), p.text(300, 870, "„Tim“", 64, RED)),
    "herz6": lambda p: p.heart(945, 420, 75),
    "huete": lambda p: (hat(p, 775, 330), hat(p, 1115, 330)), "konf": confetti,
    "uhr": lambda p: (p.oval(1610, 480, 150, 150, fill="white", w=9), p.line([(1610, 480), (1610, 380)], w=10), p.line([(1610, 480), (1612, 412)], RED, 10), p.oval(1610, 480, 9, 9, fill=INK), p.text(1610, 700, "Probe 3", 84, RED, rot=4)),
    "t7": title("Mit wem Tim schon geübt hat"),
    "l0": liste(0, "Spiegel", 1), "l1": liste(1, "Jonas", 1), "l2": liste(2, "Tante Gabi", 1), "l3": liste(3, "Sophie", 0),
    "t8": lambda p: p.text(960, 115, "Und ihr?", 120),
    "komm": lambda p: (p.bubble(540, 420, 400, 180, 330, 700), p.text(540, 380, "Wie seid ihr", 74), p.text(540, 465, "zusammengekommen?", 74)),
    "tuer": lambda p: (p.rect(1180, 215, 480, 640, "#e9dcc3", w=10), p.oval(1615, 560, 14, 14, fill=YEL)),
    "t9": title("Nächste Folge"),
    "abo": lambda p: (p.rect(250, 420, 640, 190, RED, w=10), p.text(570, 512, "ABONNIEREN", 112, "white"), p.line([(905, 700), (840, 625)], w=12), p.line([(838, 668), (836, 622), (884, 628)], w=12)),
    "chefn": lambda p: p.text(1420, 915, "Tims Chefin", 60),
    "ding": lambda p: p.text(1050, 235, "Ding dong!", 76, BLUE, rot=10), "chef": chefin,
}


@lru_cache(None)
def layer(name, v):
    p = Pen(v); E[name](p); return p.im.resize((W, H), Image.LANCZOS)


@lru_cache(2)
def paper(wet=False):
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for x in range(60, W, 60): d.line((x, 0, x, H), fill="#f0e8d4")
    for y in range(60, H, 60): d.line((0, y, W, y), fill="#f0e8d4")
    return im


def frame(items, tick):
    """items = [(Name, Alter in s, Ausblenden)]; Pop-in in den ersten 0,16 s."""
    im = paper().copy(); v = tick % 3
    for name, age in items:
        l = layer(name, v)
        if age < 0.16:
            k = 1.18 - .18 * age / .16; bb = l.getbbox(); c = l.crop(bb); n = c.resize((int(c.width * k), int(c.height * k)), Image.BILINEAR)
            im.paste(n, (bb[0] - (n.width - c.width) // 2, bb[1] - (n.height - c.height) // 2), n)
        else:
            im.paste(l, (0, 0), l)
    return im
