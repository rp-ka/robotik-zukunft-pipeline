"""G003: schneidet z0.wav bis z6.wav nach dem tatsächlichen Ton. Die Zeitstempel von eleven_v4 lagen 0,1 bis 0,3 s zu spät und kappten Satzanfänge.
    python stimme_schnitt.py        (nach stimme.py; satz1_*.mp3 sind zügigere Aufnahmen von Satz 1)
"""
import pathlib, subprocess
D = pathlib.Path(__file__).resolve().parent / "stimme"
# je Satz: (Datei, [(von, bis), ...]); mehrere Bereiche lassen eine Pause aus
SCHNITT = {
    "viktoria2": [("voll", [(1.05, 1.52)]), ("satz1_2", [(1.10, 2.62)]), ("voll", [(5.20, 5.52), (5.60, 7.14)]), ("voll", [(7.50, 9.00)]), ("voll", [(9.30, 10.64)]), ("voll", [(10.84, 11.88)]), ("voll", [(12.21, 13.88)])],
    "kerstin1": [("voll", [(1.18, 1.65)]), ("satz1_4", [(0.94, 2.66)]), ("voll", [(5.27, 5.56), (5.66, 7.00)]), ("voll", [(7.32, 8.88)]), ("voll", [(9.16, 10.42)]), ("voll", [(10.75, 11.73)]), ("voll", [(12.06, 13.78)])],
    "melanie1": [("voll", [(1.19, 1.72)]), ("satz1_2", [(1.18, 2.72)]), ("voll", [(5.26, 5.62), (5.70, 7.20)]), ("voll", [(7.51, 9.07)]), ("voll", [(9.36, 10.72)]), ("voll", [(10.90, 12.20)]), ("voll", [(12.41, 14.16)])],
}
for name, saetze in SCHNITT.items():
    for i, (datei, teile) in enumerate(saetze):
        fc = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,areverse,afade=t=in:d=0.02,areverse[p{j}];" for j, (a, b) in enumerate(teile))
        fc += "".join(f"[p{j}]" for j in range(len(teile))) + f"concat=n={len(teile)}:v=0:a=1[o]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(D / name / f"{datei}.mp3"), "-filter_complex", fc, "-map", "[o]", "-ar", "48000", "-ac", "1", str(D / name / f"z{i}.wav")], check=True)
print("geschnitten:", ", ".join(SCHNITT))
