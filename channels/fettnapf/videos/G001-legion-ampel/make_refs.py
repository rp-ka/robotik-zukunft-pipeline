"""G001: Referenzbilder Junge, Zenturio, Kreuzung (Muse Image 2, je 0,01 $). Vorhandene werden übersprungen.
    python channels/fettnapf/videos/G001-legion-ampel/make_refs.py [junge|zenturio|kreuzung_morgen ...]
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
P = "Photorealistic, natural soft morning light, no text, no letters, no logos, no emblems, no watermark, vertical 9:16. "
BILDER = {
    "gaeste/junge": P + "Full-body studio photo on a plain light grey background of one fictional schoolboy, about seven years old, messy light brown hair, curious calm face, closed yellow rain jacket, dark blue trousers, plain sneakers, a very large plain red school satchel on his back whose straps are clearly visible. Standing upright, arms relaxed, fully clothed, whole body visible.",
    "gaeste/zenturio": P + "Full-body studio photo on a plain light grey background of one fictional Roman centurion, about fifty, weathered face, grey stubble, stern look, polished iron helmet with a transverse red crest, plain polished armour without eagles or symbols, red cloak, leather sandals, empty hands hanging down at his sides. Whole body visible.",
    "orte/kreuzung_morgen": P + "An empty German city street in the early morning, seen from the middle of the road toward the kerb: zebra-free pedestrian crossing with wet asphalt, wide sidewalk behind it with plain old apartment buildings. In the right third of the picture, with free space to the right of it, stands exactly one traffic light pole with a glowing red pedestrian signal turned toward the camera and one small yellow push-button box about one metre above the ground. No cars, no people, no street signs. Free space on the sidewalk to the left of the pole for a large group.",
}
for name, prompt in BILDER.items():
    out = fc.CAST / f"{name}.png"
    if sys.argv[1:] and out.stem not in sys.argv[1:]:
        continue
    if out.exists():
        print("vorhanden", out.name); continue
    r = fc.call("meta/muse-image-2", {"prompt": prompt, "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    fc.save(r["images"][0]["url"], out); fc.log_cost(f"G001 {out.stem}", 1)
