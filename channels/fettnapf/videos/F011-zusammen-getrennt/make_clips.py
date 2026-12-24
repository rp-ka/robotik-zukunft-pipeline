"""F011: Takes 1 und 2 aus muse.md (Fassung 18ebd0e72552), Prompts wörtlich, Referenzen wie im Drehbuch.
    python channels/fettnapf/videos/F011-zusammen-getrennt/make_clips.py 1 [--show]
"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

text = (HERE / "muse.md").read_text(encoding="utf-8")
blocks = dict(zip(["1", "2"], re.findall(r"```text\n(.*?)```", text, re.S)))
SECS = {"1": 11, "2": 8}
FIG = {c: [CAST / c / "master.png", CAST / c / "sheet.png"] for c in ("tim", "sophie")}
REST = CAST / "orte" / "restaurant.png"; NAPF = CAST / "napf" / "napf.png"
V = {"tim": CAST / "tim/voice.wav", "sophie": CAST / "sophie/voice_ref.mp3"}
JOBS = {  # Referenzbilder, Stimmen (Reihenfolge = @Image/@Audio-Nummern im Drehbuch)
    "1": (FIG["tim"] + FIG["sophie"] + [REST, NAPF], ["tim", "sophie"]),
    "2": (FIG["tim"] + FIG["sophie"] + [REST, NAPF], ["tim"]),
}
NAMES = {"tim": "Tim's", "sophie": "Sophie's"}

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
