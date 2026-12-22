"""F005: Clips aus muse.md nach clips/clipN.mp4 (Reihenfolge 1 bis 4, Clip 2/4 hängen am letzten Bild von 1/3).
    python channels/fettnapf/videos/F005-wichtel-duschgel/make_clips.py 1 [--show]
"""
import pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

text = (HERE / "muse.md").read_text(encoding="utf-8")
blocks = re.findall(r"```text\n(.*?)```", text, re.S)
voices = re.search(r"Sprechweise \(in jeden Prompt\): (.*)", text).group(1).strip()
# RP 21.12.: Jonas klingt verpeilt, leicht bekifft (statt nur flach)
JONAS = "sleepy, spaced-out and slightly stoned, slow and drawn-out, mumbling, long pauses, chewing, no dialect"
voices = voices.replace("standard German without any dialect, monosyllabic and flat, chewing while he talks",
                        "standard German without any dialect, " + JONAS)
voices += " @Audio1 is Tim's voice, @Audio2 is Tante Gabi's voice, @Audio3 is Jonas's voice."
SECS = {1: 10, 2: 10, 3: 10, 4: 8}
FIG = {c: [CAST / c / "master.png", CAST / c / "sheet.png"] for c in ("tim", "gabi", "jonas")}
AUDIO = [CAST / "tim/voice.wav", CAST / "gabi/voice_ref.mp3", CAST / "jonas/voice_ref.mp3"]
ROOM, GIFT, NAPF = CAST / "orte/wohnzimmer_weihnachten.png", CAST / "requisiten/duschgel_winterzauber.png", CAST / "napf/napf.png"


def last_frame(n):
    src, dst = OUT / f"clip{n}.mp4", OUT / f"clip{n}_last.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.15", "-i", str(src), "-frames:v", "1",
                    "-update", "1", str(dst)], check=True)
    return dst


def refs(n):
    if n == 1: return FIG["jonas"] + FIG["tim"] + [ROOM, GIFT]
    if n == 2: return FIG["gabi"] + FIG["tim"] + [ROOM, last_frame(1)]
    if n == 3: return FIG["gabi"] + FIG["jonas"] + [ROOM, NAPF]
    return FIG["gabi"] + FIG["tim"] + [ROOM, last_frame(3)]


if __name__ == "__main__":
    n = int(sys.argv[1]); out = OUT / f"clip{n}.mp4"
    if out.exists():
        sys.exit(f"{out.name} vorhanden")
    p = blocks[n - 1].strip().replace("VOICES", "Voices: " + voices)
    p = re.sub(r"Jonas \(flat, monotone, ([a-z ]+), no dialect\)", r"Jonas (sleepy, spaced-out, slow, \1, no dialect)", p)
    r = refs(n)
    if "--show" in sys.argv:
        print(p); print([str(x.relative_to(ROOT)) for x in r]); sys.exit()
    sys.exit(mv.main(["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, r),
                      "--audio", *map(str, AUDIO), "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
