"""Sprechzeiten eines Clips mit Whisper (lokal, keine API-Kosten), für Untertitel im Render.

  python scripts/sprechzeiten.py channels/fettnapf/videos/F011-…/clips/clip1.mp4 [weitere Clips]

Schreibt neben jeden Clip <name>_words.json: Liste von Segmenten mit start, end, text und words.
Das Modell (small, rund 0,5 GB) wird beim ersten Lauf geladen; genauer, aber langsamer: --modell medium.
"""
import argparse
import json
import pathlib
import subprocess


def ton(clip):
    """Ton mit ffmpeg lesen (16 kHz, mono), unabhängig von der installierten PyAV-Version."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def main():
    ap = argparse.ArgumentParser(description="Sprechzeiten per Whisper")
    ap.add_argument("clips", nargs="+", type=pathlib.Path)
    ap.add_argument("--modell", default="small")
    args = ap.parse_args()
    from faster_whisper import WhisperModel
    model = WhisperModel(args.modell, device="cpu", compute_type="int8")
    for clip in args.clips:
        segments, _ = model.transcribe(ton(clip), language="de", word_timestamps=True)
        rows = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                 "words": [{"word": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)}
                           for w in s.words]} for s in segments]
        out = clip.with_name(clip.stem + "_words.json")
        out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{out.name}: {len(rows)} Segmente")


if __name__ == "__main__":
    main()
