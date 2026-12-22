"""F001 v2 (Dialekt): Clips aus muse_v2.md nach clips/v2/clipN.mp4.
    python channels/fettnapf/videos/F001-zug-telefonat/make_clips_v2.py 1 [--show]
"""
import pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips" / "v2"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

text = (HERE / "muse_v2.md").read_text(encoding="utf-8")
blocks = re.findall(r"```text\n(.*?)```", text, re.S)
voices = re.search(r"Sprechweise \(in jeden Prompt\): (.*)", text).group(1).strip()
SECS = {1: 12, 2: 10, 3: 10, 4: 8}
FIG = [CAST / "tim/master.png", CAST / "tim/sheet.png", CAST / "berger/master.png", CAST / "berger/sheet.png"]
AUDIO = [CAST / "tim/voice.wav", CAST / "berger/el_v3_schwaebisch.mp3"]
TRAIN, OFFICE, NAPF = CAST / "orte/zugabteil.png", CAST / "orte/konferenzraum.png", CAST / "napf/napf.png"


def last_frame(n):
    src, dst = OUT / f"clip{n}.mp4", OUT / f"clip{n}_last.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.15", "-i", str(src), "-frames:v", "1",
                    "-update", "1", str(dst)], check=True)
    return dst


def refs(n):
    return FIG + {1: [TRAIN], 2: [TRAIN, last_frame(1)] if n == 2 else [], 3: [OFFICE, NAPF],
                  4: [OFFICE, last_frame(3)] if n == 4 else []}[n]


if __name__ == "__main__":
    n = int(sys.argv[1]); out = OUT / f"clip{n}.mp4"
    if out.exists():
        sys.exit(f"{out.name} vorhanden")
    p = blocks[n - 1].strip().replace("VOICES", "Voices: " + voices)
    r = refs(n)
    if "--show" in sys.argv:
        print(p); print([str(x.relative_to(ROOT)) for x in r]); sys.exit()
    sys.exit(mv.main(["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, r),
                      "--audio", *map(str, AUDIO), "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
