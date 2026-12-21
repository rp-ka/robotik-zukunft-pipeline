"""F002: Orte Büro-Kaffeeküche, Tims Flur mit Spiegel, Treppenhaus mit Umzugskartons (Muse Image 2, je 0,01 $)."""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST
P = "Photorealistic, natural light, no people, no text, no letters, no logos, no watermark, vertical 9:16. "
ORTE = {
    "buero_kaffeekueche": P + "A small bright German office kitchenette: white counter, a coffee machine, mugs, a fridge with no notes, a window with daylight. The small red enamel pet bowl from the reference image stands on the counter. Space in front of the counter for two people.",
    "tims_flur_spiegel": P + "Morning light in a narrow, slightly messy German apartment hallway of a young man: a tall full-length mirror on the wall, a coat rack with a teal windbreaker, sneakers on the floor, a small key bowl. The small red enamel pet bowl from the reference image sits on the shoe rack. Space in front of the mirror for one person.",
    "treppenhaus_umzug": P + "A German old-building apartment stairwell with wooden stairs and a wide-open apartment front door, the hallway inside and the landing stacked full of brown cardboard moving boxes without any writing, a rolled-up rug, a floor lamp. The small red enamel pet bowl from the reference image sits on top of one moving box. Space at the door for two people.",
}
for name, prompt in ORTE.items():
    out = C / "orte" / f"{name}.png"
    if out.exists(): print("vorhanden", out.name); continue
    r = fc.call("meta/muse-image-2/edit", {"prompt": prompt, "image_urls": [fc.data_url(C / "napf" / "napf.png")],
                "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    fc.save(r["images"][0]["url"], out); fc.log_cost(f"ort {name}", 1)
