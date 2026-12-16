#!/usr/bin/env python3
"""Render slide PNG dari content/NNN.json memakai Chrome headless (gratis, lokal).
Pemakaian: python tools/render.py content/001.json [--reel]
Format 4:5 (1080x1350) untuk feed/carousel; --reel = 1080x1920."""
import argparse, html, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def chrome():
    for c in (os.environ.get("CHROME"), "google-chrome", "chromium", "chromium-browser", "chrome"):
        if c and shutil.which(c):
            return shutil.which(c)
    sys.exit("Chrome/Chromium tidak ditemukan. Set env CHROME=/path/ke/chrome")

def hl_first(text):
    """Frasa pertama (sampai tanda baca pertama) diberi warna aksen."""
    import re
    m = re.match(r"^[^.:?!]+[.:?!]?", text)
    return f"<b>{text[:m.end()]}</b>{text[m.end():]}" if m else text

def fill(tpl, s, w, h, idx, total, rubrik, logo, style="classic", photo=None):
    e = lambda x: html.escape(str(x or ""))
    hl = e(s.get("headline"))
    hfs = 84 if len(hl) < 45 else 70 if len(hl) < 80 else 58
    if h > 1500: hfs += 8
    if style == "purple":
        hfs = (112 if len(hl) < 45 else 94 if len(hl) < 80 else 80) + (8 if h > 1500 else 0)
        hl = hl_first(hl)
    sub = f'<p class="sub">{e(s["sub"])}</p>' if s.get("sub") else ""
    pts = ""
    if s.get("points"):
        pts = '<ul class="pts">' + "".join(f"<li>{e(p)}</li>" for p in s["points"]) + "</ul>"
    cta = f'<div class="cta">{e(s["cta"])}</div>' if s.get("cta") else ""
    foot = f'<div class="foot">{e(s["footer"])}</div>' if s.get("footer") else ""
    page = f'<div class="pg">{idx}/{total}</div>' if total > 1 else ""
    out = tpl
    for k, v in {"W": w, "H": h, "HFS": hfs, "PGTOP": 74 + 0, "LOGO": e(logo), "RUBRIK": e(rubrik),
                 "HEADLINE": hl, "SUB": sub, "POINTS": pts, "CTA": cta, "FOOTER": foot, "PAGE": ""}.items():
        out = out.replace("{{%s}}" % k, str(v))
    if style == "purple":
        bg = f'url("{photo.as_uri()}")' if photo else "repeating-linear-gradient(135deg,#6a4fa8 0 28px,#7458b3 28px 56px)"
        for k, v in {"FONTDIR": (ROOT / "templates" / "fonts").as_uri(), "PHOTOBG": bg,
                     "PHLABEL": "" if photo else "[ FOTO ASLI: taruh di media/NNN/photo-N.jpg ]",
                     "POLTOP": 150, "LOGOBOT": 56, "TXBOT": 120,
                     "PAGE": f'<div class="pg">{idx}/{total}</div>' if total > 1 else ""}.items():
            out = out.replace("{{%s}}" % k, str(v))
    return out

def shot(html_text, out_png, w, h):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "s.html"; f.write_text(html_text, encoding="utf-8")
        subprocess.run([chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={w},{h}", f"--screenshot={out_png}", "--force-device-scale-factor=1",
                        f.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("content"); ap.add_argument("--reel", action="store_true")
    ap.add_argument("--style", choices=["classic", "purple"], default="classic")
    ap.add_argument("--cover-only", action="store_true", help="hanya slide 1 (isi slide lain masih butuh fakta)")
    a = ap.parse_args()
    c = json.loads(Path(a.content).read_text(encoding="utf-8"))
    w, h = (1080, 1920) if a.reel else (1080, 1350)
    tpl = (ROOT / "templates" / ("slide_purple.html" if a.style == "purple" else "slide.html")).read_text(encoding="utf-8")
    outdir = ROOT / "media" / f'{int(c["nomor"]):03d}'
    if not a.cover_only: outdir.mkdir(parents=True, exist_ok=True)
    slides = c["slides"]
    for i, s in enumerate(slides, 1):
        if a.cover_only and i > 1: break
        out = outdir / (f"reel-{i}.png" if a.reel else f"slide-{i}.png")
        if a.cover_only:  # cover saja tidak boleh masuk media/ (antrean menganggapnya aset lengkap)
            (ROOT / "preview").mkdir(exist_ok=True)
            out = ROOT / "preview" / f'{int(c["nomor"]):03d}-cover{"-reel" if a.reel else ""}.png'
        ph = next(iter(outdir.glob(f"photo-{i}.*")), None)
        shot(fill(tpl, s, w, h, i, len(slides), c.get("rubrik", ""), c.get("logo", "WOT"), a.style, ph), str(out), w, h)
        print("ok", out.relative_to(ROOT))

if __name__ == "__main__":
    main()
