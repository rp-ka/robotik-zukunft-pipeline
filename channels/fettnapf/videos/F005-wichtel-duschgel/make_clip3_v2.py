"""F005 Clip 3 neu (RP 21.12.: Rückseite der Karte klar zeigen) -> clips/clip3_v2.mp4"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_clips as mc  # noqa: E402

p = mc.blocks[2].strip().replace("VOICES", "Voices: " + mc.voices)
p = re.sub(r"Action:.*?\n", "Action: Gabi holds the little card, looks at the front, then visibly turns it over in her hand (close-up of her hand flipping the card to its back side), squints at the back and reads it aloud, then bursts into loud laughter. Jonas on the sofa stops chewing mid-bite and stares at the card, frozen, cookie in hand.\n", p, count=1, flags=re.S)
p = re.sub(r'Gabi \(laughing, strong Kölsch sing-song\): ".*?"', 'Gabi (loud, surprised, strong Kölsch sing-song): "Moment ... hinten drauf steht ja noch wat!"\nGabi (reading aloud, then laughing): "Für Gabi, von Jonas. Weihnachten zwanzischdreiunzwanzisch!"', p)
p = re.sub(r"Jonas \(flat, monotone, ([a-z ]+), no dialect\)", r"Jonas (sleepy, spaced-out, slow, \1, no dialect)", p)
p = re.sub(r"Camera:.*?\n", "Camera: medium shot of Gabi, close-up insert of her hand turning the card over (back side, no readable letters), back to Gabi laughing, whip pan to Jonas frozen mid-chew.\n", p, count=1)
out = HERE / "clips" / "clip3_v2.mp4"
if out.exists(): sys.exit("clip3_v2.mp4 vorhanden")
if "--show" in sys.argv: print(p); sys.exit()
sys.exit(mc.mv.main(["--prompt", p, "--seconds", "10", "--aspect", "9:16", "--reference", *map(str, mc.refs(3)),
                     "--audio", *map(str, mc.AUDIO), "--out", str(out), "--costs", str(HERE / "costs.csv"), "--yes"]))
