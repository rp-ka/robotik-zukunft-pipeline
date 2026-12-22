"""F006: Ort WG-Küche und Requisite Webcam (Muse Image 2, je 0,01 $).
    python channels/fettnapf/videos/F006-wg-joghurt/make_places.py
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST
P = "Photorealistic, natural light, no people, no text, no letters, no logos, no watermark, vertical 9:16. "
JOBS = {
    C / "orte" / "wg_kueche.png": (P + "A small, lived-in German old-building shared-flat kitchen of young people in daylight: an old white freestanding fridge covered in colourful magnets and a few blank paper notes, a short worktop with a kettle and cereal box without writing, mismatched mugs, a window with a windowsill. The small red enamel pet bowl from the reference image stands on the windowsill. Free space in front of the fridge for two people.", [C / "napf" / "napf.png"]),
    C / "requisiten" / "webcam.png": ("Photorealistic product photo, no text, no letters, no logos, no brand, vertical 9:16. A small cheap black plastic USB webcam with a round lens and a short cable, with a strip of silver duct tape across its back, on a plain light grey background.", []),
}
for out, (prompt, refs) in JOBS.items():
    if out.exists(): print("vorhanden", out.name); continue
    if refs:
        r = fc.call("meta/muse-image-2/edit", {"prompt": prompt, "image_urls": [fc.data_url(x) for x in refs], "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    else:
        r = fc.call("meta/muse-image-2", {"prompt": prompt, "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    fc.save(r["images"][0]["url"], out); fc.log_cost(f"F006 {out.stem}", 1)
