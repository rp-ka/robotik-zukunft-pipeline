#!/usr/bin/env python3
"""Stiltest "Tusche & Neon": dieselben 10 Szenen mit Higgsfield Soul 2 und optional FLUX (fal.ai).

Aufruf (im Repo-Ordner, Keys in .env):
    python3 scripts/style_test.py                 # alle Anbieter, für die Keys vorhanden sind
    python3 scripts/style_test.py --only higgsfield
    python3 scripts/style_test.py --fal-model fal-ai/flux/schnell

Ergebnis: docs/style-test/<anbieter>/NN.png und docs/style-test/index.html zum Vergleichen.
Nur Standardbibliothek, keine Installation nötig. Kosten: ca. 10 Bilder pro Anbieter
(Soul 2 laut Fremdquelle ca. 0,0032 $ pro Bild, FLUX je nach Modell ca. 0,01 $).
"""
import argparse
import json
import os
import pathlib
import time
import urllib.error
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "style-test"

STYLE = (
    "Hand-drawn black ink illustration with cross-hatching on warm off-white paper texture, "
    "loose expressive linework, no color except glowing neon cyan (#00E5FF) on all robotic and AI elements, "
    "high contrast, generous negative space, editorial illustration style, no text, no letters, no logos."
)
AVOID = "Avoid: color other than neon cyan, photorealism, 3D render, gradients, text, watermark, logo."
MASCOT = (
    "a small friendly robot mascot: rounded rectangular head with one large glowing neon cyan eye, "
    "thin antenna with a glowing tip, short boxy body, stubby legs"
)

SCENES = [
    "A humanoid robot hands a steaming cup of coffee to an older woman in a kitchen.",
    "Close-up of a robotic hand with glowing fingertip sensors hovering over a raw egg.",
    "Cross-section of a robot forearm, glowing cables run like tendons into the fingers.",
    "A human hand drawn like an anatomical study, bones and tendons visible, no neon.",
    f"{MASCOT} drops a cup and looks shocked, coffee splashing in ink lines.",
    "A car factory assembly line with one humanoid robot working between car bodies.",
    "A chess board, a robotic hand struggles to pick up a pawn, a glowing screen calculates moves.",
    "A futuristic living room in 2035, a household robot folds laundry next to a sleeping cat.",
    "Two stacks of paper: a huge stack marked with an eye symbol, a tiny stack with a hand symbol.",
    f"{MASCOT} waves next to a tall humanoid robot, both standing on a simple ground line.",
]


USER_AGENT = "robotik-zukunft-pipeline/0.1 (+https://github.com/rp-ka/robotik-zukunft-pipeline)"


def load_env():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line.startswith("export "):
                line = line[7:].strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                v = v.strip().strip('"').strip("'")
                if v:
                    os.environ.setdefault(k.strip(), v)


def higgsfield_credentials():
    """Key-ID und Secret; akzeptiert auch einen kombinierten Key "ID:SECRET"
    in HF_API_KEY, HIGGSFIELD_API_KEY oder HF_API_KEY_ID."""
    key_id = os.environ.get("HF_API_KEY_ID", "")
    secret = os.environ.get("HF_API_KEY_SECRET", "")
    if key_id and secret:
        return key_id, secret
    for name in ("HF_API_KEY", "HIGGSFIELD_API_KEY", "HF_API_KEY_ID"):
        combined = os.environ.get(name, "")
        if ":" in combined:
            key_id, secret = combined.split(":", 1)
            return key_id.strip(), secret.strip()
    return None


def http(method, url, headers, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json", **headers}
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise RuntimeError(f"HTTP {e.code} bei {url}: {detail}") from None


def download(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        path.write_bytes(r.read())


def poll(status_url, headers, done_key):
    for _ in range(90):
        res = http("GET", status_url, headers)
        if done_key(res):
            return res
        time.sleep(2)
    raise TimeoutError(status_url)


def run_higgsfield(prompt):
    headers = {
        "Authorization": "Key {}:{}".format(*higgsfield_credentials()),
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    sub = http("POST", "https://api.higgsfield.ai/higgsfield-ai/soul/v2/standard", headers, {"prompt": prompt})
    headers.pop("Idempotency-Key")
    status_url = sub.get("status_url") or f"https://api.higgsfield.ai/requests/{sub['request_id']}/status"
    res = poll(status_url, headers, lambda r: r.get("status") in ("completed", "failed", "nsfw", "canceled"))
    if res.get("status") != "completed":
        raise RuntimeError(f"Higgsfield: {res.get('status')}")
    return res["images"][0]["url"]


def run_fal(prompt, model):
    headers = {"Authorization": f"Key {os.environ['FAL_KEY']}", "Content-Type": "application/json"}
    sub = http("POST", f"https://queue.fal.run/{model}", headers,
               {"prompt": prompt, "image_size": "landscape_16_9"})
    poll(sub["status_url"], headers, lambda r: r.get("status") == "COMPLETED")
    res = http("GET", sub["response_url"], headers)
    return res["images"][0]["url"]


def write_index(providers):
    rows = []
    for i, scene in enumerate(SCENES, 1):
        cells = "".join(
            f'<td><img src="{p}/{i:02d}.png" width="480" alt="{p} {i}"></td>' for p in providers
        )
        rows.append(f"<tr><td>{i}. {scene}</td>{cells}</tr>")
    head = "".join(f"<th>{p}</th>" for p in providers)
    OUT.mkdir(parents=True, exist_ok=True)
    OUT.joinpath("index.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Stiltest Tusche & Neon</title>"
        "<style>body{font-family:sans-serif}td{vertical-align:top;padding:6px}</style>"
        f"<table><tr><th>Szene</th>{head}</tr>{''.join(rows)}</table>"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["higgsfield", "fal"])
    ap.add_argument("--fal-model", default="fal-ai/flux/schnell",
                    help="fal-Endpunkt; ID von FLUX 2 Flash auf fal.ai/models nachsehen")
    args = ap.parse_args()
    load_env()

    providers = []
    if args.only in (None, "higgsfield") and higgsfield_credentials():
        providers.append("higgsfield")
    if args.only in (None, "fal") and os.environ.get("FAL_KEY"):
        providers.append("fal")
    if not providers:
        names = sorted(k for k in os.environ if k.startswith(("HF_", "HIGGS", "FAL")))
        raise SystemExit(
            "Keine passenden Keys gefunden. Erwartet: HF_API_KEY_ID + HF_API_KEY_SECRET "
            "(oder ein kombinierter Key ID:SECRET in HF_API_KEY) und/oder FAL_KEY.\n"
            f"Gefundene Variablennamen (ohne Werte): {names or 'keine'}"
        )

    for p in providers:
        for i, scene in enumerate(SCENES, 1):
            target = OUT / p / f"{i:02d}.png"
            if target.exists():
                continue
            prompt = f"{STYLE} Scene: {scene} {AVOID}"
            try:
                url = run_higgsfield(prompt) if p == "higgsfield" else run_fal(prompt, args.fal_model)
                download(url, target)
                print(f"{p} {i:02d} ok")
            except Exception as e:  # einzelne Fehler nicht den ganzen Test abbrechen lassen
                print(f"{p} {i:02d} FEHLER: {e}")
    write_index(providers)
    print(f"Fertig: {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
