"""Prüft, ob der Raspberry Pi alles kann, wofür bisher der PC nötig war.

  python pi/check.py            schnelle Prüfung
  python pi/check.py --tempo    zusätzlich: wie lange dauert das Kodieren von 10 s Short?

Zeigt nie Inhalte von .env oder secrets/, nur ob etwas vorhanden ist. Rückgabe 1 bei Fehlern.
"""
import importlib.util
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = {"arial.ttf": "Arial", "arialbd.ttf": "Arial", "impact.ttf": "Impact", "comicbd.ttf": "Comic Sans MS"}
KEYS = {"FAL_KEY": "Dreh mit Muse", "ELEVENLABS_API_KEY": "Stimmen"}
SECRETS = {"client_secret.json": "YouTube-App", "youtube_token_fettnapf.json": "YouTube Fettnapf",
           "instagram_token_fettnapf.json": "Instagram Fettnapf"}
failed = []


def report(ok, name, hint=""):
    print(f"{'✓' if ok else '✗'} {name}" + (f": {hint}" if hint and not ok else ""))
    if not ok:
        failed.append(name)


def note(text):
    print(f"· {text}")


def output(*cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def check_system():
    report(platform.machine() == "aarch64", "64-bit-System", f"gefunden: {platform.machine()}")
    ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    report(ram >= 3.5, f"Arbeitsspeicher {ram:.1f} GB", "Claude Code braucht 4 GB")
    free = shutil.disk_usage(ROOT).free / 1e9
    report(free >= 10, f"Freier Speicher {free:.0f} GB", "mindestens 10 GB einplanen")
    zone = output("timedatectl", "show", "-p", "Timezone", "--value")
    report(zone == "Europe/Berlin", f"Zeitzone {zone}", "sudo timedatectl set-timezone Europe/Berlin")


def check_tools():
    encoders = output("ffmpeg", "-hide_banner", "-encoders") or ""
    report("libx264" in encoders, "ffmpeg mit H.264", "sudo apt install ffmpeg")
    for module in ("PIL", "numpy", "googleapiclient", "google_auth_oauthlib", "faster_whisper"):
        report(importlib.util.find_spec(module) is not None, f"Python-Paket {module}",
               "bash pi/setup.sh, danach mit .venv/bin/python prüfen")


def check_fonts():
    if importlib.util.find_spec("PIL") is None:
        return
    from PIL import Image, ImageDraw, ImageFont
    for name, family in FONTS.items():
        try:  # derselbe Pfad wie in den Render-Skripten
            found = ImageFont.truetype(f"C:/Windows/Fonts/{name}", 40).getname()[0]
        except OSError:
            found = None
        report(found == family, f"Schrift {name}", "python pi/fonts.py")
    colors = 0
    try:
        image = Image.new("RGB", (80, 80), "white")
        ImageDraw.Draw(image).text((10, 10), "🎂", embedded_color=True,
                                   font=ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 40))
        colors = len(image.getcolors(6400))
    except OSError:
        pass
    report(colors > 10, "Farbige Emojis", "python pi/fonts.py")


def check_access():
    env = {}
    if (ROOT / ".env").exists():
        for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
            key, _, value = line.strip().removeprefix("export ").partition("=")
            env[key.strip()] = bool(value.strip().strip("\"'"))
    for key, use in KEYS.items():
        report(env.get(key, False), f"{key} ({use})", "fehlt in .env, pi/umzug.py am PC ausführen")
    for name, use in SECRETS.items():
        report((ROOT / "secrets" / name).exists(), f"Zugang {use}", f"secrets/{name} fehlt")


def check_claude():
    report(shutil.which("claude") is not None, "Claude Code", "bash pi/setup.sh")
    report(output("claude", "auth", "status") is not None, "Bei Claude angemeldet", "claude auth login")
    report(output("gh", "auth", "status") is not None, "Bei GitHub angemeldet", "gh auth login")
    active = output("systemctl", "--user", "is-active", "claude-pipeline.service") == "active"
    report(active, "Fernzugriff läuft", "journalctl --user -u claude-pipeline -n 50")
    if shutil.which("google-chrome-stable"):
        report(output("pgrep", "-f", "chrome") is not None, "Chrome ist offen", "Chrome auf dem Desktop starten")
        note("Ob Chrome bei Claude, Instagram und TikTok angemeldet ist, lässt sich hier nicht prüfen.")
    else:
        note("Chrome fehlt: TikTok und Instagram über den Browser gehen auf diesem Gerät nicht.")


def check_speed():
    with tempfile.TemporaryDirectory() as td:
        start = time.monotonic()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                        "testsrc2=s=720x1280:r=30:d=10,noise=alls=12:allf=t", "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", str(pathlib.Path(td) / "t.mp4")], check=True)
        note(f"10 s Short kodieren: {time.monotonic() - start:.0f} s (ein Render kodiert jede Szene zwei- bis dreimal)")


if __name__ == "__main__":
    check_system()
    check_tools()
    check_fonts()
    check_access()
    check_claude()
    if "--tempo" in sys.argv:
        check_speed()
    print(f"\n{len(failed)} offen." if failed else "\nAlles bereit.")
    sys.exit(bool(failed))
