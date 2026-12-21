"""F004: Ort Großraumbüro (Muse Image 2, 1 Bild, 0,01 $)."""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST
out = C / "orte" / "grossraumbuero.png"
if out.exists(): sys.exit("vorhanden")
P = ("Photorealistic, bright natural office daylight, no people, no text, no letters, no logos, no watermark, vertical 9:16. "
     "A modern German open-plan office: two white desks pushed side by side facing the camera, two office chairs, monitors turned slightly away so no screen content is visible, "
     "plants, a window wall in the soft-focus background, coffee mugs, a few papers without readable writing. "
     "The small red enamel pet bowl from the reference image stands on the right desk as a pen holder with a few pens in it. Empty space at both desks for two people sitting.")
r = fc.call("meta/muse-image-2/edit", {"prompt": P, "image_urls": [fc.data_url(C / "napf" / "napf.png")],
            "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
fc.save(r["images"][0]["url"], out); fc.log_cost("ort grossraumbuero", 1); print(out)
