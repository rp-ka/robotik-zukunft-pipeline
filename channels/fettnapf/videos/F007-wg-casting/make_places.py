"""F007: Requisiten Klemmbrett, Schlüsselbund, handgemaltes Schild „WG-CASTING“ (Muse Image 2, je 0,01 $). Wohnzimmer aus F008.
    python channels/fettnapf/videos/F007-wg-casting/make_places.py
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
C = fc.CAST / "requisiten"
P = "Photorealistic product photo on a plain light grey background, no people, no logos, no watermark, vertical 9:16. "
JOBS = {
    C / "klemmbrett.png": P + "A brown hardboard clipboard with a metal clip holding a blank sheet of paper with a few empty lines, no readable writing, and a cheap blue ballpoint pen lying next to it.",
    C / "schluesselbund.png": P + "A heavy old bunch of about ten keys on a large iron ring: old brass bit keys, a few modern flat keys, one small brass tag without writing.",
    C / "schild_wg_casting.png": "Photorealistic photo, vertical 9:16, plain light grey background, no people. A badly hand-painted rectangular sign made from a torn-off piece of brown corrugated cardboard, held by strips of silver duct tape at the corners. On it, in thick, uneven, wobbly felt-tip marker letters, the exact text \"WG-CASTING\" in one line: \"WG-\" in black, \"CASTING\" in red, the last letter G squeezed in slightly too small because the space ran out. Spelled exactly W G - C A S T I N G, nothing else written on it, clearly readable.",
}
for out, prompt in JOBS.items():
    if out.exists(): print("vorhanden", out.name); continue
    r = fc.call("meta/muse-image-2", {"prompt": prompt, "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    fc.save(r["images"][0]["url"], out); fc.log_cost(f"F007 {out.stem}", 1)
