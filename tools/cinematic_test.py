#!/usr/bin/env python3
"""4 cover uji gaya sinematik ungu-ash dari foto BSD Xtreme Park (teks = hook dari brief v3, hanya contoh gaya)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from cinematic import *

IN = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
ld = lambda n: Image.open(IN / n).convert("RGB")
cut = lambda n: Image.open(IN / n).convert("RGBA")

def aligned(photo, cutimg, focus=(.5, .5)):
    bg = cover_fit(photo, focus=focus); fg = cover_fit(cutimg, focus=focus); return bg, fg

def subject_layer(fg):
    rgb = grade(fg.convert("RGB"), .20, 1.08); return Image.merge("RGBA", (*rgb.split(), fg.getchannel("A").filter(ImageFilter.GaussianBlur(.7))))

def bgarr(bg, amount=.66):
    g = np.asarray(grade(bg, amount), np.float32); ov = gradient((30, 12, 70), (86, 58, 150), (170, 150, 214)) / 255
    return g * (.64 + .50 * ov)

def with_subject(bgim, textL, fg, extras):
    im = finish(bgim); im.alpha_composite(textL)
    s = subject_layer(fg); full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); full.alpha_composite(s)
    sh = shadow(Image.new("RGBA", (W, H), (0, 0, 0, 0)), full, (0, 0), 22, (0, 16), .55)
    im.alpha_composite(sh); im.alpha_composite(full)
    for l, pos in extras: im.alpha_composite(l, pos)
    return im.convert("RGB")

# 1. kart  (brief #2)
bg, fg = aligned(ld("kart.png"), cut("kart_cut.png"), (.5, .5))
T = text_layer(["CUKUP PILIH", "1 DARI 5 INI", "UNTUK WEEKEND", "KELUARGA."], 150, 54, 80, [MINT, (255, 255, 255), (255, 255, 255), (255, 255, 255)], .86)
ex = [(tab("What's On Weekend"), (50, 40))]
sub = Image.new("RGBA", (W, H), (0, 0, 0, 0)); small(sub, "Harga dan parkir sudah dicek", (64, 1236), 34); small(sub, "WOT", (64, 1286), 28)
im = with_subject(Image.fromarray(np.clip(bgarr(bg), 0, 255).astype(np.uint8)), T, fg, ex + [(pill("SIMPAN, PILIH SATU!"), (64, 1150)), (sub, (0, 0))])
im.save(OUT / "cover-1-kart.png")

# 2. paintball (brief #1)
bg, fg = aligned(ld("paint.png"), cut("paint_cut.png"), (.5, .5))
T = text_layer(["2 HARI LIBUR", "DI TANGERANG."], 215, 54, 80, [MINT, MINT], .92)
T2 = text_layer(["KAMI CEK DULU,", "KAMU TINGGAL PILIH."], 84, 58, 930, [(255, 255, 255), (255, 255, 255)], 1.0)
sub = Image.new("RGBA", (W, H), (0, 0, 0, 0)); small(sub, "Kota, 3 janji, 1 tagline: Tinggal pilih. Sisanya kami cek.", (64, 1250), 30); small(sub, "WOT", (64, 1296), 28)
pol = polaroid(ld("kart.png"), (230, 270), 8)
im = with_subject(Image.fromarray(np.clip(bgarr(bg), 0, 255).astype(np.uint8)), T, fg,
                  [(T2, (0, 0)), (tab("What's On Weekend"), (50, 40)), (pol, (790, 760)), (pill("FOLLOW DAN KIRIM KE PASANGANMU!", 30), (64, 1160)), (sub, (0, 0))])
im.save(OUT / "cover-2-paintball.png")

# 3. climb: full-bleed, teks di depan, kartu folder mint + polaroid  (brief #10)
bg = cover_fit(ld("climb.png"), focus=(.5, .35)); arr = bgarr(bg, .70)
im = finish(arr)
T = text_layer(["KATANYA", "RAMAH ANAK."], 230, 54, 560, [(255, 255, 255), MINT], .9)
T2 = text_layer(["KAMI CEK SAMPAI TOILETNYA."], 74, 58, 1010, [(255, 255, 255)], 1)
im.alpha_composite(T); im.alpha_composite(T2)
im.alpha_composite(tab("What's Family"), (50, 40))
im.alpha_composite(polaroid(ld("kart.png"), (210, 250), -9), (800, 90))
im.alpha_composite(polaroid(ld("paint.png"), (200, 240), 6), (770, 330))
sub = Image.new("RGBA", (W, H), (0, 0, 0, 0)); small(sub, "Kami cek toilet, stroller, dan area main di lapangan", (64, 1130), 30)
im.alpha_composite(sub); im.alpha_composite(pill("LAYAK MENURUTMU?!"), (64, 1190)); small(im, "WOT", (64, 1296), 28)
im.convert("RGB").save(OUT / "cover-3-climb.png")

# 4. rope: foto landscape sebagai pita miring + kartu folder + judul besar (brief #4)
canvas = gradient((30, 12, 66), (62, 36, 120), (150, 128, 196))
arr = blotches(canvas / 1, .12) ; base_im = finish(arr)
band = grade(cover_fit(ld("rope.png"), 1180, 700), .38, 1.1).convert("RGBA")
band = band.rotate(-3, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
m = band.getchannel("A")
a = m.filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * .55)); sh = Image.new("RGBA", band.size, DEEP + (0,)); sh.putalpha(a)
base_im.alpha_composite(sh, (-62, 120)); base_im.alpha_composite(band, (-70, 100))
T = text_layer(["5 PILIHAN", "WEEKEND BARU,"], 190, 54, 690, [MINT, (255, 255, 255)], .92)
T2 = text_layer(["TANPA 1 PUN ULANGAN", "DARI PEKAN LALU."], 88, 58, 1085, [(255, 255, 255), (255, 255, 255)], 1.0)
base_im.alpha_composite(T); base_im.alpha_composite(T2)
base_im.alpha_composite(tab("What's On Weekend"), (50, 40))
fc = folder_card((0, 0, 360, 140), "TIP WOT"); d = ImageDraw.Draw(fc)
d.text((50 + 24, 50 + 90), "Harga dan parkir sudah dicek", font=font(INTER, 24), fill=DEEP + (255,), anchor="lm")
base_im.alpha_composite(fc.rotate(5, expand=True, resample=Image.BICUBIC), (590, 470))
small(base_im, "WOT", (64, 1296), 28); base_im.alpha_composite(pill("SIMPAN!"), (770, 1262))
base_im.convert("RGB").save(OUT / "cover-4-rope.png")
print("selesai")
