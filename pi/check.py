"""Prüft, ob der Raspberry Pi alles kann, was er übernehmen soll. Gerendert wird am PC.

  python pi/check.py

Zeigt nie Inhalte von .env oder secrets/, nur ob etwas vorhanden ist. Rückgabe 1 bei Fehlern.
"""
import importlib.util
import os
import pathlib
import platform
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEYS = {"FAL_KEY": "Dreh mit Muse", "ELEVENLABS_API_KEY": "Stimmen"}
SECRETS = {"client_secret.json": "YouTube-App", "youtube_token_fettnapf.json": "YouTube Fettnapf",
           "youtube_stats_token_fettnapf.json": "YouTube-Zahlen Fettnapf",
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
    report(shutil.which("ffmpeg") is not None, "ffmpeg", "sudo apt install ffmpeg")
    for module in ("PIL", "numpy", "googleapiclient", "google_auth_oauthlib", "faster_whisper"):
        report(importlib.util.find_spec(module) is not None, f"Python-Paket {module}",
               "bash pi/setup.sh, danach mit .venv/bin/python prüfen")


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
    active = output("systemctl", "--user", "is-active", "contentpipeline-claude.service") == "active"
    report(active, "Fernzugriff läuft", "journalctl --user -u contentpipeline-claude -n 50")
    for tool in ("google-chrome-stable", "Xtigervnc", "openbox"):
        report(shutil.which(tool) is not None, tool, "bash pi/setup.sh")
    note("Ob Chrome bei Claude, Google, Instagram und TikTok angemeldet ist, lässt sich hier nicht prüfen.")


if __name__ == "__main__":
    check_system()
    check_tools()
    check_access()
    check_claude()
    print(f"\n{len(failed)} offen." if failed else "\nAlles bereit.")
    sys.exit(bool(failed))
