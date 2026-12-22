"""F004: Titelkarte, Chat-Bildschirme (eigenes neutrales Messenger-Design, kein echtes App-Design) und Thumbnails, alles per Pillow.
    python channels/fettnapf/videos/F004-falscher-chat/make_cards.py
"""
import pathlib, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = pathlib.Path(__file__).resolve().parent
CAST = HERE.parents[1] / "cast"
SRC = HERE / "thumbs_src"; SRC.mkdir(exist_ok=True)
CHAT = HERE / "chat"; CHAT.mkdir(exist_ok=True)
W, H = 1080, 1920
RED, YEL = (0xE8, 0x41, 0x2C), (0xFF, 0xD4, 0x00)
IMPACT, ARIAL, ARIALR = "C:/Windows/Fonts/impact.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"
EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
EMO = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
CLIP_A = "clipA_v2.mp4"


def frame(clip, t):
    p = SRC / f"{pathlib.Path(clip).stem}_{t}.png"
    if not p.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(HERE / "clips" / clip), "-frames:v", "1", str(p)], check=True)
    return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)


def centered(d, y, lines, font, sw):
    for text, color in lines:
        w = d.textlength(text, font=font); d.text(((W - w) / 2, y), text, font=font, fill=color, stroke_width=sw, stroke_fill="black")
        y += int(font.size * 1.12)
    return y


def band(img, y0, y1, alpha=150):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(y0, y1):
        edge = min(y - y0, y1 - y) / 80
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(alpha * min(1, edge))))
    return Image.alpha_composite(img.convert("RGBA"), ov)


