"""Kopiert den Arbeitsstand vom PC auf den Raspberry Pi. Läuft auf dem PC, ändert dort nichts.

Aufruf im Repo-Ordner (PowerShell), Benutzer und Name des Pi anpassen:
  python pi/umzug.py --pi rp@smarthome-pi --nur-zeigen    zeigt nur, was kopiert würde
  python pi/umzug.py --pi rp@smarthome-pi                 kopiert und startet die Einrichtung

Übertragen wird direkt über das Heimnetz per SSH:
  - alle Branches, auch nicht gepushte Commits (auf dem Pi unter refs/pc/)
  - alles, was nicht in Git liegt: Clips, Render, Stimmen, .env und secrets/
    Folgen mit Status „verteilt“ bleiben auf dem PC (--alles nimmt sie mit).
    Gibt es eine Datei in mehreren Arbeitsordnern (Worktrees), gewinnt die neueste.
Nicht übertragen: geänderte, aber nicht committete Dateien. Das Skript listet sie auf.

Kann wiederholt werden. Neuere Dateien auf dem Pi werden nicht überschrieben.
Braucht nur Python, git und das in Windows enthaltene ssh.
"""
import argparse
import pathlib
import re
import subprocess
import sys
import tarfile
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"node_modules", "__pycache__", ".venv", "render_tmp"}
SKIP_FILES = {".claude/settings.local.json"}   # Windows-Freigaben gelten auf dem Pi nicht
STAGE = "contentpipeline/.umzug"
REPO = "contentpipeline/robotik-zukunft-pipeline"


def git(*args, cwd=ROOT, check=True):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=cwd, capture_output=True, check=False)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8")


def paths(*args, cwd=ROOT):
    return [p for p in git(*args, cwd=cwd).split("\0") if p]


def worktrees():
    """Alle Arbeitsordner, der Hauptordner zuerst."""
    found = [pathlib.Path(line[9:]) for line in git("worktree", "list", "--porcelain").splitlines()
             if line.startswith("worktree ")]
    return [w for w in found if w.exists()]


def tracked_anywhere():
    """Pfade, die in irgendeinem Branch liegen. Kopien davon würden auf dem Pi Branch-Wechsel blockieren."""
    refs = git("for-each-ref", "--format=%(objectname)", "refs/heads", "refs/remotes").split()
    known = set()
    for ref in set(refs):
        known.update(paths("ls-tree", "-r", "-z", "--name-only", ref))
    return known


def is_secret(path):
    return path == ".env" or path.startswith("secrets/")


def finished(tree, path):
    """Gehört die Datei zu einer Folge, die schon überall veröffentlicht ist?"""
    parts = path.split("/")
    if "videos" not in parts[:-2]:
        return False
    status = tree.joinpath(*parts[:parts.index("videos") + 2], "status")
    return status.exists() and status.read_text(encoding="utf-8").strip() == "verteilt"


def collect(trees, everything=True):
    """{Pfad im Repo: Quelldatei} für alles, was nicht in Git liegt."""
    known, chosen = tracked_anywhere(), {}
    for tree in trees:
        for path in paths("ls-files", "--others", "-z", cwd=tree):
            if path in known or path in SKIP_FILES or SKIP_DIRS & set(path.split("/")):
                continue
            source = tree / path
            if not source.is_file():       # verschachtelte Worktrees erscheinen als Ordner
                continue
            if not everything and finished(tree, path):
                continue
            old = chosen.get(path)
            if old and (is_secret(path) or source.stat().st_mtime <= old.stat().st_mtime):
                continue                   # Zugänge gelten immer aus dem Hauptordner
            chosen[path] = source
    return chosen


def warn_left_behind(trees):
    for tree in trees:
        changed = git("diff", "--name-only", "HEAD", cwd=tree).split("\n")[:-1]
        if changed:
            print(f"\nNicht committet in {tree} (bleibt auf dem PC):")
            for path in changed[:20]:
                print(f"  {path}")
            if len(changed) > 20:
                print(f"  … und {len(changed) - 20} weitere")
        if not git("for-each-ref", "--contains", "HEAD", "refs/heads", "refs/remotes", cwd=tree).strip():
            print(f"\nCommit ohne Branch in {tree} (bleibt auf dem PC). Vorher einen Branch anlegen.")


