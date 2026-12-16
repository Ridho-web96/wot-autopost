#!/usr/bin/env python3
"""Rakit Reels MP4 (1080x1920, H.264, AAC senyap) dari media/NNN/reel-*.png dengan ffmpeg.
Footage lapangan: letakkan clip di media/NNN/clip-*.mp4 dan beri --clips agar disambung.
Pemakaian: python tools/make_reel.py 1 [--sec 3.5] [--audio musik.mp3]"""
import argparse, subprocess, glob, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("nomor", type=int)
    ap.add_argument("--sec", type=float, default=3.5); ap.add_argument("--audio")
    a = ap.parse_args()
    d = ROOT / "media" / f"{a.nomor:03d}"
    imgs = sorted(glob.glob(str(d / "reel-*.png")), key=lambda p: int(Path(p).stem.split("-")[1]))
    if not imgs: sys.exit("Tidak ada reel-*.png. Jalankan render.py --reel dulu.")
    n = len(imgs); fps = 30; frames = int(a.sec * fps)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in imgs: cmd += ["-loop", "1", "-t", str(a.sec), "-i", p]
    if a.audio: cmd += ["-i", a.audio]
    else: cmd += ["-f", "lavfi", "-t", str(a.sec * n), "-i", "anullsrc=r=44100:cl=stereo"]
    parts = []
    for i in range(n):
        parts.append(f"[{i}:v]scale=1188:2112,zoompan=z='min(zoom+0.0007,1.08)':d={frames}:s=1080x1920:fps={fps},setsar=1,format=yuv420p[v{i}]")
    fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", f"{n}:a", "-shortest",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(d / "reel.mp4")]
    subprocess.run(cmd, check=True); print("ok", d / "reel.mp4")

if __name__ == "__main__":
    main()
