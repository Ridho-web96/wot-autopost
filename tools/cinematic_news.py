#!/usr/bin/env python3
"""Layout 'kartu berita': foto penuh, label kiri atas, ikon kanan atas, panel berbingkai ungu berisi
kategori + headline Anton + baris info, ditutup bar CTA solid. Palet ungu-ash + aksen mint.
Pemakaian: python tools/cinematic_news.py <folder foto> <folder keluar>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from cinematic import *

PURPLE = (104, 66, 196); PURPLE_D = (74, 42, 150)

def wrap(text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]

def photo_bg(photo, zoom=1.0, oy=0.0, ox=.5, amount=.22):
    im = cover_fit(photo, focus=(ox, .5)) if zoom == 1 else None
    if zoom != 1:
        s = max(W / photo.width, H / photo.height) * zoom
        p = photo.resize((round(photo.width * s), round(photo.height * s)), Image.LANCZOS)
        x = int((p.width - W) * ox); y = int((p.height - H) * oy); im = p.crop((x, y, x + W, y + H))
    g = np.asarray(grade(im, amount, 1.1), np.float32); ov = gradient((40, 18, 86), (90, 64, 160), (30, 12, 66)) / 255
    return g * (.80 + .30 * ov)

def pin_icon(size=64):
    L = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.ellipse((2, 2, size - 3, size - 3), outline=(255, 255, 255, 255), width=4)
    cx = size / 2; d.ellipse((cx - 11, 14, cx + 11, 36), fill=(255, 255, 255, 255)); d.polygon([(cx - 11, 30), (cx + 11, 30), (cx, 50)], fill=(255, 255, 255, 255))
    d.ellipse((cx - 4, 21, cx + 4, 29), fill=PURPLE + (255,)); return L

def build(photo, label, cat, headline, info, cta, top, zoom=1.0, oy=0, ox=.5, hsize=92):
    im = finish(photo_bg(photo, zoom, oy, ox))
    d = ImageDraw.Draw(im)
    d.text((54, 78), label, font=font(INTER, 36), fill=(255, 255, 255, 255), anchor="lm")
    im.alpha_composite(pin_icon(), (W - 54 - 64, 46))
    x0, x1, y1 = 48, W - 48, H - 96; bar = 118
    f = font(ANTON, hsize); lines = wrap(headline, f, x1 - x0 - 88)
    top = y1 - bar - (40 + 62 + len(lines) * hsize * 1.03 + 26 + 30 + 34)  # tinggi panel mengikuti isi
    # isi panel: blur + tint
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rounded_rectangle((x0, top, x1, y1), 28, fill=255)
    blur = im.filter(ImageFilter.GaussianBlur(7)); tint = Image.new("RGBA", (W, H), DEEP + (120,)); blur.alpha_composite(tint)
    im.paste(blur, (0, 0), mask)
    # bar CTA solid
    ImageDraw.Draw(im).rounded_rectangle((x0, y1 - bar, x1, y1), 28, fill=PURPLE_D + (255,))
    ImageDraw.Draw(im).rectangle((x0, y1 - bar, x1, y1 - bar + 30), fill=PURPLE_D + (255,))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, top, x1, y1), 28, outline=PURPLE + (255,), width=7)
    d.text((x0 + 44, y1 - bar / 2), cta, font=font(INTER, 34), fill=(255, 255, 255, 255), anchor="lm")
    for i in range(4): d.ellipse((x1 - 250 + i * 18, y1 - bar / 2 - 3, x1 - 244 + i * 18, y1 - bar / 2 + 3), fill=(255, 255, 255, 200))
    cx, cy = x1 - 74, y1 - bar / 2; d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=(255, 255, 255, 255))
    for i in (-14, 0, 14): d.ellipse((cx + i - 5, cy - 5, cx + i + 5, cy + 5), fill=PURPLE + (255,))
    # teks panel
    px = x0 + 44; y = top + 40
    d.text((px, y), cat, font=font(INTER, 34), fill=MINT + (255,)); y += 62
    for ln in lines:
        d.text((px, y), ln, font=f, fill=(255, 255, 255, 255)); y += hsize * 1.03
    d.text((px, y + 26), info, font=font(INTER, 30), fill=MIST + (255,))
    return im.convert("RGB")

if __name__ == "__main__":
    IN, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    ld = lambda n: Image.open(IN / n).convert("RGB"); L = "What's On Weekend"; CTA = "Cek detail di caption"
    TAG = "Tinggal pilih. Sisanya kami cek."
    build(ld("kart.png"), L, "Pilihan Mingguan", "CUKUP PILIH 1 DARI 5 INI UNTUK WEEKEND KELUARGA.", TAG, CTA, 0, 1.0, 0, .5, 86).save(OUT / "news-1-kart.png")
    build(ld("paint.png"), L, "Perkenalan Brand", "2 HARI LIBUR DI TANGERANG. KAMI CEK DULU, KAMU TINGGAL PILIH.", TAG, CTA, 0, 1.22, 1.0, .5, 92).save(OUT / "news-2-paintball.png")
    build(ld("climb.png"), "What's Family", "Review Ramah Anak", "KATANYA RAMAH ANAK. KAMI CEK SAMPAI TOILETNYA.", TAG, CTA, 0, 1.0, 0, .5, 104).save(OUT / "news-3-climb.png")
    build(ld("rope.png"), L, "Pilihan Mingguan", "5 PILIHAN WEEKEND BARU, TANPA 1 PUN ULANGAN DARI PEKAN LALU.", TAG, CTA, 0, 1.0, 0, .35, 96).save(OUT / "news-4-rope.png")
    print("selesai")
