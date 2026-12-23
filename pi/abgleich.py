"""Tauscht die großen Dateien einer Folge zwischen Pi und PC, denn gedreht wird am Pi, gerendert am PC.

Läuft auf dem PC. Texte, status und Skripte kommen über Git, hier geht es nur um das, was nicht in Git
liegt (Clips, Stimmen, render.mp4, distribute/). Die neuere Datei gewinnt, gelöscht wird nie etwas.

  python pi/abgleich.py --pi rp@smarthome-pi holen channels/fettnapf/videos/F011-…     vor dem Rendern
  python pi/abgleich.py --pi rp@smarthome-pi bringen channels/fettnapf/videos/F011-…   nach dem Rendern
"""
import argparse
import os
import pathlib
import shlex
import shutil
import subprocess
import sys
import tarfile

from umzug import REPO, ROOT, SKIP_DIRS, add, check_host, collect, tracked_anywhere


def fetch(host, folder):
    excludes = " ".join(f"--exclude={shlex.quote(d)}" for d in sorted(SKIP_DIRS))
    remote = f"tar -C {REPO} {excludes} -cf - {shlex.quote(folder)}"
    known, count = tracked_anywhere(), 0
    ssh = subprocess.Popen(["ssh", host, remote], stdout=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=ssh.stdout, mode="r|", bufsize=1 << 20) as tar:
            for member in tar:
                target = (ROOT / member.name).resolve()
                if not member.isfile() or member.name in known or not target.is_relative_to(ROOT / folder):
                    continue
                if target.exists() and target.stat().st_mtime >= int(member.mtime):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                part = target.with_name(target.name + ".teil")    # bei Abbruch bleibt nie eine halbe Datei
                with tar.extractfile(member) as src, open(part, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                os.utime(part, (member.mtime, member.mtime))
                part.replace(target)
                count += 1
                print(f"  {member.name}")
    except tarfile.ReadError:
        ssh.kill()
        raise SystemExit("Vom Pi kam kein vollständiges Archiv, siehe Meldung oben.") from None
    if ssh.wait() != 0:
        raise SystemExit("Der Pi hat einen Fehler gemeldet, siehe oben.")
    print(f"{count} Dateien geholt.")


def bring(host, folder):
    files = {p: s for p, s in collect([ROOT]).items() if p.startswith(folder + "/")}
    if not files:
        raise SystemExit("Keine Dateien außerhalb von Git in diesem Ordner.")
    ssh = subprocess.Popen(["ssh", host, f"tar -C {REPO} --keep-newer-files --warning=no-ignore-newer -xf -"], stdin=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=ssh.stdin, mode="w|", format=tarfile.PAX_FORMAT, bufsize=1 << 20) as tar:
            for path, source in sorted(files.items()):
                add(tar, source, path)
        ssh.stdin.close()
    except OSError as e:
        ssh.kill()
        raise SystemExit(f"Verbindung zu {host} abgebrochen ({e}).") from None
    if ssh.wait() != 0:
        raise SystemExit("Der Pi hat einen Fehler gemeldet, siehe oben.")
    print(f"{len(files)} Dateien abgeglichen.")


def main():
    for stream in (sys.stdout, sys.stderr):    # Windows-Konsole (cp1252)
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Große Dateien einer Folge zwischen Pi und PC tauschen")
    ap.add_argument("--pi", required=True, help="Benutzer und Name, z. B. rp@smarthome-pi")
    ap.add_argument("richtung", choices=["holen", "bringen"])
    ap.add_argument("ordner", help="Videoordner, z. B. channels/fettnapf/videos/F011-…")
    args = ap.parse_args()
    check_host(args.pi)
    path = pathlib.Path(args.ordner)
    path = (path if path.is_absolute() else ROOT / path).resolve()
    if not path.is_dir() or not path.is_relative_to(ROOT) or path.parent.name != "videos":
        raise SystemExit(f"Kein Videoordner: {args.ordner}")
    folder = path.relative_to(ROOT).as_posix()
    (fetch if args.richtung == "holen" else bring)(args.pi, folder)


if __name__ == "__main__":
    main()
