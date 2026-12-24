"""G003: Clips aus muse.md nach clips/clipN.mp4, der Reihe nach (Clip 2 und 3 brauchen das letzte Bild davor).
    python channels/fettnapf/videos/G003-trex-parkplatz/make_clips.py 1 [--show]
"""
import pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

blocks = re.findall(r"```text\n(.*?)```", (HERE / "muse.md").read_text(encoding="utf-8"), re.S)
SECS = {1: 7, 2: 6, 3: 10}
FIG = [CAST / x for x in ("berger/master.png", "berger/sheet.png", "berger/uniform.png", "gaeste/trex.png", "orte/parkplatz.png", "napf/napf.png")]
BERGER = CAST / "berger/el_v3_schwaebisch.mp3"


def last_frame(n):
    """Letztes verwendetes Bild von Clip n. Wird das Ende geschnitten, clipN_last.png vorher von Hand aus dem Schnittpunkt ziehen."""
    src, dst = OUT / f"clip{n}.mp4", OUT / f"clip{n}_last.png"
    if dst.exists():
        return dst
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
    refs, audio = FIG + last, [BERGER]
    p = blocks[n - 1].strip().replace("VOICES", "Voices: @Audio1 is Dr. Berger's voice.")
    if show:
        print(p, [x.name for x in refs + audio], sep="\n"); sys.exit()
    fehlt = [str(x) for x in refs + audio if not x.exists()]
    if fehlt:
        sys.exit(f"Fehlt: {fehlt}")
    sys.exit(mv.main(["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, refs),
                      "--audio", *map(str, audio), "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
