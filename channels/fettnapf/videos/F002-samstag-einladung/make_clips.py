"""F002: Clips aus muse.md (Stand a08c54a). 1a = Sophie-Testclip mit Splice („an“), neu: 1b, 2, 3, 4, 4b.
    python channels/fettnapf/videos/F002-samstag-einladung/make_clips.py 2 [--show]
"""
import pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

text = (HERE / "muse.md").read_text(encoding="utf-8")
blocks = dict(zip(["1alt", "2", "3", "4", "4b"], re.findall(r"```text\n(.*?)```", text, re.S)))
voices = re.search(r"Sprechweise \(in jeden Prompt\): (.*)", text).group(1).strip()
voices += " @Audio1 is Tim's voice, @Audio2 is Sophie's voice, @Audio3 is Jonas's voice."
head = "Vertical 9:16 photorealistic sitcom scene, bright office daylight, handheld camera feel.\nTim is exactly the man from @Image1 and @Image2 (platinum-bleached buzzcut, teal windbreaker over a plain white t-shirt, small silver hoop in his left ear, gap between his front teeth).\n"
b1 = re.search(r"Clip 1b \(5 Sek\.\): (.*)", text).group(1).replace("@Image5", "@Image3")
blocks["1b"] = head + b1.replace("Tim (strong", "Dialogue:\nTim (strong").replace("Close-up", "VOICES\nCamera: close-up")
SECS = {"1b": 5, "2": 8, "3": 10, "4": 8, "4b": 4}  # Muse-Minimum 4 s
FIG = {c: [CAST / c / "master.png", CAST / c / "sheet.png"] for c in ("tim", "sophie", "jonas")}
O = CAST / "orte"; NAPF = CAST / "napf" / "napf.png"
AUDIO = [CAST / "tim/voice.wav", CAST / "sophie/voice_ref.mp3", CAST / "jonas/voice_ref.mp3"]


def last_frame(n):
    dst = OUT / f"clip{n}_last.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.15", "-i", str(OUT / f"clip{n}.mp4"), "-frames:v", "1", "-update", "1", str(dst)], check=True)
    return dst


def refs(n):
    if n == "1b": return FIG["tim"] + [O / "buero_kaffeekueche.png"]
    if n == "2": return FIG["tim"] + [O / "tims_flur_spiegel.png"]
    if n == "3": return FIG["sophie"] + FIG["jonas"] + [O / "treppenhaus_umzug.png", NAPF]
    if n == "4": return FIG["sophie"] + FIG["tim"] + [O / "treppenhaus_umzug.png", last_frame(3)]
    return FIG["jonas"] + [O / "treppenhaus_umzug.png", last_frame(4)]


if __name__ == "__main__":
    n = sys.argv[1]; out = OUT / f"clip{n}.mp4"
    if out.exists(): sys.exit(f"{out.name} vorhanden")
    p = blocks[n].strip().replace("VOICES", "Voices: " + voices)
    if "--show" in sys.argv:
        print(p); print([str(x.relative_to(ROOT)) for x in refs(n)] if n not in ("4", "4b") else "(Referenz: letztes Bild des vorigen Clips)"); sys.exit()
    sys.exit(mv.main(["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, refs(n)),
                      "--audio", *map(str, AUDIO), "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
