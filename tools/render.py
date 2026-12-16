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

def fill(tpl, s, w, h, idx, total, rubrik, logo):
    e = lambda x: html.escape(str(x or ""))
    hl = e(s.get("headline"))
    hfs = 84 if len(hl) < 45 else 70 if len(hl) < 80 else 58
    if h > 1500: hfs += 8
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
    return out

def shot(html_text, out_png, w, h):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "s.html"; f.write_text(html_text, encoding="utf-8")
        subprocess.run([chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={w},{h}", f"--screenshot={out_png}", "--force-device-scale-factor=1",
                        f.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("content"); ap.add_argument("--reel", action="store_true")
    a = ap.parse_args()
    c = json.loads(Path(a.content).read_text(encoding="utf-8"))
    w, h = (1080, 1920) if a.reel else (1080, 1350)
    tpl = (ROOT / "templates" / "slide.html").read_text(encoding="utf-8")
    outdir = ROOT / "media" / f'{int(c["nomor"]):03d}'; outdir.mkdir(parents=True, exist_ok=True)
    slides = c["slides"]
    for i, s in enumerate(slides, 1):
        out = outdir / (f"reel-{i}.png" if a.reel else f"slide-{i}.png")
        shot(fill(tpl, s, w, h, i, len(slides), c.get("rubrik", ""), c.get("logo", "WOT")), str(out), w, h)
        print("ok", out.relative_to(ROOT))

if __name__ == "__main__":
    main()
