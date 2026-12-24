"""F007: Clips 1 bis 4 aus muse.md (Stand 97f81ac), Prompts wörtlich, Referenzen wie im Drehbuch.
    python channels/fettnapf/videos/F007-wg-casting/make_clips.py 1 [--show]
"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

text = (HERE / "muse.md").read_text(encoding="utf-8")
blocks = dict(zip(["1", "2", "3", "4"], re.findall(r"```text\n(.*?)```", text, re.S)))
SECS = {"1": 7, "2": 4, "3": 6, "4": 5}
FIG = {c: [CAST / c / "master.png", CAST / c / "sheet.png"] for c in ("tim", "sophie", "berger")}
WZ = CAST / "orte" / "wg_wohnzimmer.png"; NAPF = CAST / "napf" / "napf.png"; R = CAST / "requisiten"
KLEMM, KEYS, SCHILD = R / "klemmbrett.png", R / "schluesselbund.png", R / "schild_wg_casting.png"
V = {"tim": CAST / "tim/voice.wav", "sophie": CAST / "sophie/voice_ref.mp3", "berger": CAST / "berger/el_v3_schwaebisch.mp3"}
JOBS = {  # Referenzbilder, Stimmen (Reihenfolge = @Image/@Audio-Nummern im Drehbuch)
    "1": (FIG["tim"] + FIG["berger"] + [WZ, NAPF, KLEMM, SCHILD], ["tim", "berger"]),
    "2": (FIG["sophie"] + FIG["tim"] + [WZ, KLEMM, SCHILD], ["sophie", "tim"]),
    "3": (FIG["berger"] + [WZ, KEYS], ["berger"]),
    "4": (FIG["tim"] + FIG["berger"] + [WZ, KLEMM, KEYS, SCHILD], ["tim", "berger"]),
}
NAMES = {"tim": "Tim's", "sophie": "Sophie's", "berger": "Dr. Berger's"}

if __name__ == "__main__":
    n = sys.argv[1]; out = OUT / f"clip{n}.mp4"
    if out.exists(): sys.exit(f"{out.name} vorhanden")
    imgs, voices = JOBS[n]
    p = blocks[n].strip().replace("VOICES", "Voices: " + " ".join(f"@Audio{i} is {NAMES[v]} voice." for i, v in enumerate(voices, 1)))
    if "--show" in sys.argv:
        print(p); print([str(x.relative_to(ROOT)) for x in imgs], voices); sys.exit()
    args = ["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, imgs)]
    if voices: args += ["--audio", *[str(V[v]) for v in voices]]
    sys.exit(mv.main(args + ["--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