def add(tar, source, name, mode=0o644):
    info = tar.gettarinfo(str(source), arcname=name)
    info.mode, info.uname, info.gname = mode, "", ""
    with open(source, "rb") as fh:
        tar.addfile(info, fh)


def send(host, files, bundle):
    remote = f"rm -rf {STAGE} && mkdir -p {STAGE} && tar -xf - -C {STAGE} && bash {STAGE}/empfangen.sh"
    ssh = subprocess.Popen(["ssh", host, remote], stdin=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=ssh.stdin, mode="w|", format=tarfile.PAX_FORMAT, bufsize=1 << 20) as tar:
            add(tar, bundle, "repo.bundle", 0o600)
            add(tar, ROOT / "pi" / "empfangen.sh", "empfangen.sh", 0o700)
            for path, source in sorted(files.items()):
                add(tar, source, f"dateien/{path}", 0o600 if is_secret(path) else 0o644)
        ssh.stdin.close()
    except (BrokenPipeError, OSError) as e:
        ssh.kill()
        raise SystemExit(f"Verbindung zu {host} abgebrochen ({e}). Einfach erneut starten.") from None
    if ssh.wait() != 0:
        raise SystemExit("Übertragung nicht vollständig, siehe Meldung oben. Auf dem PC ist nichts verändert.")


def check_host(host):
    if not re.fullmatch(r"\w[\w.-]*@[\w.:-]+", host, re.A):
        raise SystemExit("--pi braucht die Form benutzer@name, z. B. rp@smarthome-pi")


def main():
    for stream in (sys.stdout, sys.stderr):    # Windows-Konsole (cp1252)
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Arbeitsstand vom PC auf den Raspberry Pi kopieren")
    ap.add_argument("--pi", required=True, help="Benutzer und Name, z. B. rp@smarthome-pi")
    ap.add_argument("--nur-zeigen", action="store_true", help="nichts übertragen")
    ap.add_argument("--ohne-setup", action="store_true", help="nur kopieren, Einrichtung nicht starten")
    ap.add_argument("--alles", action="store_true", help="auch Folgen mit Status verteilt")
    args = ap.parse_args()
    check_host(args.pi)

    if subprocess.run(["git", "fetch", "-q", "origin"], cwd=ROOT, check=False).returncode != 0:
        print("Hinweis: GitHub nicht erreichbar, es gilt der letzte bekannte Stand.")
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        git("fetch", "-q", "--unshallow", "origin")   # sonst fehlt dem Bundle die Vorgeschichte
    trees = worktrees()
    files = collect(trees, args.alles)
    size = sum(f.stat().st_size for f in files.values())
    print(f"Arbeitsordner: {len(trees)}")
    print(f"Dateien außerhalb von Git: {len(files)}, zusammen {size / 1e9:.2f} GB")
    print(f"Zugänge: {', '.join(p for p in sorted(files) if is_secret(p)) or 'KEINE GEFUNDEN'}")
    warn_left_behind(trees)
    if args.nur_zeigen:
        return
    with tempfile.TemporaryDirectory() as td:
        bundle = pathlib.Path(td) / "repo.bundle"
        git("bundle", "create", str(bundle), "--all")
        # Vorab, weil sudo während der Übertragung nicht nach dem Passwort fragen kann
        prepare = "command -v git >/dev/null || { sudo apt-get update -q && sudo apt-get install -y -q git; }"
        if subprocess.run(["ssh", "-t", args.pi, prepare], check=False).returncode != 0:
            raise SystemExit(f"Keine Verbindung zu {args.pi}, oder git ließ sich nicht installieren.")
        print(f"\nÜbertrage an {args.pi} (ohne SSH-Schlüssel fragt SSH jedes Mal nach dem Passwort) …", flush=True)
        send(args.pi, files, bundle)
    print("Kopie fertig.")
    if not args.ohne_setup:
        sys.exit(subprocess.run(["ssh", "-t", args.pi, f"bash {REPO}/pi/setup.sh"], check=False).returncode)


if __name__ == "__main__":
    main()
