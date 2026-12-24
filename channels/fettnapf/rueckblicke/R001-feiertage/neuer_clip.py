"""Dreht „Sophie stellt sich vor“ (8 s, 16:9) mit Muse Video 2. Prompt wörtlich aus script.md.
    python neuer_clip.py --repo <Repo am PC> --skript script.md --out sophie_intro.mp4 [--show]
"""
import argparse, pathlib, re, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--skript", default="script.md"); ap.add_argument("--out", default="sophie_intro.mp4"); ap.add_argument("--show", action="store_true")
A = ap.parse_args(); R = pathlib.Path(A.repo).resolve(); C = R / "channels/fettnapf/cast"; out = pathlib.Path(A.out).resolve()
prompt = re.search(r"## Neuer Clip.*?```text\n(.*?)```", pathlib.Path(A.skript).read_text(encoding="utf-8"), re.S).group(1).strip()
bilder = [C / "sophie/master.png", C / "sophie/sheet.png", C / "orte/wg_wohnzimmer.png", C / "napf/napf.png"]; ton = C / "sophie/voice_ref.mp3"
for f in (*bilder, ton): assert f.exists(), f
if out.exists(): sys.exit(f"{out.name} vorhanden")
if A.show: print(prompt); print(*bilder, ton, sep="\n"); sys.exit()
sys.exit(subprocess.call([sys.executable, str(R / "scripts/muse_video.py"), "--prompt", prompt, "--seconds", "8", "--aspect", "16:9", "--reference", *map(str, bilder), "--audio", str(ton), "--out", str(out), "--costs", str(out.parent / "costs.csv"), "--yes"], cwd=R))
