#!/usr/bin/env python3
"""Buat content/NNN.json dari brief v3 untuk baris yang TIDAK memuat placeholder [ ] (konten tanpa fakta tempat).
Baris yang masih punya placeholder dilewati dan dicatat; isi dulu dari fact sheet lalu jalankan lagi dengan --nomor N --force."""
import json, re, sys, argparse
from pathlib import Path
import openpyxl
ROOT = Path(__file__).resolve().parent.parent
TAG = "Tinggal pilih. Sisanya kami cek."

def clean(x): return "" if x in (None, "None") else str(x).strip()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--xlsx", default=str(ROOT/"data"/"WOT_100_Content_Brief_v3.xlsx"))
    ap.add_argument("--nomor", type=int); ap.add_argument("--force", action="store_true"); a = ap.parse_args()
    ws = openpyxl.load_workbook(a.xlsx, read_only=True, data_only=True)["Content Plan"]
    rows = list(ws.iter_rows(values_only=True)); h = {v: i for i, v in enumerate(rows[0])}
    made, skipped = [], []
    for r in rows[1:]:
        n = int(float(r[0]))
        if a.nomor and n != a.nomor: continue
        g = lambda k: clean(r[h[k]])
        pts = [re.sub(r"^-\s*", "", p).strip() for p in g("Poin Isi").split("\n") if p.strip()]
        pts = [p for p in pts if not re.match(r"^(Hasil|Jawab|Pembaruan)", p)]
        blob = " ".join([g("Hook"), g("Subteks"), g("CTA")] + pts)
        if re.search(r"\[[^\]]*\]", blob) and not a.force: skipped.append(n); continue
        foot = g("Detail Footer (isi fakta, ganti [ ])")
        foot = TAG if (not foot or foot.startswith("[")) else re.sub(r"\s*·\s*\[[^\]]*\]", "", foot)
        jenis, rub = g("Jenis Konten"), g("Konten Pilar")
        cover = dict(headline=g("Hook").upper(), sub=g("Subteks"))
        if jenis == "Feeds":
            slides = [dict(cover, points=pts[:4], cta=g("CTA"), footer=foot)]
        else:
            slides = [dict(cover, footer=TAG)] + [dict(headline=p, footer=TAG) for p in pts] + [dict(headline=g("CTA"), sub=TAG, footer="@whatsontangerang.id")]
        (ROOT/"content").mkdir(exist_ok=True)
        (ROOT/"content"/f"{n:03d}.json").write_text(json.dumps(dict(nomor=n, rubrik=rub, logo="WOT", jenis=jenis, slides=slides), ensure_ascii=False, indent=1), encoding="utf-8")
        made.append(n)
    print("dibuat:", made); print("dilewati (ada placeholder):", len(skipped))

if __name__ == "__main__":
    main()
