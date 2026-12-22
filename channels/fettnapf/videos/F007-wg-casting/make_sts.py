"""F007: Bergers Sätze per ElevenLabs Speech-to-Speech auf die feste Berger-Stimme angleichen (RP 22.12.2026: „F007 per 11 Labs angleichen.“).
Stimme: Melanie N31pnr41TU5TRfMiGOSR, die Stimme der Berger-Vorlage el_v3_schwaebisch.mp3.
Timing und Betonung bleiben (Speech-to-Speech), Tim/Sophie und Geräusche außerhalb der Fenster unverändert.
Ergebnis: clips/clipN_sts.mp4 (Bild kopiert, neuer Ton).
    python channels/fettnapf/videos/F007-wg-casting/make_sts.py
"""
import os, sys, csv, json, datetime, pathlib, subprocess, urllib.request, uuid
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import fettnapf_cast as fc
fc.load_env()
VOICE = "N31pnr41TU5TRfMiGOSR"  # Melanie, dieselbe Stimme wie cast/berger/el_v3_schwaebisch.mp3 (Klon AEg7g0li2z8HrEKGPRpW klang zu tief, Test in clips/sts_klon)
C = HERE / "clips"; T = C / "sts"; T.mkdir(exist_ok=True)
WIN = {"1": (4.0, 6.7), "3": (1.5, 5.8), "4": (0.3, 3.2)}
MUTE = {"4": 0.0}  # RP 22.12.: Muse-Rest „Zimmer“ in Clip 4 bei 0–0,3 s mit stummschalten (Fenster ab 0,0 s)  # Bergers Sätze laut Whisper, mit Rand; Tim/Sophie liegen außerhalb
USD_PER_CREDIT = 6 / 75_000; CREDITS_PER_MIN = 1000


def run(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def sts(wav, out):
    b = "----" + uuid.uuid4().hex
    body = b"".join([f"--{b}\r\nContent-Disposition: form-data; name=\"model_id\"\r\n\r\neleven_multilingual_sts_v2\r\n".encode(),
                     f"--{b}\r\nContent-Disposition: form-data; name=\"remove_background_noise\"\r\n\r\ntrue\r\n".encode(),
                     f"--{b}\r\nContent-Disposition: form-data; name=\"audio\"; filename=\"in.wav\"\r\nContent-Type: audio/wav\r\n\r\n".encode(),
                     wav.read_bytes(), f"\r\n--{b}--\r\n".encode()])
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/speech-to-speech/{VOICE}?output_format=mp3_44100_128", data=body, method="POST",
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": f"multipart/form-data; boundary={b}"})
    out.write_bytes(urllib.request.urlopen(req, timeout=180).read())


def lufs(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r.rsplit("I:", 1)[1].split("LUFS")[0])


secs = 0.0
for n, (s, e) in WIN.items():
    src = C / f"clip{n}.mp4"; raw = T / f"c{n}_berger.wav"; out = T / f"c{n}_berger_sts.mp3"
    run("-ss", str(s), "-t", str(e - s), "-i", str(src), "-vn", "-ac", "1", "-ar", "44100", str(raw))
    if not out.exists():
        sts(raw, out); secs += e - s
    gain = lufs(raw) - lufs(out)
    d = e - s; f = 0.06
    ms = MUTE.get(n, s)
    fx = (f"[0:a]aformat=channel_layouts=stereo,volume='if(between(t,{ms},{e}),0,1)':eval=frame[bg];"
          f"[1:a]aformat=channel_layouts=stereo,atrim=0:{d},volume={gain:.2f}dB,afade=t=in:d={f},afade=t=out:st={d - f}:d={f},adelay={int(s * 1000)}|{int(s * 1000)},apad[v];"
          f"[bg][v]amix=inputs=2:normalize=0:duration=first[a]")
    if n == "3":  # Schlüsselklimpern 0–1,5 s bleibt Original; im Fenster leicht unterlegen
        fx = fx.replace("volume='if(between(t,", "volume='if(between(t,")
    run("-i", str(src), "-i", str(out), "-filter_complex", fx, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(C / f"clip{n}_sts.mp4"))
    print(f"clip{n}_sts.mp4  Fenster {s}-{e} s  Pegel {gain:+.1f} dB")
if secs:
    usd = secs / 60 * CREDITS_PER_MIN * USD_PER_CREDIT
    with (HERE / "costs.csv").open("a", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerow([datetime.date.today().isoformat(), "vertonung", f"ElevenLabs Speech-to-Speech Berger {secs:.1f} s ({VOICE})", f"{usd:.4f}"])
    print(f"Kosten ca. {usd:.4f} $ ({secs:.1f} s)")