def badge(img, xy, text="1 neue Nachricht", size=46):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(ARIAL, size)
    w = d.textlength(text, font=f); x, y = xy
    d.rounded_rectangle((x, y, x + w + 110, y + size + 40), radius=(size + 40) // 2, fill=RED, outline="white", width=5)
    d.ellipse((x + 18, y + 14, x + 18 + size + 12, y + 26 + size), fill="white")
    d.text((x + 18 + (size + 12) / 2, y + 20 + size / 2), "1", font=ImageFont.truetype(ARIAL, size - 6), fill=RED, anchor="mm")
    d.text((x + 90, y + 18), text, font=f, fill="white")


def title_card():
    base = ImageEnhance.Color(frame(CLIP_A, 2.2)).enhance(1.35)
    base = ImageEnhance.Contrast(base).enhance(1.1)
    img = band(base, 860, 1560, 170)
    # „ER LÄSTERT IM TEAMCHAT.“ weiß, leicht schräg
    t1 = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d1 = ImageDraw.Draw(t1)
    centered(d1, 10, [("ER LÄSTERT", "white"), ("IM TEAMCHAT.", "white")], ImageFont.truetype(IMPACT, 132), 10)
    t1 = t1.rotate(4, expand=False, resample=Image.BICUBIC)
    img.alpha_composite(t1, (0, 900))
    # gelber Warnstreifen mit „DIE CHEFIN LIEST MIT.“ in Napf-Rot
    stripe = Image.new("RGBA", (W + 200, 220), YEL + (255,)); ds = ImageDraw.Draw(stripe)
    for x in range(-200, W + 400, 90):
        ds.polygon([(x, 0), (x + 40, 0), (x - 10, 22), (x - 50, 22)], fill="black")
        ds.polygon([(x, 220), (x + 40, 220), (x - 10, 198), (x - 50, 198)], fill="black")
    sz = 140
    while True:
        f = ImageFont.truetype(IMPACT, sz); tw = ds.textlength("DIE CHEFIN LIEST MIT.", font=f)
        if tw <= 960: break
        sz -= 2
    ds.text(((W + 200 - tw) / 2, (220 - sz * 1.2) / 2 + 6), "DIE CHEFIN LIEST MIT.", font=f, fill=RED, stroke_width=7, stroke_fill="black")
    stripe = stripe.rotate(-3, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(stripe, (-100 - (stripe.width - W - 200) // 2, 1250))
    badge(img, (330, 760))
    p = HERE / "titlecard.png"; img.convert("RGB").save(p); return p


# ---------- Chat ----------
BG = None


def chat_bg():
    global BG
    if BG is None:
        o = Image.open(CAST / "orte" / "grossraumbuero.png").convert("RGB").resize((W, H), Image.LANCZOS)
        o = o.filter(ImageFilter.GaussianBlur(18))
        BG = ImageEnhance.Brightness(o).enhance(0.6)
    return BG.copy()


PX0, PY0, PX1, PY1 = 110, 150, 970, 1760  # Handy
SX0, SY0, SX1, SY1 = PX0 + 26, PY0 + 26, PX1 - 26, PY1 - 26  # Bildschirm
F_MSG = ImageFont.truetype(ARIALR, 44); F_NAME = ImageFont.truetype(ARIAL, 34); F_TIME = ImageFont.truetype(ARIALR, 28)
F_EMO = ImageFont.truetype(EMOJI, 40)
PEOPLE = {"Dr. Berger": ((0x8E, 0x44, 0xAD), "HB"), "Tim": ((0x1F, 0x8A, 0x8A), "TO"), "Jonas": ((0x2E, 0x7D, 0x32), "JP")}


def runs(text):
    out, pos = [], 0
    for m in EMO.finditer(text):
        if m.start() > pos: out.append((text[pos:m.start()], False))
        out.append((m.group(), True)); pos = m.end()
    if pos < len(text): out.append((text[pos:], False))
    return out


def tlen(d, text):
    return sum(d.textlength(t, font=F_EMO if e else F_MSG) for t, e in runs(text))


def wrap(d, text, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and tlen(d, t) > maxw: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]


def draw_runs(d, xy, text, fill):
    x, y = xy
    for t, e in runs(text):
        if e:
            d.text((x, y + 2), t, font=F_EMO, embedded_color=True); x += d.textlength(t, font=F_EMO)
        else:
            d.text((x, y), t, font=F_MSG, fill=fill); x += d.textlength(t, font=F_MSG)


def avatar(d, cx, cy, who, r=34):
    col, ini = PEOPLE[who]
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    d.text((cx, cy), ini, font=ImageFont.truetype(ARIAL, int(r * 0.8)), fill="white", anchor="mm")


def bubble_h(d, who, text):
    lines = wrap(d, text, 520)
    return len(lines) * 56 + (48 if who != "Tim" else 0) + 54


def chat_screen(name, msgs, typing=False, hl=None):
    """msgs = [(zeit, absender, text)]; Tim = eigene Nachrichten rechts. hl = Text (Teilstring) in Napf-Rot."""
    img = chat_bg().convert("RGBA"); d = ImageDraw.Draw(img)
    # Schatten + Handy
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((PX0 + 10, PY0 + 24, PX1 + 10, PY1 + 24), 90, fill=(0, 0, 0, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); d = ImageDraw.Draw(img)
    d.rounded_rectangle((PX0, PY0, PX1, PY1), 90, fill=(22, 22, 26))
    d.rounded_rectangle((SX0, SY0, SX1, SY1), 66, fill=(0xF2, 0xF3, 0xF7))
    # Kopfzeile
    d.rounded_rectangle((SX0, SY0, SX1, SY0 + 190), 66, fill=(0x23, 0x2B, 0x3A)); d.rectangle((SX0, SY0 + 120, SX1, SY0 + 190), fill=(0x23, 0x2B, 0x3A))
    d.rounded_rectangle(((SX0 + SX1) / 2 - 90, SY0 + 16, (SX0 + SX1) / 2 + 90, SY0 + 46), 15, fill=(10, 10, 12))
    for i, who in enumerate(("Dr. Berger", "Tim", "Jonas")):
        avatar(d, SX0 + 80 + i * 44, SY0 + 128, who, 30)
    d.text((SX0 + 230, SY0 + 92), "Team Marketing", font=ImageFont.truetype(ARIAL, 44), fill="white")
    d.text((SX0 + 230, SY0 + 142), "6 Mitglieder", font=F_TIME, fill=(0xB8, 0xC2, 0xD3))
    # Nachrichten von unten nach oben
    y = SY1 - 60
    items = list(msgs) + ([("", "Dr. Berger", None)] if typing else [])
    blocks = []
    for t, who, text in reversed(items):
        h = 110 if text is None else bubble_h(d, who, text)
        y -= h + 22
        if y < SY0 + 210: break
        blocks.append((y, t, who, text, h))
    for y, t, who, text, h in blocks:
        mine = who == "Tim"
        if text is None:  # „schreibt …“
            x0 = SX0 + 110
            d.rounded_rectangle((x0, y, x0 + 190, y + 90), 40, fill="white", outline=(0xD5, 0xD8, 0xE0), width=2)
            for k in range(3): d.ellipse((x0 + 42 + k * 42, y + 33, x0 + 66 + k * 42, y + 57), fill=(0x9A, 0xA1, 0xAE))
            avatar(d, SX0 + 58, y + 50, who)
            d.text((x0 + 210, y + 30), "Dr. Berger schreibt …", font=F_TIME, fill="white" if False else (0x6B, 0x72, 0x80))
            continue
        lines = wrap(d, text, 520)
        bw = max(max(tlen(d, ln) for ln in lines), d.textlength(who, font=F_NAME) if not mine else 0) + 60
        bw = max(bw, 230)
        if mine:
            x1 = SX1 - 30; x0 = x1 - bw; fill, out = (0xCF, 0xE3, 0xFF), None
        else:
            x0 = SX0 + 110; x1 = x0 + bw; fill, out = "white", (0xD5, 0xD8, 0xE0)
            avatar(d, SX0 + 58, y + h - 40, who)
        d.rounded_rectangle((x0, y, x1, y + h), 34, fill=fill, outline=out, width=2 if out else 0)
        ty = y + 20
        if not mine:
            d.text((x0 + 30, ty), who, font=F_NAME, fill=PEOPLE[who][0]); ty += 48
        for ln in lines:
            if hl and hl in ln:
                a, b = ln.split(hl, 1)
                draw_runs(d, (x0 + 30, ty), a, (20, 20, 24))
                xa = x0 + 30 + tlen(d, a)
                d.text((xa, ty), hl, font=ImageFont.truetype(ARIAL, 44), fill=RED)
                draw_runs(d, (xa + d.textlength(hl, font=ImageFont.truetype(ARIAL, 44)), ty), b, (20, 20, 24))
            else:
                draw_runs(d, (x0 + 30, ty), ln, (20, 20, 24))
            ty += 56
        tw = d.textlength(t, font=F_TIME)
        d.text((x1 - tw - 26, y + h - 42), t, font=F_TIME, fill=(0x80, 0x88, 0x96))
    p = CHAT / f"{name}.png"; img.convert("RGB").save(p); return p


C1 = [("09:02", "Dr. Berger", "Guten Morgen! Um 10 stelle ich die Quartalszahlen vor."),
      ("09:04", "Tim", "wetten es werden wieder 80 folien 😴"),
      ("09:04", "Tim", "mit cliparts von 2004"),
      ("09:05", "Tim", "jonas hat gesagt ihre präsis sind besser als schlaftabletten")]
C2 = [("09:07", "Tim", "haha falscher chat, war über einen anderen kurs 😅"),
      ("09:11", "Dr. Berger", "Kein Problem, Herr Okafor."),
      ("09:11", "Dr. Berger", "Es sind übrigens 81 Folien.")]


def chat_frames():
    """Liste (png, dauer, ding) in Abspielreihenfolge: Chat 1 und Chat 2."""
    rd = lambda s: round(min(4.2, (1.2 + 0.06 * len(s)) * 0.8), 2)
    one = [(chat_screen(f"c1_{i}", C1[:i + 1]), rd(C1[i][2]), True) for i in range(len(C1))]
    hist = C1[1:]
    two = [(chat_screen("c2_0", hist + C2[:1]), rd(C2[0][2]), True),
           (chat_screen("c2_typing", hist + C2[:1], typing=True), 1.6, False),
           (chat_screen("c2_pause", hist + C2[:1]), 0.8, False),
           (chat_screen("c2_typing2", hist + C2[:1], typing=True), 1.4, False),
           (chat_screen("c2_1", hist + C2[:2]), rd(C2[1][2]), True),
           (chat_screen("c2_2", hist + C2[:3], hl="81"), 2.6, True)]
    return one, two


def thumb(name, base, lines, y, size=210, extra=None):
    img = band(base, y - 40, y + len(lines) * int(size * 1.12) + 40, 120)
    if extra: extra(img)
    d = ImageDraw.Draw(img)
    centered(d, y, lines, ImageFont.truetype(IMPACT, size), 12)
    img.convert("RGB").save(HERE / name)


def thumbs():
    # A: Tims Schreckgesicht + „TEAMCHAT.“
    thumb("thumb_a.png", ImageEnhance.Color(frame(CLIP_A, 7.6)).enhance(1.25), [("FALSCHER", "white"), ("CHAT.", RED)], 1150, 230,
          extra=lambda im: badge(im, (330, 990)))
    # B: Berger über der Brille + „81 FOLIEN.“
    thumb("thumb_b.png", ImageEnhance.Color(frame("clipB.mp4", 9.4)).enhance(1.2), [("81", RED), ("FOLIEN.", "white")], 1120, 240)
    # C: Split Tim grinst / Tim erstarrt + „DIE CHEFIN LIEST MIT.“
    top = frame(CLIP_A, 2.2).crop((0, 200, W, H // 2 + 200)).resize((W, H // 2))
    bot = frame(CLIP_A, 7.6).crop((0, 150, W, H // 2 + 150)).resize((W, H // 2))
    split = Image.new("RGB", (W, H)); split.paste(top, (0, 0)); split.paste(bot, (0, H // 2))
    ImageDraw.Draw(split).rectangle((0, H // 2 - 6, W, H // 2 + 6), fill="black")
    thumb("thumb_c.png", split, [("DIE CHEFIN", "white"), ("LIEST MIT.", RED)], H // 2 - 230, 200)


if __name__ == "__main__":
    print(title_card()); chat_frames(); thumbs(); print("ok")


# ---------- Folie 81 (Stand 77f43bd: Schwenk auf die Folie statt Schlaftabletten-Witz) ----------
def slide81():
    """Spießige Firmenfolie, hochkant formatfüllend: KUCHENDIENST, Foto, Namen, große 81 in Napf-Rot. Alle Schrift aus dem Render."""
    room = Image.open(CAST / "orte" / "konferenzraum.png").convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
    img = ImageEnhance.Brightness(room).enhance(0.45).convert("RGBA"); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 50, 260, W - 50, 1660  # Bildschirm
    d.rectangle((x0 - 18, y0 - 18, x1 + 18, y1 + 18), fill=(18, 18, 20))
    d.rectangle((x0, y0, x1, y1), fill="white")
    # Kopfzeile im 2004-Look: Verlauf blau, WordArt-Titel
    for y in range(y0, y0 + 230):
        k = (y - y0) / 230
        d.line([(x0, y), (x1, y)], fill=(int(20 + 40 * k), int(60 + 70 * k), int(150 + 80 * k)))
    f = ImageFont.truetype(IMPACT, 150)
    tw = d.textlength("KUCHENDIENST", font=f)
    d.text(((W - tw) / 2 + 6, y0 + 36 + 6), "KUCHENDIENST", font=f, fill=(0, 0, 60))
    d.text(((W - tw) / 2, y0 + 36), "KUCHENDIENST", font=f, fill=YEL, stroke_width=5, stroke_fill=(140, 60, 0))
    sub = ImageFont.truetype(ARIAL, 54); t = "Ab sofort jede Woche!"
    d.text(((W - d.textlength(t, font=sub)) / 2, y0 + 262), t, font=sub, fill=(30, 50, 120))
    # Foto mit Rahmen und Schatten
    ph = Image.open(HERE / "folie81_bild.png").convert("RGB")
    ph = ph.crop((int(ph.width * 0.06), 0, int(ph.width * 0.94), ph.height))
    pw = x1 - x0 - 90; ph = ph.resize((pw, int(pw * ph.height / ph.width)), Image.LANCZOS)
    py = y0 + 360
    d.rectangle((x0 + 45 + 12, py + 12, x0 + 45 + pw + 12, py + ph.height + 12), fill=(170, 170, 170))
    img.paste(ph, (x0 + 45, py)); d = ImageDraw.Draw(img)
    d.rectangle((x0 + 45, py, x0 + 45 + pw, py + ph.height), outline=(30, 50, 120), width=6)
    # Clipart-Sterne (2004)
    import math
    for cx, cy, r in ((x0 + 70, y0 + 290, 34), (x1 - 70, y0 + 290, 34)):
        pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(math.pi / 2 + i * math.pi / 5), cy - (r if i % 2 == 0 else r * 0.45) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=YEL, outline=(140, 60, 0))
    cap = ImageFont.truetype(ARIAL, 66); t = "Herr Okafor & Jonas"
    cy = py + ph.height + 50
    d.text(((W - d.textlength(t, font=cap)) / 2, cy), t, font=cap, fill=(20, 20, 24))
    small = ImageFont.truetype(ARIALR, 40); t = "Danke für euer Engagement im Teamchat! 🎂"
    tl = tlen(d, t) if False else d.textlength(t[:-2], font=small) + 44
    xx = (W - tl) / 2; d.text((xx, cy + 100), t[:-2], font=small, fill=(90, 90, 100))
    d.text((xx + d.textlength(t[:-2], font=small) + 4, cy + 100), "🎂", font=ImageFont.truetype(EMOJI, 38), embedded_color=True)
    # Seitenzahl 81 groß in Napf-Rot
    big = ImageFont.truetype(IMPACT, 230)
    d.text((x1 - 40 - d.textlength("81", font=big), y1 - 270), "81", font=big, fill=RED, stroke_width=8, stroke_fill="black")
    d.text((x0 + 40, y1 - 70), "Quartalszahlen Q4 · Team Marketing", font=ImageFont.truetype(ARIALR, 30), fill=(140, 140, 150))
    p = HERE / "folie81.png"; img.convert("RGB").save(p); return p
