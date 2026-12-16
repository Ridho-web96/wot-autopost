#!/usr/bin/env python3
"""TikTok jalur GRATIS: siapkan paket unggah manual (mp4 + caption) untuk baris yang tayang hari ini.
Hasil di outbox/tiktok/NNN/. Unggah 2 menit lewat aplikasi TikTok (bisa dijadwalkan di TikTok Studio web)."""
import csv, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
for r in csv.DictReader(open(ROOT/"queue"/"queue.csv", encoding="utf-8")):
    if r["approved"] != "Y" or r["jenis"] != "Reels": continue
    d = ROOT/"outbox"/"tiktok"/f'{int(r["nomor"]):03d}'; d.mkdir(parents=True, exist_ok=True)
    m = ROOT/r["media"].split(";")[0]
    if m.exists(): shutil.copy(m, d/"video.mp4")
    (d/"caption.txt").write_text(r["caption"]+"\n\n#WhatsOnTangerang #Tangerang", encoding="utf-8")
    print("siap", d)
