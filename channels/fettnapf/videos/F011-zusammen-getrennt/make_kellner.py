"""F011: Kellnerstimme (cast/kellner, ElevenLabs) aus dem Off in die Takes mischen, mittig, leicht Raum, 2 dB unter Tim.
Kellner-Einsatz: Take 1 ab 0,3 s „Zusammen oder getrennt?“, Take 2 ab 5,8 s „Also getrennt?“ (Drehbuch). Ergebnis clips/clipN_k.mp4.
    python channels/fettnapf/videos/F011-zusammen-getrennt/make_kellner.py
"""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent; C = HERE / "clips"; K = HERE.parents[1] / "cast" / "kellner"


def lufs(*a):
    r = subprocess.run(["ffmpeg", "-hide_banner", *a, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r.rsplit("I:", 1)[1].split("LUFS")[0])


gain = lufs("-ss", "2.2", "-t", "2.5", "-i", str(C / "clip1.mp4")) - lufs("-i", str(K / "voice.mp3")) - 2
for n, f, at in [("1", "voice.mp3", 0.3), ("2", "also_getrennt.mp3", 5.8)]:
    ms = int(at * 1000)
    fx = (f"[1:a]aformat=channel_layouts=mono,volume={gain:.1f}dB,aecho=0.8:0.5:35:0.12,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad[k];"
          f"[0:a]aformat=channel_layouts=stereo[o];[o][k]amix=inputs=2:normalize=0:duration=first[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(C / f"clip{n}.mp4"), "-i", str(K / f), "-filter_complex", fx,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(C / f"clip{n}_k.mp4")], check=True)
print(f"Kellner {gain:+.1f} dB")
