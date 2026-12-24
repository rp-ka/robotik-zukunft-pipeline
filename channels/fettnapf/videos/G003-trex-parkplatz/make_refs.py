"""G003: Referenzbilder T-Rex, Parkplatz mit Automat, Dr. Berger in Uniformjacke (Muse Image 2, je 0,01 $). Vorhandene werden übersprungen.
    python channels/fettnapf/videos/G003-trex-parkplatz/make_refs.py [trex|parkplatz|uniform ...]
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST
P = "Photorealistic, flat grey daylight, no text, no letters, no logos, no emblems, no watermark, vertical 9:16. "
BILDER = {
    C / "gaeste/trex.png": (P + "Full-body photo on a plain light grey background of one realistic Tyrannosaurus rex, about six metres long, brown-green scaly skin, huge head, mouth closed, strong hind legs, long tail, exactly two very short arms with small claws clearly visible in front of its chest. Seen from the side in three-quarter view, facing right. Whole body visible.", []),
    # Das Modell lässt aus Text immer nur einen Platz frei: erst die Basis, dann das weiße Auto per Bearbeitung entfernen.
    C / "orte/parkplatz_basis.png": (P + "A small German town parking lot on a grey morning, seen straight on from about three metres height. One horizontal row of seven wide marked parking spaces with white lines, side by side across the picture. From left to right: two parked cars, then two completely EMPTY parking spaces directly next to each other, then three parked cars. The gap between the parked cars is as wide as two whole cars: bare asphalt, with the one white dividing line between the two empty spaces clearly visible in the middle of the gap. The gap is slightly left of the centre of the picture. All cars are ordinary and neatly parked. In the foreground, slightly right of the two empty spaces, stands exactly one plain grey ticket machine without any writing, about chest-high, with one single coin slot on its front facing the camera, free asphalt around it. All license plates are blank, no car brands, no signs, no people.", []),
    C / "orte/parkplatz.png": (P + "Edit the reference photo. Remove the white car completely. Its parking space is now empty: bare wet asphalt, the hedge and the kerb behind it visible. Together with the empty space to the left of it there are now exactly two empty parking spaces directly next to each other, with the one white dividing line between them clearly visible. The grey ticket machine has exactly one single coin slot on its front facing the camera and no other opening, no display, no writing. Remove all car brand badges, all license plates are plain white. Keep everything else exactly the same: the other four cars, white lines, houses, trees, light, camera angle and the position of the ticket machine. No people.", [C / "orte/parkplatz_basis.png"]),
    # Vordergrund für den weiten Anfang von Clip 1: verdeckt den Fuß des Automaten (render.py)
    C / "orte/hecke.png": (P + "One dense, neatly trimmed dark green boxwood hedge in winter, seen straight on from the front at eye level, running horizontally across the full width of the picture from the left edge to the right edge, its flat trimmed top edge exactly horizontal at one third of the picture height. The hedge fills everything below that line down to the bottom edge, only small damp leaves and a few twigs. Above the hedge there is nothing but a plain, uniform, pure white background. No ground, no people, no objects.", []),
    C / "berger/uniform.png": (P + "Full-body studio photo on a plain light grey background of exactly the same woman as in the reference image: same face, same sleek chin-length silver bob, same bright red cat-eye glasses on a beaded chain, same black turtleneck with the small silver alpaca brooch on the collar. Over the turtleneck she now wears a plain dark blue parking officer uniform jacket without any badge or writing, open at the collar so the brooch stays visible, dark trousers, plain black shoes. She holds one small black handheld device in her right hand, her left hand is empty. Whole body visible.", [C / "berger/master.png"]),
}
for out, (prompt, refs) in BILDER.items():
    if sys.argv[1:] and out.stem not in sys.argv[1:]:
        continue
    if out.exists():
        print("vorhanden", out.name); continue
    body = {"prompt": prompt, "image_size": fc.SIZE, "num_images": 1, "output_format": "png"}
    if refs:
        body["image_urls"] = [fc.data_url(x) for x in refs]
    r = fc.call("meta/muse-image-2" + ("/edit" if refs else ""), body)
    fc.save(r["images"][0]["url"], out); fc.log_cost(f"G003 {out.stem}", 1)
