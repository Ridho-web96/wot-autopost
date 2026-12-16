#!/usr/bin/env python3
"""Guardrail otomatis. Exit 1 bila ada error. Dipakai CI dan publisher (baris yang gagal tidak akan tayang).
Pemakaian: python tools/lint.py [--only-approved]"""
import csv, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
VISIT = re.compile(r"\b(kami (datang|coba|cicipi|kunjungi|cek langsung|sudah coba)|sudah kami (coba|datangi|kunjungi|cek langsung))\b", re.I)
SUPER = re.compile(r"\b(terbaik|termurah|paling murah|nomor 1|wajib coba|paling enak|satu-satunya)\b", re.I)
HARD_CHECK = re.compile(r"\b(sudah kami cek|kami cek)\b", re.I)

def check(r):
    e, w = [], []
    cap = r["caption"]
    if re.search(r"\[[^\]]*\]", cap): e.append("masih ada placeholder [ ] di caption")
    if r["fakta"] not in ("Terverifikasi", "NA"): e.append("fakta belum 'Terverifikasi' (atau 'NA' untuk konten tanpa tempat)")
    if r["kolaborasi"] not in ("Y", "N"): e.append("kolom kolaborasi wajib diisi Y atau N")
    if r["kolaborasi"] == "Y" and not cap.lower().startswith("kolaborasi"): e.append("kolaborasi=Y: baris pertama caption harus diawali 'Kolaborasi'")
    if VISIT.search(cap) and r["dikunjungi"] != "Y": e.append("klaim kunjungan tanpa dikunjungi=Y")
    if SUPER.search(cap) and r["fakta"] != "Terverifikasi": e.append("klaim superlatif tanpa fakta Terverifikasi")
    if HARD_CHECK.search(cap) and r["fakta"] != "Terverifikasi": e.append("klaim 'kami cek' tanpa fakta Terverifikasi")
    if len(cap) > 2200: e.append("caption > 2200 karakter")
    if len(re.findall(r"#\w+", cap)) > 15: w.append("hashtag > 15")
    media = [m for m in r["media"].split(";") if m]
    j = r["jenis"]
    if not media: e.append("media kosong")
    for m in media:
        if not (ROOT / m).exists(): e.append(f"file media tidak ada: {m}")
    if j == "Feeds" and len(media) != 1: e.append("Feeds butuh tepat 1 media")
    if j == "Carousel" and not 2 <= len(media) <= 10: e.append("Carousel butuh 2-10 media")
    if j == "Reels" and not (len(media) == 1 and media[0].endswith(".mp4")): e.append("Reels butuh tepat 1 file .mp4")
    return e, w

def main():
    only = "--only-approved" in sys.argv
    rows = list(csv.DictReader(open(ROOT / "queue" / "queue.csv", encoding="utf-8")))
    bad = 0
    for r in rows:
        if only and r["approved"] != "Y": continue
        if r["posted_id"]: continue
        e, w = check(r)
        for x in e: print(f"ERROR #{r['nomor']}: {x}")
        for x in w: print(f"warn  #{r['nomor']}: {x}")
        bad += bool(e)
    print("lint selesai;", bad, "baris bermasalah"); sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
