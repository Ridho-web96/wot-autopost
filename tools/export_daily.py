#!/usr/bin/env python3
"""Mode manual (tanpa token): siapkan paket unggah harian dari baris yang approved=Y dan lolos lint.
Hasil: outbox/TANGGAL/NNN-jenis/ berisi file media + caption.txt, dan outbox/INDEKS.md.
Pemakaian: python tools/export_daily.py [--date 2026-12-17] [--days 2]"""
import argparse, csv, datetime as dt, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint
ROOT = lint.ROOT
WIB = dt.timezone(dt.timedelta(hours=7))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--date"); ap.add_argument("--days", type=int, default=2); a = ap.parse_args()
    start = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(WIB).date()
    days = {(start + dt.timedelta(d)).isoformat() for d in range(a.days)}
    out = ROOT / "outbox"; shutil.rmtree(out, ignore_errors=True); out.mkdir()
    rows = [r for r in csv.DictReader(open(ROOT / "queue" / "queue.csv", encoding="utf-8")) if r["tanggal"] in days and r["approved"] == "Y" and not r["posted_id"]]
    idx = [f"# Paket unggah WOT ({', '.join(sorted(days))})\n"]
    for r in sorted(rows, key=lambda r: (r["tanggal"], r["jam"])):
        errs, _ = lint.check(r)
        if errs:
            idx.append(f"- DITAHAN #{r['nomor']} ({r['tanggal']} {r['jam']}): " + "; ".join(errs)); continue
        d = out / r["tanggal"] / f"{int(r['nomor']):03d}-{r['jenis'].lower()}"; d.mkdir(parents=True)
        for m in r["media"].split(";"):
            if m: shutil.copy(ROOT / m, d / Path(m).name)
        (d / "caption.txt").write_text(r["caption"] + "\n\n#WhatsOnTangerang #Tangerang", encoding="utf-8")
        idx.append(f"- SIAP #{r['nomor']} {r['jenis']} jam {r['jam']} WIB: folder {d.relative_to(out)} (Instagram: Buat > Postingan/Reels, unggah file urut nama, tempel caption.txt; TikTok: hanya Reels)")
    if len(idx) == 1: idx.append("Tidak ada baris approved=Y dan lolos lint untuk tanggal ini.")
    (out / "INDEKS.md").write_text("\n".join(idx) + "\n", encoding="utf-8"); print("\n".join(idx))

if __name__ == "__main__":
    main()
