"""F004: Bild für Folie 81 (Tim und Jonas bringen Kuchen), Muse Image 2 mit Figuren-Referenzen, 0,01 $. Text setzt der Render."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST
out = HERE / "folie81_bild.png"
if out.exists(): sys.exit("vorhanden")
P = ("Photorealistic cheesy corporate stock-photo style, bright even studio light, horizontal 16:9 framing centered in the image, no text, no letters, no logos. "
     "The man from the first reference image (platinum-bleached buzzcut, teal windbreaker over a white t-shirt, small silver hoop earring) and the young man from the second reference image "
     "(brown mullet under a dark green knitted beanie, thin wispy moustache, oversized grey hoodie) stand side by side in a bright office, each proudly holding a huge homemade "
     "layer cake with candles, forced cheesy grins, thumbs up, like a staged team-building photo. Plain light background.")
r = fc.call("meta/muse-image-2/edit", {"prompt": P, "image_urls": [fc.data_url(C / "tim" / "master.png"), fc.data_url(C / "jonas" / "master.png")],
            "image_size": {"width": 2048, "height": 1152}, "num_images": 2, "output_format": "png"})
for i, im in enumerate(r["images"], 1):
    fc.save(im["url"], HERE / f"folie81_bild_v{i}.png")
fc.log_cost("F004 folie81 bild", 2); print("ok")
