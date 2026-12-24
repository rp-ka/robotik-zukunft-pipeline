"""F008: WG-Wohnzimmer, Jonas im Sophie-Kostüm, Sophie im Mantel (Muse Image 2, je 0,01 $).
    python channels/fettnapf/videos/F008-wg-generalprobe/make_places.py
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST
P = "Photorealistic, natural light, no people, no text, no letters, no logos, no watermark, vertical 9:16. "
JOBS = {
    C / "orte" / "wg_wohnzimmer.png": (P + "Evening in a cosy, lived-in German old-building shared-flat living room of young people: a worn green sofa on the left with cushions and a blanket, a low wooden coffee table in front of it, a warm string of fairy lights along the wall, plants, posters without writing, wooden floorboards. The apartment front door, closed, in the back right of the room. The small red enamel pet bowl from the reference image stands on the coffee table. Free floor space in front of the sofa.", [C / "napf" / "napf.png"]),
    C / "jonas" / "kostuem_sophie.png": ("Photorealistic full-body photo, vertical 9:16, plain light studio background, no text. Exactly the young man from the first reference image (same face, brown mullet under the dark green knitted beanie, thin wispy moustache clearly visible, oversized grey hoodie), now dressed up badly as the woman from the second reference image: he wears her cropped light-blue denim jacket covered in enamel pins, open over his grey hoodie, and a cheap, slightly crooked long honey-blonde wig on top of his beanie. Bored expression, chewing. Funny but not mocking.", [C / "jonas" / "master.png", C / "sophie" / "master.png"]),
    C / "sophie" / "mantel.png": ("Photorealistic full-body photo, vertical 9:16, plain light studio background, no text. Exactly the woman from the reference image (same face, long glossy honey-blonde waves, off-the-shoulder cream knit top, black jeans), but instead of her denim jacket she wears a long camel-coloured wool coat, worn open. No denim jacket. Attractive, tasteful, friendly expression.", [C / "sophie" / "master.png"]),
}
for out, (prompt, refs) in JOBS.items():
    if out.exists(): print("vorhanden", out.name); continue
    r = fc.call("meta/muse-image-2/edit", {"prompt": prompt, "image_urls": [fc.data_url(x) for x in refs], "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    fc.save(r["images"][0]["url"], out); fc.log_cost(f"F008 {out.parent.name}/{out.stem}", 1)
