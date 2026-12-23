"""F011: Ort Restaurant (Muse Image 2, 0,01 $) und Kellnerstimme (ElevenLabs, Abo).
    python channels/fettnapf/videos/F011-zusammen-getrennt/make_places.py
"""
import os, sys, json, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
OUT = fc.CAST / "orte" / "restaurant.png"
if not OUT.exists():
    prompt = ("Photorealistic photo, vertical 9:16, no people. A small cosy traditional German restaurant in the evening: "
              "a small square wooden table for two set against a wood-panelled wall, two wooden chairs facing each other, "
              "a lit candle in an empty wine bottle with wax drips, two plates, cutlery, warm amber light, a few blurred tables "
              "in the background. No readable writing, no signs, no logos, no menus with text.")
    r = fc.call("meta/muse-image-2", {"prompt": prompt, "image_size": fc.SIZE, "num_images": 1, "output_format": "png"})
    fc.save(r["images"][0]["url"], OUT); fc.log_cost("F011 restaurant", 1)
VOICE = "Fftx7E5hQ0N8c7dfdNpd"  # Erik Johannsen, ruhig, ohne Dialekt
K = fc.CAST / "kellner"; K.mkdir(exist_ok=True)
for name, text in {"voice.mp3": "Zusammen oder getrennt?", "also_getrennt.mp3": "Also getrennt?"}.items():
    out = K / name
    if out.exists(): continue
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "language_code": "de",
                       "voice_settings": {"stability": 0.6, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128", data=body,
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    out.write_bytes(urllib.request.urlopen(req, timeout=120).read()); print("->", out)
