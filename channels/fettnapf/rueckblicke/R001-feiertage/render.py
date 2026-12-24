"""R001 Render (16:9, 1920×1080, 30 fps): Clips aus F002, F006, F008, F010, dazwischen Sophies Folien (folien.py) mit ihrer Stimme.

    python render.py --clips <…/channels/fettnapf/videos> --voice voice --out render.mp4            # alles
    python render.py … --teil 0:6                                                                 # nur Abschnitte 0 bis 5 (Zwischenstände bleiben)
    python render.py … --mix                                                                      # Ton mischen und zusammenfügen

Untertitel satzweise ab dem gesprochenen Wort: Erzählung aus den ElevenLabs-Zeitstempeln, Clips aus den Zeiten der Shorts (Whisper).
"""
import argparse, json, pathlib, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import folien as F

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--clips", required=True); ap.add_argument("--voice", default="voice"); ap.add_argument("--out", default="render.mp4")
ap.add_argument("--tmp", default="render_tmp"); ap.add_argument("--neu", default="sophie_intro.mp4"); ap.add_argument("--teil"); ap.add_argument("--mix", action="store_true"); ap.add_argument("--plan", action="store_true")
A = ap.parse_args()
CL, VO, TMP = pathlib.Path(A.clips), pathlib.Path(A.voice), pathlib.Path(A.tmp); TMP.mkdir(exist_ok=True)
W, H, FPS, SR, RED = 1920, 1080, 30, 48000, "#E8412C"
find = lambda n: next(p for d in (HERE / "fonts", HERE) for p in [d / n] if p.exists())
F.FONT = str(find("PatrickHand.ttf")); BOLD = str(find("Arimo-Bold.ttf"))
FOLDER = {"F002": "F002-samstag-einladung", "F006": "F006-wg-joghurt", "F008": "F008-wg-generalprobe", "F010": "F010-silvester-kuss", "NEU": ""}
QUELLE = lambda fol, clip: pathlib.Path(A.neu) if fol == "NEU" else CL / FOLDER[fol] / "clips" / clip
ENC = ["-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "15360"]
VOR, NACH = 0.2, 0.4   # Luft vor und nach jedem Erzählblock
MITTE = 420            # linke Kante des quadratischen Clip-Fensters (1080×1080)


def run(cmd): subprocess.run([str(c) for c in cmd], check=True)


# ---------------------------------------------------------------- Stimme: Satz- und Wortzeiten
BL = {b["id"]: b for b in json.loads((HERE / "blocks.json").read_text(encoding="utf-8"))["blocks"]}


def pcm(path, ss=0, dur=None, af=""):
    c = ["ffmpeg", "-v", "error", "-ss", ss] + (["-t", dur] if dur else []) + ["-i", path, "-af", (af + "," if af else "") + f"aresample={SR}", "-f", "f32le", "-ac", "2", "-"]
    return np.frombuffer(subprocess.run([str(x) for x in c], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def ansatz(a, s, e):
    """Hörbarer Beginn eines Satzes: ElevenLabs rechnet die Sprechpause davor zum Satz. Endet kurz nach s eine Stille (ab 0,1 s), gilt ihr Ende."""
    n = SR // 100; o = max(0, int((s - .15) * 100)); w = np.abs(a[o * n:int(min(s + 1.5, e) * 100) * n]).max(1); w = w[:len(w) // n * n].reshape(-1, n).max(1)
    leise = w < .035 * np.abs(a).max(); i, best = 0, s
    while i < len(leise):
        if not leise[i]: i += 1; continue
        j = i
        while j < len(leise) and leise[j]: j += 1
        if j - i >= 10 and j < len(leise) and (o + i) / 100 <= max(s, best) + .15: best = max(best, (o + j) / 100)
        i = j
    return best


ATEM = {("n6", 4): .3}  # Atmer vor dem Satz, den ansatz() für Sprache hält (Block, Satz): Sekunden


class Voice:
    def __init__(self, bid):
        self.id, self.s = bid, BL[bid]["saetze"]
        al = json.loads((VO / f"{bid}.json").read_text(encoding="utf-8"))["alignment"]
        ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
        # nur Buchstaben und Ziffern vergleichen; Regie-Tags in eckigen Klammern überspringen
        keep, depth = [], 0
        for i, c in enumerate(ch):
            depth += c == "["
            if not depth and c.isalnum(): keep.append(i)
            depth -= c == "]"
        plain = "".join(ch[i] for i in keep).lower(); pos = 0; self.t = []
        self.keep, self.st, self.plain, self.off = keep, st, plain, []
        for sp, _ in self.s:
            n = re.sub(r"[\W_]", "", sp).lower(); k = plain.find(n, pos)
            assert k >= 0, (bid, sp)
            self.off.append(k); self.t.append((st[keep[k]], en[keep[k + len(n) - 1]])); pos = k + len(n)
        a = pcm(VO / f"{bid}.mp3"); self.t = [(ansatz(a, s, e) + ATEM.get((bid, i), 0), e) for i, (s, e) in enumerate(self.t)]; lead = max(0.0, self.t[0][0] - 0.08); end = min(len(a) / SR, self.t[-1][1] + 0.35)
        self.lead, self.dur = lead, end - lead; self.audio = a[int(lead * SR):int(end * SR)]
        n = int(.12 * SR); self.audio[-n:] *= np.linspace(1, 0, n)[:, None]

    def at(self, i, word=None):
        """Beginn von Satz i (oder eines Worts darin), Sekunden ab Blockanfang."""
        if word:
            n = re.sub(r"[\W_]", "", word).lower(); k = self.plain.index(n, self.off[i]); return max(self.st[self.keep[k]], self.t[i][0]) - self.lead
        return self.t[i][0] - self.lead

    def subs(self):
        o = []
        for i, (_, de) in enumerate(self.s):
            s, e = self.at(i), self.t[i][1] - self.lead + .25
            if i + 1 < len(self.s): e = min(max(e, s + .7), self.at(i + 1))
            o.append((s, e, de))
        return o


# ---------------------------------------------------------------- Schrift
def wrap(words, d, f, mw):
    L, cur = [], []
    for w in words:
        if cur and d.textlength(" ".join(cur + [w]), font=f) > mw: L.append(cur); cur = [w]
        else: cur.append(w)
    L.append(cur)
    if len(L) == 2 and len(L[1]) == 1 and len(L[0]) > 2: L[1].insert(0, L[0].pop())
    return [" ".join(x) for x in L]


def sub_png(t, mw=1700, size=54):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(BOLD, size)
    n = d.textlength(t, font=f); L = wrap(t.split(), d, f, mw if n <= mw else n * .58); y = 1040 - len(L) * 66
    for l in L: d.text((W / 2, y), l, font=f, fill="white", stroke_width=6, stroke_fill="black", anchor="ma"); y += 66
    return im


def tag_png(name, rest="", x=W / 2, y=850):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(BOLD, 48)
    t = f"  ·  {rest}" if rest else ""; w0, w1 = d.textlength(name, font=f), d.textlength(t, font=f); x -= (w0 + w1) / 2
    d.text((x, y), name, font=f, fill=RED, stroke_width=5, stroke_fill="white"); d.text((x + w0, y), t, font=f, fill="white", stroke_width=5, stroke_fill="black")
    return im


def box(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(BOLD, 40); w = d.textlength(t, font=f)
    d.rounded_rectangle((MITTE + 28, 28, MITTE + 28 + w + 36, 96), 14, fill=(0, 0, 0, 165)); d.text((MITTE + 46, 38), t, font=f, fill="white"); return im


def zaehler(n, t, gross=False, oben=820):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(BOLD, 66 if gross else 46); t = f"PROBE {n}: {t}"
    w = d.textlength(t, font=f); h = 108 if gross else 78; x, y = ((W - w) / 2 - 34, oben) if gross else (MITTE + 28, 28)
    d.rounded_rectangle((x, y, x + w + 68, y + h), 18, fill=RED, outline="white", width=5); d.text((x + 34, y + h / 2), t, font=f, fill="white", anchor="lm"); return im


def cam():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(BOLD, 38); g = ImageFont.truetype(BOLD, 76); a, b = MITTE + 26, MITTE + 1054
    for x, y, sx, sy in ((a, 26, 1, 1), (b, 26, -1, 1), (a, 1054, 1, -1), (b, 1054, -1, -1)):
        d.line((x, y, x + 50 * sx, y), fill="white", width=4); d.line((x, y, x, y + 50 * sy), fill="white", width=4)
    d.ellipse((a + 24, 74, a + 54, 104), fill=RED); d.text((a + 66, 68), "REC", font=f, fill="white"); d.text((b - 20, 68), "Kühlschrank-Cam", font=f, fill="white", anchor="ra")
    d.text((W / 2, 820), "03:12", font=g, fill=RED, stroke_width=5, stroke_fill="black", anchor="ma"); return im


def zettel():
    im = Image.new("RGBA", (300, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(F.FONT, 44)
    d.rectangle((6, 6, 292, 122), fill=(255, 228, 80, 250), outline=(120, 100, 0), width=2); d.text((24, 14), "Für heute", font=f, fill="#282828"); d.text((24, 62), "Nacht. S.", font=f, fill="#282828")
    im = im.rotate(-6, expand=True, resample=Image.BICUBIC); o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o.alpha_composite(im, (MITTE + 110, 620)); return o


# ---------------------------------------------------------------- Abschnitte
NIGHT = ",format=gray,format=yuv420p,colorchannelmixer=rr=0.55:gg=1.0:bb=0.6,eq=contrast=1.15:brightness=0.03,noise=alls=18:allf=t,vignette=PI/4"
TL, NOW = [], 0.0     # Abschnitte: dict(kind, start, dur, …)
SND, POPS, MUS = [], [], []  # (Start, Audio), Zeiten, (Start, Ende)


def add(**k):
    global NOW
    k["dur"] = round(k["dur"] * FPS) / FPS; k["start"] = NOW; NOW += k["dur"]; TL.append(k); return k


YS = {"F002clip1a": 40, "F002clip1b": 40, "F002clip2": 110, "F002clip3": 65, "F002clip4": 80, "F006clip1": 250, "F006clip2": 80, "F006clip3": 220, "F006clip4": 20,
      "F008clip1": 330, "F008clip2": "110+440*clip((t-1.55)/0.5,0,1)", "F008clip3": 25, "F008clip4": 85, "F010clip1": 180, "F010clip2_v2": 90, "F010clip3": 40, "F010clip4": 60}  # Oberkante des 720×720-Ausschnitts


def shot(fol, clip, ss, dur, crop=None, ov=(), extra="", ton=True, tempo=1.0):
    """Clip-Ausschnitt. crop=(x, y, w, h) im 720×1280-Bild, sonst quadratisch nach YS. ov=[(Bild, von, bis)] ab Abschnittsbeginn."""
    s = add(kind="clip", src=QUELLE(fol, clip), ss=ss, dur=dur, crop=crop, y=YS.get(fol + clip[:-4], 0), voll=fol == "NEU", ov=list(ov), extra=extra, tempo=tempo)
    if ton: s["ton"] = (fol, clip, ss)
    return s


def slide(dur, els, subs): return add(kind="folie", dur=dur, els=els, subs=subs)


def cues(v, t0, musik_bis=None):
    """Legt Stimme und Musik auf die Zeitachse; t0 = Beginn des Blocks (ohne Luft)."""
    SND.append((t0, "stimme", v.audio)); MUS.append((t0 - VOR, t0 + (v.at(*musik_bis) - .15 if musik_bis else v.dur)))


def ep(rows): return [(sub_png(t), s, e) for s, e, t in rows]


# 0 Einstieg
v = Voice("n0")
WIDE, TIM, JON = (0, 390, 720, 540), (228, 420, 480, 360), (0, 400, 440, 330)
shot("F008", "clip1.mp4", 0, 3.05, WIDE, ep([(.3, 2.9, "Sophie … ich bin in dich verknallt.")]))
# (Beginn, Ende) der beiden Sätze im neuen Clip laut Whisper, dazu die Schnittpunkte
N1, N2 = (0.0, 3.45), (4.5, 7.8)  # dazwischen bewegt sie den Mund ohne Ton
T1, T2, T3 = (0.44, 1.25), (1.3, 3.05), (4.6, 7.25)
shot("NEU", "sophie_intro.mp4", N1[0], N1[1] - N1[0], ov=ep([(T1[0], T1[1], "Schön, oder?"), (T2[0], T2[1] + .2, "Nur: Ich bin die Sophie.")]) + [(tag_png("Sophie", x=1500, y=60), T2[0], N1[1])])
t0 = NOW + VOR; cues(v, t0); S = v.subs()


def teil(a, b):
    """Dauer von Satz a bis Beginn Satz b und passende Untertitel, relativ zum Abschnitt."""
    s = NOW - t0; e = v.at(b) - .06 if b < len(S) else v.dur + NACH
    return e - s, [(sub_png(x[2]), max(0, x[0] - s), min(x[1], e) - s) for x in S[a:b]]


def stumm(i, fol, clip, ss, crop=None, ov=(), rest=9):
    """Stummer Schnitt unter Satz i; rest = Clipmaterial ab ss, sonst Zeitlupe."""
    d, o = teil(i, i + 1); shot(fol, clip, ss, d, crop, o + [(im, .05, d) for im in ov], ton=False, tempo=min(1, rest / d))


stumm(0, "F008", "clip1.mp4", 4.4, JON, [tag_png("Jonas", "Tims Mitbewohner", y=60)], 2.6)
stumm(1, "F008", "clip1.mp4", 0.2, TIM, [tag_png("Tim", y=60)], 6.5)
stumm(2, "F002", "clip2.mp4", 5.6, ov=[zaehler(1, "das Date", True)], rest=2.3)
stumm(3, "F008", "clip1.mp4", 0.4, WIDE, [zaehler(2, "das Geständnis", True)])
stumm(4, "F010", "clip1.mp4", 3.0, (0, 180, 380, 285), [zaehler(3, "der Kuss", True, 44)], 1.6)
stumm(5, "F008", "clip1.mp4", 4.9, JON, rest=2)
stumm(6, "F002", "clip3.mp4", 7.7, rest=2.2)
stumm(7, "F002", "clip4.mp4", 5.6, rest=2.3)
shot("NEU", "sophie_intro.mp4", N2[0], N2[1] - N2[0], ov=ep([(T3[0] - N2[0], T3[1] - N2[0] + .2, "Und die dritte Probe war die schlimmste.")]))


def folie(bid, els, musik_bis=None, extra=0.0):
    """els = [(Element, Satz, Wort, bis-Satz)]: erscheint zum Wort, verschwindet optional mit Beginn eines späteren Satzes."""
    v = Voice(bid); cues(v, NOW + VOR, musik_bis)
    E = []
    for name, i, *r in els:
        w = r[0] if r else None; bis = r[1] if len(r) > 1 else None
        E.append((name, 0 if i is None else VOR + v.at(i, w), None if bis is None else VOR + v.at(bis)))
        if i is not None: POPS.append(NOW + E[-1][1])
    slide(VOR + v.dur + NACH + extra, E, [(VOR + a, VOR + b, t) for a, b, t in v.subs()]); return v


# 1 Umzug
folie("n1", [("t1", None), ("kaffee", 0, "arbeit", 4), ("tim1", 1), ("nett", 2), ("laut", 3), ("ich1", 4), ("frage", 4, "ganznormale")], (4, "ganznormale"))
shot("F002", "clip1a.mp4", 0, 5.0, ov=[(tag_png("Sophie", "erzählt das hier"), .1, 2.2)] + ep([(0, 2.2, "Du, hast du Samstag Zeit?"), (2.38, 3.5, "Ich bräuchte dich."), (3.54, 5, "Zieh was Bequemes an.")]))
shot("F002", "clip1b.mp4", 2.25, 2.75, ov=ep([(0, 1.05, "Ganz ehrlich?"), (1.6, 2.75, "… Safe.")]))
shot("F002", "clip2.mp4", 2.9, 5.0, ov=[(box("Samstag, 10:00"), 0, 1.5), (zaehler(1, "das Date"), 1.5, 3.5)] + ep([(.26, 2.7, "Bequem heißt: Sie will's entspannt."), (2.88, 4.8, "Hemd geht immer, wa?")]))
shot("F002", "clip3.mp4", 1.0, 9.0, ov=[(tag_png("Jonas"), 5.2, 5.95)] + ep([(1.14, 2.0, "… Mei."), (2.1, 2.92, "Sind die Blumen …"), (2.94, 4.6, "… für die Umzugskisten?"), (6.0, 7.5, "… Digga."), (7.54, 8.9, "Im Hemd.")]))
shot("F002", "clip4.mp4", 2.9, 5.1, ov=[(box("Samstagabend"), 0, 1.5)] + ep([(.55, 2.66, "Nächsten Samstag hab ich übrigens frei."), (2.68, 4.3, "Ohne Kisten."), (4.45, 5.1, "… Safe.")]))
folie("n2", [("t2", None), ("helfer", 0), ("stumm", 0, None, 2), ("spiegel", 2, "tim", 3), ("kisten", 3, "vierunddreißig"), ("stapel", 3, "kistn"), ("hemd", 4), ("suess", 7, "süß")], (6, "mei"))

# 2 Joghurt
folie("n3", [("t2", None, None, 1), ("helfer", None, None, 1), ("kisten", None, None, 1), ("hemd", None, None, 1), ("suess", None, None, 1), ("tropf1", 0, "regnets"), ("tropf2", 0, "neuen", 1), ("tropf3", 0, "durchs", 1),
             ("t3", 1), ("durch", 1, "date"), ("tim3", 1, "sagtdertim"), ("blase3", 1, "ziehdoch"), ("jonas3", 2, "derjonas"), ("ich3", 3), ("kuehl", 3, "einkühl"), ("yog", 5, "jeden")])
shot("F006", "clip1.mp4", 0, 6.0, ov=[(box("16:00"), 0, 1.5)] + ep([(.7, 3.0, "Seit du hier wohnst, fehlt jeden Tag mein Joghurt."), (3.0, 5.4, "Mei, ich mag gar keinen Joghurt.")]))
shot("F006", "clip3.mp4", 0, 1.6, ov=[(box("Am nächsten Morgen"), 0, 1.6)] + ep([(0, 1.6, "Guck mal. Der Dieb.")]))
shot("F006", "clip2.mp4", 0, 5.0, extra=NIGHT, ov=[(cam(), 0, 5), (sub_png("Tim schläft. Zzz …"), 1, 5)])
shot("F006", "clip3.mp4", 1.6, 5.4, ov=ep([(2.6, 4.0, "Krass. Du hast den Deckel abgeleckt.")]))
shot("F006", "clip4.mp4", 0, 2.9, ov=[(box("Abends"), 0, 1.5), (zettel(), .6, 1.7)] + ep([(0, 2.6, "Vertrau mir.")]))
folie("n4", [("tropf1", None), ("kuehl4", None), ("auge", 0, "sofort"), ("schloss", 1, "schloss"), ("moment", 3)], (2, None))

# 3 Geständnis
folie("n5", [("t5", None), ("herz5", 1, None, 2), ("bar0", 2), ("geuebt", 4), ("perueck", 5)], (7, None))
shot("F008", "clip1.mp4", 0, 7.0, ov=[(box("Ein paar Tage später"), 0, 1.5), (zaehler(2, "das Geständnis"), 1.5, 3.5)] + ep([(.3, 2.9, "Sophie … ich bin in dich verknallt."), (3.4, 7, "Digga. Zum zweiten Mal heute.")]))
shot("F008", "clip2.mp4", 0, 4.0, ov=ep([(0, 1.3, "… Oh.")]))
shot("F008", "clip3.mp4", 0, 7.0, ov=ep([(.6, 3.0, "Jonas! Du übst doch mit mir!"), (4.3, 7, "Digga. Ich üb mit euch beiden.")]))
shot("F008", "clip4.mp4", 0, 3.6, ov=ep([(0, 2.3, "Ich bin auch in dich verknallt."), (2.45, 3.6, "Safe.")]))
folie("n6", [("t5", None), ("bar0", None, None, 0), ("bar1", 0), ("alsich", 2, None, 6), ("herz6", 4, "zusammen", 6), ("konf", 6), ("huete", 6, "silvester"), ("uhr", 8, "probedrei")], (3, None))

# 4 Silvester
shot("F010", "clip1.mp4", 0, 6.0, ov=[(box("Silvester, 22:45"), 0, 1.5), (zaehler(3, "der Kuss"), 1.5, 3.5)] + ep([(0, 3.1, "Mitternachtskuss-Training, Schatz. Licht aus, und ich find dich blind."), (3.2, 6, "Na gut. Licht aus.")]))
shot("F010", "clip2_v2.mp4", 0, 4.0, ov=ep([(0, 2.1, "Drei … zwei … eins …"), (2.6, 4, "Huch!")]))["af"] = "volume=2.2:enable='between(t,2.1,2.7)'"
shot("F010", "clip3.mp4", 0, 5.6, ov=[(tag_png("Tante Gabi"), .1, .68)] + ep([(.7, 3.4, "Schätzelein! Das Jahr hört gut auf!"), (3.9, 5.6, "… Tante Gabi.")]))
shot("F010", "clip4.mp4", 0, 3.2, extra=",crop=540:960:180:110,scale=720:1280", ov=ep([(0, 3.2, "Runde zwei, Schatz?")]))

# 5 Schluss: Liste, daneben Tims Grinsen, dann Endkarte
LISTE = [("t7", None), ("l0", 0), ("l1", 1), ("l2", 2), ("l3", 3, "nureine")]
folie("n7", LISTE, (3, None), extra=.3)
p = slide(1.7, [(n, 0, None) for n, *_ in LISTE], [(.15, 1.7, "… Safe.")]); p["foto"] = (CL / FOLDER["F008"] / "clips" / "clip4.mp4", 2.3)
SND.append((p["start"], "F008", ("clip4.mp4", 2.3, 1.7)))
folie("n8", [("t8", None, None, 2), ("komm", 1, None, 2), ("t9", 2), ("tuer", 2, "nächsten"), ("chef", 2, "chefin"), ("chefn", 2, "chefin"), ("ding", 2, "einziehen"), ("abo", 4)], (3, None), extra=3.0)
MUS.append((NOW - 3.2, NOW - .3))  # Musik unter der Endkarte
TOTAL = NOW


# ---------------------------------------------------------------- Bild
def clip_seg(k, out):
    src, tempo = k["src"], k["tempo"]; ins = ["-ss", k["ss"], "-i", src]; T = f"setpts=PTS/{tempo:.4f}," if tempo < .999 else ""
    if k["voll"]: z = f"{T}scale={W}:{H}:flags=lanczos"
    elif k["crop"]:
        x, y, w, h = k["crop"]; z = f"{T}crop={w}:{h}:{x}:{y},scale=1440:1080:flags=lanczos{k['extra']}"
    else: z = f"{T}null{k['extra']},crop=720:720:0:'{k['y']}',scale=1080:1080:flags=lanczos"
    fc = [f"[0:v]split[a][b];[a]{T}null{k['extra']},scale=96:170,crop=96:54,gblur=sigma=5,scale={W}:{H}:flags=bicubic,eq=brightness=-0.12:saturation=0.8[bg];[b]{z}[fg];[bg][fg]overlay=(W-w)/2:0,fps={FPS},tpad=stop_mode=clone:stop_duration=2,format=yuv420p,setsar=1[v0]"]
    for i, (im, a, b) in enumerate(k["ov"], 1):
        p = TMP / f"{out.stem}_{i}.png"; im.save(p); ins += ["-loop", "1", "-framerate", FPS, "-t", k["dur"] + .1, "-i", p]; fc.append(f"[v{i-1}][{i}:v]overlay=0:0:enable='gte(t,{a:.3f})*lt(t,{b:.3f})'[v{i}]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[v{len(k['ov'])}]", "-an", "-frames:v", round(k["dur"] * FPS), *ENC, out])


def folien_seg(k, out):
    p = subprocess.Popen([str(c) for c in ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-", *ENC, out]], stdin=subprocess.PIPE)
    subs = [(a, b, sub_png(t, 1780, 50)) for a, b, t in k["subs"]]; key = buf = None
    foto = None
    if "foto" in k:
        s, ss = k["foto"]; raw = subprocess.run([str(c) for c in ["ffmpeg", "-v", "error", "-ss", ss, "-t", k["dur"], "-i", s, "-vf", f"crop=430:573:290:400,scale=510:680,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]], capture_output=True, check=True).stdout
        foto = np.frombuffer(raw, np.uint8).reshape(-1, 680, 510, 3)
    for n in range(round(k["dur"] * FPS)):
        t = n / FPS; it = [(e, t - a) for e, a, b in k["els"] if t >= a and (b is None or t < b)]; it = [(e, (a if a < .17 and dict_start(k, e) > 0 else 9)) for e, a in it]
        su = next((i for i, (a, b, _) in enumerate(subs) if a <= t < b), None); nk = (tuple((e, round(a, 3)) for e, a in it), n // 7, su, n if foto is not None else 0)
        if nk != key:
            im = F.frame(it, n // 7)
            if foto is not None:
                im.paste("white", (1105, 215, 1655, 965)); im.paste(Image.fromarray(foto[min(n, len(foto) - 1)]), (1125, 235))
                ImageDraw.Draw(im).rectangle((1105, 215, 1655, 965), outline="#2b2b2b", width=5)
            if su is not None: im.paste(subs[su][2], (0, 0), subs[su][2])
            key, buf = nk, im.tobytes()
        p.stdin.write(buf)
    p.stdin.close(); assert p.wait() == 0


def dict_start(k, name): return next(a for e, a, _ in k["els"] if e == name)


# ---------------------------------------------------------------- Ton
def musik(n):
    """Eigenes kleines Zupf-Thema (Karplus-Strong), C-Dur, 104 bpm. Kein fremdes Material."""
    r = np.random.default_rng(4); out = np.zeros(n + SR * 2, np.float32); beat = 60 / 104
    cache = {}
    def pluck(m, d=.9, damp=.992):
        if (m, d) not in cache:
            P = int(SR / (440 * 2 ** ((m - 69) / 12))); L = int(d * SR); b = r.uniform(-1, 1, P); b = (b + np.roll(b, 1) + np.roll(b, 2)) / 3; y = np.empty(L); 
            for i in range(0, L, P):
                y[i:i + P] = b[:min(P, L - i)]; b = damp * .5 * (b + np.roll(b, 1))
            cache[(m, d)] = (y * np.exp(-np.arange(L) / SR * 3.5)).astype(np.float32)
        return cache[(m, d)]
    CH = [(48, (64, 67, 72)), (45, (64, 69, 72)), (41, (65, 69, 72)), (43, (62, 67, 71))]; MEL = [76, None, 79, 76, None, 74, 72, None, 72, None, 76, 72, None, 69, 72, None, 77, None, 76, 74, None, 72, 69, None, 74, None, 71, 74, None, 79, 74, None]
    t = 0; i = 0
    while t * beat / 2 * SR < n:
        p = int(t * beat / 2 * SR); c = CH[(t // 8) % 4]; k = t % 8
        def put(y, g):
            out[p:p + len(y)] += y[:len(out) - p] * g
        if k in (0, 4): put(pluck(c[0] + (7 if k == 4 else 0), 1.2), .9)
        if k in (2, 6): [put(pluck(m, .35), .35) for m in c[1]]
        m = MEL[t % 32]
        if m and (t // 32) % 2 == 0: put(pluck(m, .8), .5)
        t += 1
    return out[:n]


def rms_db(a):
    m = np.abs(a).max(1); g = a[np.convolve(m, np.ones(480) / 480, "same") > .02 * max(m.max(), 1e-6)]
    return 20 * np.log10(np.sqrt((g ** 2).mean()) + 1e-9)


def mix(out):
    N = int(TOTAL * SR) + SR; X = np.zeros((N, 2), np.float32)
    def put(t, a, g=1.0):
        p = int(t * SR); a = a[:N - p]; X[p:p + len(a)] += a * g
    def fade(a, ms=12):
        n = int(ms / 1000 * SR); a[:n] *= np.linspace(0, 1, n)[:, None]; a[-n:] *= np.linspace(1, 0, n)[:, None]; return a
    COMP = "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2dB"
    G = {}
    for f in FOLDER:  # ein Pegel je Folge, damit Übergänge innerhalb gleich bleiben
        al = [pcm(k["src"], k["ss"], k["dur"], (k.get("af", "") + "," if k.get("af") else "") + COMP) for k in TL if k.get("ton", ("",))[0] == f]
        G[f] = 10 ** ((-19 - rms_db(np.concatenate(al))) / 20)
    for k in TL:
        if k.get("ton"): put(k["start"], fade(pcm(k["src"], k["ss"], k["dur"], (k.get("af", "") + "," if k.get("af") else "") + COMP)), G[k["ton"][0]])
    for t, who, a in SND:
        if who == "stimme": put(t, a * 10 ** ((-19 - rms_db(a)) / 20))
        else: put(t, fade(pcm(CL / FOLDER[who] / "clips" / a[0], a[1], a[2], COMP)), G[who])
    env = np.zeros(N, np.float32)
    for a, b in MUS: env[int(max(a, 0) * SR):int(b * SR)] = 1
    k = int(.25 * SR); cs = np.cumsum(np.concatenate([np.zeros(k), env])); env = ((cs[k:] - cs[:-k]) / k).astype(np.float32)
    m = musik(N); m *= 10 ** (-37 / 20) / np.sqrt((m ** 2).mean()); X += (m * env)[:, None]
    tt = np.arange(int(.2 * SR)) / SR; pop = (.5 * np.sin(2 * np.pi * (300 + 2200 * tt) * tt) * np.exp(-24 * tt)).astype(np.float32)[:, None].repeat(2, 1)
    for t in POPS: put(t, pop, .13)
    raw = TMP / "ton.f32"; X[:int(TOTAL * SR)].tofile(raw)
    lst = TMP / "liste.txt"; lst.write_text("".join(f"file 's{i:02d}.mp4'\n" for i in range(len(TL))))
    af = lambda g: f"alimiter=limit=0.7:level=false,volume={g:.2f}dB,alimiter=limit=0.84:level=false"
    base = ["-f", "f32le", "-ar", SR, "-ac", 2, "-i", raw]; g = 0.0
    for _ in range(3):
        r = subprocess.run([str(c) for c in ["ffmpeg", "-hide_banner", *base, "-af", af(g) + ",ebur128", "-f", "null", "-"]], capture_output=True, text=True).stderr; l = float(r.rsplit("I:", 1)[1].split("LUFS")[0]); g += -14 - l
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", lst, *base, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af(g), "-c:a", "aac", "-b:a", "192k", "-ar", SR, "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out])
    print("Fertig:", out, f"{TOTAL:.1f} s, zuletzt {l:.1f} LUFS")


if A.plan:
    for i, k in enumerate(TL): print(i, f"{k['start']:.2f}", f"{k['dur']:.2f}", k["kind"], k.get("src", pathlib.Path("")).name)
    print(f"Gesamt {TOTAL:.1f} s"); raise SystemExit
a, b = (int(x or d) for x, d in zip((A.teil or "0:").split(":"), (0, len(TL)))) if not (A.mix and not A.teil) else (0, 0)
for i in range(a, min(b, len(TL))):
    (clip_seg if TL[i]["kind"] == "clip" else folien_seg)(TL[i], TMP / f"s{i:02d}.mp4"); print("Abschnitt", i, flush=True)
if A.mix or not A.teil: mix(A.out)
