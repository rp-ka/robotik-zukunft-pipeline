"""F004: Clips aus muse.md nach clips/clipA.mp4 und clipB.mp4.
    python channels/fettnapf/videos/F004-falscher-chat/make_clips.py A [--show] [--out NAME]
"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAST = ROOT / "channels" / "fettnapf" / "cast"
OUT = HERE / "clips"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import muse_video as mv  # noqa: E402

text = (HERE / "muse.md").read_text(encoding="utf-8")
blocks = dict(zip(["A", "FOTO", "B1", "B2"], re.findall(r"```text\n(.*?)```", text, re.S)))  # Stand 77f43bd: Clip B ersetzt durch B1/B2
voices = re.search(r"Sprechweise \(in jeden Prompt\): (.*)", text).group(1).strip()
voices += " @Audio1 is Tim's voice, @Audio2 is Jonas's voice, @Audio3 is Dr. Berger's voice."
SECS = {"A": 8, "B1": 6, "B2": 4}  # B1 wurde versehentlich mit 4 s gedreht (clipB1_4s.mp4) und reicht
FIG = {c: [CAST / c / "master.png", CAST / c / "sheet.png"] for c in ("tim", "jonas", "berger")}
AUDIO = [CAST / "tim/voice.wav", CAST / "jonas/voice_ref.mp3", CAST / "berger/el_v3_schwaebisch.mp3"]
REFS = {"A": FIG["jonas"] + FIG["tim"] + [CAST / "orte/grossraumbuero.png", CAST / "napf/napf.png"],
        "B1": FIG["berger"] + [CAST / "orte/konferenzraum.png"],
        "B2": FIG["jonas"] + FIG["berger"] + [CAST / "orte/konferenzraum.png"]}

if __name__ == "__main__":
    n = sys.argv[1]
    name = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else f"clip{n}"
    out = OUT / f"{name}.mp4"
    if out.exists():
        sys.exit(f"{out.name} vorhanden")
    p = blocks[n].strip().replace("VOICES", "Voices: " + voices)
    if n == "A" and name != "clipA":
        # Nachdreh: "DAS" stark betont (RP 21.12.2026), Lautschrift gedehnt, Pause davor und danach
        p = p.replace('Jonas (sleepy, drawn-out, chewing, no dialect, then a short pause and a strong, loud, slow emphasis on the word "DAS"): "... Tim. ... Digga. ... DAS is der Teamchat."',
                      'Jonas (sleepy, drawn-out, chewing, no dialect; after "Digga" he stops chewing, leans in and SHOUTS the single word "DAAAS" much louder, slower and longer than everything else, eyes wide, then whispers the rest): "... Tim. ... Digga. ... DAAAS! ... is der Teamchat."')
        assert "DAAAS" in p
    if "--show" in sys.argv:
        print(p); print([str(x.relative_to(ROOT)) for x in REFS[n]]); sys.exit()
    sys.exit(mv.main(["--prompt", p, "--seconds", str(SECS[n]), "--aspect", "9:16", "--reference", *map(str, REFS[n]),
                      "--audio", *map(str, AUDIO), "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
