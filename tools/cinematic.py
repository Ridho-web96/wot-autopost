#!/usr/bin/env python3
"""Cover sinematik ungu-ash: foto besar, teks di belakang subjek (cutout rembg), grading duotone,
grain, vignette, tab folder, polaroid miring. Dipakai untuk uji gaya; teks diambil dari brief.
Pemakaian: python tools/cinematic.py   (butuh: pillow numpy rembg; foto di --src, cutout dibuat otomatis)"""
import argparse, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1350
MINT, MIST, DEEP, MID, ASH = (140, 242, 200), (234, 228, 246), (36, 16, 70), (92, 62, 160), (183, 168, 214)
ANTON = str(ROOT / "templates/fonts/Anton-Regular.ttf"); INTER = str(ROOT / "templates/fonts/Inter-Variable.ttf")
rng = np.random.default_rng(7)

def font(p, s): return ImageFont.truetype(p, s)

def cover_fit(im, w=W, h=H, focus=(0.5, 0.5)):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * focus[0]); y = int((im.height - h) * focus[1]); return im.crop((x, y, x + w, y + h))

def gradient(top, mid, bot):
    t = np.linspace(0, 1, H)[:, None, None]
    a, b, c = (np.array(x, np.float32) for x in (top, mid, bot))
    g = np.where(t < .5, a + (b - a) * (t / .5), b + (c - b) * ((t - .5) / .5))
    return np.broadcast_to(g, (H, W, 3)).astype(np.float32)

def grade(im, amount=.62, contrast=1.12):
    """Duotone ungu dicampur dengan warna asli (amount = kekuatan ungu)."""
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    lum = (a @ np.array([.3, .59, .11], np.float32))[..., None]
    lum = np.clip((lum - .5) * contrast + .5, 0, 1)
    lo, mi, hi = (np.array(x, np.float32) / 255 for x in ((22, 8, 52), (110, 80, 180), (238, 230, 250)))
    duo = np.where(lum < .5, lo + (mi - lo) * (lum / .5), mi + (hi - mi) * ((lum - .5) / .5))
    out = a * (1 - amount) + duo * amount
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))

def vignette(arr, strength=.55):
    y, x = np.ogrid[:H, :W]; d = ((x - W / 2) / (W / 2)) ** 2 + ((y - H * .45) / (H / 2)) ** 2
    return arr * (1 - strength * np.clip(d - .25, 0, 1.2) / 1.2)[..., None]

def grain(arr, amt=9):
    n = rng.normal(0, amt, (H, W, 1)).astype(np.float32); return arr + n

def blotches(arr, amt=.10):
    low = rng.random((H // 90, W // 90)).astype(np.float32)
    b = np.asarray(Image.fromarray((low * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    return arr * (1 + (b[..., None] - .5) * amt * 2)

def finish(arr):
    arr = grain(blotches(vignette(arr)))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")

def text_layer(lines, size, x, y, colors, lead=.93, anchor="la", w=W):
    """lines: list teks; colors: warna per baris. Mengembalikan layer RGBA."""
    L = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); yy = y
    for t, c in zip(lines, colors):
        sz = min(size, int(size * (W - 2 * x) / max(font(ANTON, size).getlength(t), 1)))  # muat lebar kanvas
        d.text((x, yy), t, font=font(ANTON, sz), fill=c + (255,), anchor=anchor); yy += sz * lead
    return L

def prep_subject(path, scale_w, bottom, left=None, center=None):
    im = Image.open(path).convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())
    s = scale_w / im.width; im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    rgb = grade(im.convert("RGB"), .22, 1.08); im = Image.merge("RGBA", (*rgb.split(), im.getchannel("A").filter(ImageFilter.GaussianBlur(.8))))
    x = left if left is not None else int(center - im.width / 2); return im, (x, int(bottom - im.height))

def shadow(L, im, pos, blur=26, off=(0, 18), op=.6):
    a = Image.new("L", (W, H), 0); a.paste(im.getchannel("A"), (pos[0] + off[0], pos[1] + off[1]))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    sh = Image.new("RGBA", (W, H), DEEP + (0,)); sh.putalpha(a); return Image.alpha_composite(L, sh)

def polaroid(src, size, angle, cap=""):
    ph = cover_fit(src, size[0], size[1]); ph = grade(ph, .25, 1.05)
    card = Image.new("RGBA", (size[0] + 36, size[1] + 36 + 56), (252, 250, 255, 255)); card.paste(ph, (18, 18))
    if cap: ImageDraw.Draw(card).text((card.width // 2, card.height - 30), cap, font=font(INTER, 22), fill=(90, 70, 130, 255), anchor="mm")
    card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    a = card.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .5))
    sh = Image.new("RGBA", card.size, DEEP + (0,)); sh.putalpha(a); out = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    out.alpha_composite(sh, (36, 44)); out.alpha_composite(card, (20, 20)); return out

def folder_card(box, label, angle=0):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; pad = 50
    L = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((pad, pad + 34, pad + w, pad + h), 26, fill=MINT + (255,))
    d.rounded_rectangle((pad, pad, pad + 230, pad + 70), 20, fill=MINT + (255,))
    d.text((pad + 28, pad + 36), label, font=font(INTER, 26), fill=DEEP + (255,), anchor="lm")
    return L

def tab(label):
    f = font(INTER, 30); tw = int(f.getlength(label)) + 56
    L = Image.new("RGBA", (tw + 20, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((10, 40, 10 + tw, 100), 14, fill=MIST + (255,)); d.rounded_rectangle((10, 20, 74, 60), 10, fill=MIST + (255,))
    d.text((10 + tw / 2, 70), label, font=f, fill=DEEP + (255,), anchor="mm"); return L

def small(L, txt, xy, size=34, fill=MIST, wmax=None, weight=None):
    d = ImageDraw.Draw(L); f = font(INTER, size); d.text(xy, txt, font=f, fill=fill + (255,)); return L

def pill(txt, size=34):
    f = font(INTER, size); tw = int(f.getlength(txt)) + 72
    L = Image.new("RGBA", (tw, size + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, tw - 1, size + 35), 999, fill=MINT + (255,)); d.text((tw / 2, (size + 36) / 2), txt, font=f, fill=DEEP + (255,), anchor="mm"); return L

def base(photo, amount=.62, focus=(.5, .5), blur=0):
    im = cover_fit(photo, focus=focus)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    g = np.asarray(grade(im, amount), np.float32)
    ov = gradient((28, 10, 60), (66, 42, 128), (150, 130, 196)) / 255
    return g * (.55 + .45 * ov) * 1.0 * (1.0)

def comp(layers, bgarr):
    im = finish(bgarr)
    for l, pos in layers: im.alpha_composite(l, pos) if l.size != (W, H) else im.alpha_composite(l)
    return im.convert("RGB")
