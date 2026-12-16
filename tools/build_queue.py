#!/usr/bin/env python3
"""Ubah WOT_100_Content_Brief_v2.xlsx menjadi queue/queue.csv (satu baris per brief).
Kolom kontrol manusia: approved, fakta, dikunjungi, kolaborasi. Default semuanya BELUM disetujui."""
import csv, sys
from pathlib import Path
import openpyxl
ROOT = Path(__file__).resolve().parent.parent
COLS = ["nomor","tanggal","jam","jenis","rubrik","hook","caption","media","status","fakta","dikunjungi","kolaborasi","approved","posted_id","posted_at","error"]

SLOTS = ["11:00", "17:00", "20:00", "08:00"]

def main(xlsx):
    ws = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)["Content Plan"]
    rows = list(ws.iter_rows(values_only=True)); h = {v: i for i, v in enumerate(rows[0])}
    g = lambda r, k: ("" if r[h[k]] in (None, "None") else str(r[h[k]]).strip())
    out = []; seen = {}
    for r in rows[1:]:
        if not r[0]: continue
        cap = "\n\n".join(x for x in [g(r,"Hook"), g(r,"Subteks"), g(r,"CTA").capitalize(), g(r,"Detail Footer (isi fakta, ganti [ ])")] if x)
        n = int(float(r[0])); tgl = g(r,"Tanggal Posting")[:10]; k = seen.get(tgl, 0); seen[tgl] = k + 1
        jenis = g(r,"Jenis Konten"); d = ROOT / "media" / f"{n:03d}"
        if jenis == "Reels": files = [d / "reel.mp4"]
        else: files = sorted(d.glob("slide-*.png"), key=lambda p: int(p.stem.split("-")[1]))
        media = ";".join(str(f.relative_to(ROOT)) for f in files if f.exists())
        fk = g(r,"Status Fakta") if "Status Fakta" in h else ""
        out.append(dict(nomor=n, tanggal=tgl, jam=SLOTS[k % len(SLOTS)], jenis=jenis,
                        rubrik=g(r,"Konten Pilar"), hook=g(r,"Hook"), caption=cap, media=media, status=("Aset Siap" if media else "Belum Mulai"),
                        fakta=fk, dikunjungi="N", kolaborasi="", approved="N", posted_id="", posted_at="", error=""))
    p = ROOT / "queue" / "queue.csv"; p.parent.mkdir(exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(out)
    print("ditulis", p, len(out), "baris")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "WOT_100_Content_Brief_v3.xlsx"))
