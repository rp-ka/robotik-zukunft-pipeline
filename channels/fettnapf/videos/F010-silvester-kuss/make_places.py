"""F010: Gabis Wohnzimmer zu Silvester (auch für den Wochenrückblick) und die Ecke an der Flurtür (Muse Image 2, je 0,01 $).
    python channels/fettnapf/videos/F010-silvester-kuss/make_places.py
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST
P = "Photorealistic, no people, no text, no letters, no logos, no watermark, vertical 9:16. "
BASE = [C / "orte" / "wohnzimmer_weihnachten.png", C / "napf" / "napf.png"]
JOBS = {
    C / "orte" / "gabi_silvester.png": (P + "The same German living room as in the first reference image (same furniture, wallpaper and window), now decorated for a New Year's Eve party instead of Christmas, no Christmas tree: colourful paper streamers and gold garlands, a buffet table with potato salad and a cheese hedgehog, a small projector on the coffee table pointing at a white projection screen on the wall, a window to the street at night. Warm party lighting. The small red enamel pet bowl from the second reference image stands on the buffet, filled with crisps.", BASE),
    C / "orte" / "gabi_silvester_flurtuer.png": (P + "A corner of the same German living room as in the first reference image, decorated for a New Year's Eve party with paper streamers and gold garlands, warm party lighting: on the right a closed white interior door to a brightly lit hallway, a light switch on the wall directly left of the door, a sideboard along the wall. The small red enamel pet bowl from the second reference image stands on the sideboard, filled with crisps. No projector, no projection screen. Free floor space in the middle for two people.", BASE),
}
for out, (prompt, refs) in JOBS.items():
    if out.exists(): print("vorhanden", out.name); continue
    r = fc.call("meta/muse-image-2/edit", {"prompt": prompt, "image_urls": [fc.data_url(x) for x in refs], "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    fc.save(r["images"][0]["url"], out); fc.log_cost(f"F010 {out.stem}", 1)
