"""G003: niedrige Hecke für den Vordergrund (Muse Image 2, 0,01 $), weißer Hintergrund wird freigestellt.
    python channels/fettnapf/videos/G003-trex-parkplatz/make_hecke.py
"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
ROH, OUT = fc.CAST / "requisiten/hecke_roh.png", fc.CAST / "requisiten/hecke.png"
P = ("Photorealistic, flat grey winter daylight, no text, no logos, no watermark, horizontal format. Straight front view of one long, low, dense, "
     "neatly trimmed dark evergreen hedge that runs across the whole picture from the left edge to the right edge without any gap. Its top edge is level and slightly "
     "uneven with small leaves and lies at about one third of the picture height, everything below is filled with leaves down to the bottom edge. "
     "The background above the hedge is plain pure white. Nothing else in the picture.")


def freistellen():
    img = Image.open(ROH).convert("RGB"); a = np.asarray(img).astype(np.float32)
    alpha = np.clip((225 - a.min(axis=2)) / 70, 0, 1)
    oben = np.argmax(alpha > 0.9, axis=0)
    if (alpha[-1] < 0.9).mean() > 0.2 or oben.max() - oben.min() > a.shape[0] * 0.25:
        raise SystemExit("Hecke nicht sauber freigestellt, Rohbild ansehen und neu erzeugen")
    for x, y in enumerate(oben):          # unter der Oberkante keine Löcher
        alpha[min(y + 25, len(alpha)):, x] = 1
    rand = 1 - alpha[..., None]           # weißen Saum aus den Blatträndern rechnen
    farbe = np.clip((a - 255 * rand) / np.maximum(alpha[..., None], 0.05), 0, 255)
    rgba = np.dstack([farbe, alpha * 255]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").crop((0, int(max(0, oben.min() - 5)), img.width, img.height)).save(OUT)
    print("->", OUT.name)


if __name__ == "__main__":
    if not ROH.exists():
        fc.load_env()
        r = fc.call("meta/muse-image-2", {"prompt": P, "image_size": {"width": 2048, "height": 1152}, "num_images": 1, "output_format": "png"})
        fc.save(r["images"][0]["url"], ROH); fc.log_cost("G003 hecke", 1)
    freistellen()
