"""G001: Clips aus muse.md nach clips/clipN.mp4, der Reihe nach (Clip 2 und 3 brauchen das letzte Bild davor).
    python channels/fettnapf/videos/G001-legion-ampel/make_clips.py 1 [--show]
"""
import pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

blocks = re.findall(r"```text\n(.*?)```", (HERE / "muse.md").read_text(encoding="utf-8"), re.S)
SECS = {1: 9, 2: 6, 3: 9}
FIG = [CAST / "gaeste/junge.png", CAST / "gaeste/zenturio.png", CAST / "orte/kreuzung_morgen.png"]
NAPF = CAST / "napf/napf.png"
JUNGE, ZENTURIO = CAST / "gaeste/junge_voice.mp3", CAST / "gaeste/zenturio_voice.mp3"


def last_frame(n):
    src, dst = OUT / f"clip{n}.mp4", OUT / f"clip{n}_last.png"
    if not src.exists():
        sys.exit(f"{src.name} fehlt")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.15", "-i", str(src), "-frames:v", "1",
                    "-update", "1", str(dst)], check=True)
    return dst


if __name__ == "__main__":
    n = int(sys.argv[1]); out = OUT / f"clip{n}.mp4"
    if out.exists():
        sys.exit(f"{out.name} vorhanden")
    show = "--show" in sys.argv
    last = [] if n == 1 else [OUT / f"clip{n-1}_last.png" if show else last_frame(n - 1)]
    refs = {1: FIG + [NAPF], 2: FIG + last, 3: FIG + [NAPF] + last}[n]
    audio = [ZENTURIO] if n == 3 else [JUNGE, ZENTURIO]
    p = blocks[n - 1].strip()
    if show:
        print(p, [x.name for x in refs + audio], sep="\n"); sys.exit()
    fehlt = [str(x) for x in refs + audio if not x.exists()]
    if fehlt:
        sys.exit(f"Fehlt: {fehlt}")
    sys.exit(mv.main(["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, refs),
                      "--audio", *map(str, audio), "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
