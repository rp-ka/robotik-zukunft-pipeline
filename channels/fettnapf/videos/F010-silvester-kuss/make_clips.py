"""F010: Clips 1 bis 4 aus muse.md (Stand 3f34720), Prompts wörtlich, Referenzen wie im Drehbuch.
    python channels/fettnapf/videos/F010-silvester-kuss/make_clips.py 1 [--show]
    python channels/fettnapf/videos/F010-silvester-kuss/make_clips.py 2v2   # Neudreh Clip 2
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
SECS = {"1": 6, "2": 5, "3": 6, "4": 4}
FIG = {c: [CAST / c / "master.png", CAST / c / "sheet.png"] for c in ("tim", "sophie", "gabi")}
ECKE = CAST / "orte" / "gabi_silvester_flurtuer.png"; NAPF = CAST / "napf" / "napf.png"
V = {"tim": CAST / "tim/voice.wav", "sophie": CAST / "sophie/voice_ref.mp3", "gabi": CAST / "gabi/voice_ref.mp3"}
JOBS = {  # Referenzbilder, Stimmen (Reihenfolge = @Image/@Audio-Nummern im Drehbuch)
    "1": (FIG["tim"] + FIG["sophie"] + [ECKE, NAPF], ["tim", "sophie"]),
    "2": (FIG["tim"] + FIG["gabi"] + [ECKE], ["tim", "gabi"]),
    "3": (FIG["gabi"] + FIG["tim"] + [ECKE], ["gabi", "tim"]),
    "4": (FIG["sophie"] + [ECKE], ["sophie"]),
}
NAMES = {"tim": "Tim's", "sophie": "Sophie's", "gabi": "Tante Gabi's"}

if __name__ == "__main__" and sys.argv[1] != "2v2":
    n = sys.argv[1]; out = OUT / f"clip{n}.mp4"
    if out.exists(): sys.exit(f"{out.name} vorhanden")
    imgs, voices = JOBS[n]
    p = blocks[n].strip().replace("VOICES", "Voices: " + " ".join(f"@Audio{i} is {NAMES[v]} voice." for i, v in enumerate(voices, 1)))
    if "--show" in sys.argv:
        print(p); print([str(x.relative_to(ROOT)) for x in imgs], voices); sys.exit()
    args = ["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, imgs)]
    if voices: args += ["--audio", *[str(V[v]) for v in voices]]
    sys.exit(mv.main(args + ["--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))


# Neudreh Clip 2 (22.12.2026): Im ersten Dreh trafen sich die Münder im Profil, und Gabis „Huch!“ fehlte.
# 4 s statt 5 s, damit alles inklusive Neudreh in der Grenze von 25 s bleibt. Zusatzsätze nur zur Klarstellung.
V2_ADD = ("\nIMPORTANT: Tante Gabi faces the camera; when Tim leans in she turns her head toward the camera, so Tim's lips land clearly on the side of her left cheek near her ear, "
          "far away from her mouth. Their mouths never touch. Right after the kiss Gabi laughs loudly and clearly says \"Huch!\".")


def clip2_v2():
    out = OUT / "clip2_v2.mp4"
    if out.exists(): sys.exit(f"{out.name} vorhanden")
    imgs, voices = JOBS["2"]
    p = blocks["2"].strip().replace("Beat 1 (first 2 seconds)", "Beat 1 (first 1.5 seconds)").replace("Beat 2 (seconds 2 to 5)", "Beat 2 (seconds 1.5 to 4)")
    p = p.replace("VOICES", "Voices: " + " ".join(f"@Audio{i} is {NAMES[v]} voice." for i, v in enumerate(voices, 1))) + V2_ADD
    sys.exit(mv.main(["--prompt", p, "--seconds", "4", "--aspect", "9:16", "--reference", *map(str, imgs), "--audio", *[str(V[v]) for v in voices],
                      "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))


if __name__ == "__main__" and sys.argv[1] == "2v2":
    clip2_v2()
