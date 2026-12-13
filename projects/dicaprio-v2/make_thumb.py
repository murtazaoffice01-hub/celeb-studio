"""Thumbnail 1280x720 (Nick Cannon v2 style): Leo right, girlfriend face circles with their age
at the split, a big "25" hook and THE AGE GAP LIST, Vittoria marked in gold.

    python projects/dicaprio-v2/make_thumb.py      -> thumbnail.jpg
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from render_video import BLACK, font  # noqa: E402

C = HERE / "assets" / "cards"
W, H = 1280, 720
RED, YEL, GOLD = (228, 22, 30), (255, 214, 0), (255, 190, 0)

# (card, centre x, centre y, square side) as fractions of the card's height
FACES = [("GISELE", "25", "gis_int.jpg", 0.42, 0.45, 0.7),
         ("BAR", "25", "bar.jpg", 0.5, 0.32, 0.62),
         ("BLAKE", "24", "blake_60m.jpg", 0.24, 0.6, 0.55),
         ("ERIN", "23", "erin.jpg", 0.4, 0.62, 0.72),
         ("TONI", "22", "toni_cannes.jpg", 0.5, 0.25, 0.42),
         ("KELLY", "25", "kelly.jpg", 0.5, 0.45, 0.85),
         ("NINA", "25", "nina.jpg", 0.5, 0.4, 0.8),
         ("CAMILA", "25", "cam_lacma.jpg", 0.42, 0.38, 0.72)]
VIT = ("VITTORIA", "28", "vit_cafe.jpg", 0.5, 0.3, 0.45)


def face(name, cx, cy, side, d):
    im = Image.open(C / name).convert("RGB")
    w, h = im.size
    s = side * h
    x0, y0 = cx * w - s / 2, cy * h - s / 2
    im = im.crop((round(x0), round(y0), round(x0 + s), round(y0 + s))).resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    out = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out


def ring(img, x, y, d, col, wdt):
    ImageDraw.Draw(img).ellipse([x - wdt, y - wdt, x + d + wdt, y + d + wdt], fill=col)


def outlined(d, xy, text, f, fill, stroke=8):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def main():
    # background: Leo on the right, dark left side
    leo = Image.open(C / "leo_60m.jpg").convert("RGB")
    lw, lh = leo.size
    leo = leo.crop((round(lw * 0.1), 0, round(lw * 0.8), lh))
    lw, lh = leo.size
    sc = H / lh * 1.0
    leo = leo.resize((round(lw * sc), round(lh * sc)), Image.LANCZOS)
    img = Image.new("RGB", (W, H), (14, 14, 16))
    img.paste(leo, (W - leo.width + 150, 0))
    grad = Image.new("L", (W, 1))
    for x in range(W):
        grad.putpixel((x, 0), max(0, min(255, int(255 * (1 - (x - 570) / 190)))))
    shade = Image.new("RGB", (W, H), (14, 14, 16))
    img = Image.composite(shade, img, grad.resize((W, H)))
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img)

    # hook
    outlined(d, (38, 6), "25", font(BLACK, 250), RED, 10)
    outlined(d, (360, 46), "AND", font(BLACK, 70), (255, 255, 255), 7)
    outlined(d, (360, 122), "DONE?", font(BLACK, 108), (255, 255, 255), 8)
    f = font(BLACK, 62)
    t = "THE AGE GAP LIST"
    l, tp, r, b = f.getbbox(t)
    d.rectangle([40, 290, 40 + r - l + 40, 290 + b - tp + 28], fill=YEL)
    d.text((60 - l, 304 - tp), t, font=f, fill=(0, 0, 0))

    # girlfriend circles, two rows, age under each
    dia, gap = 108, 14
    fa = font(BLACK, 30)
    for k, (nm, age, card, cx, cy, side) in enumerate(FACES):
        row, col = divmod(k, 4)
        x = 40 + col * (dia + gap)
        y = 400 + row * (dia + 50)
        ring(img, x, y, dia, (255, 255, 255), 5)
        img.alpha_composite(face(card, cx, cy, side, dia), (x, y))
        l, tp, r, b = fa.getbbox(age)
        bx = x + dia / 2 - (r - l) / 2 - 10
        d.rectangle([bx, y + dia - 14, bx + r - l + 20, y + dia - 14 + b - tp + 10], fill=RED)
        d.text((bx + 10 - l, y + dia - 9 - tp), age, font=fa, fill=(255, 255, 255))

    # Vittoria, bigger, gold ring + "28 ?"
    nm, age, card, cx, cy, side = VIT
    vd = 196
    vx, vy = 548, 448
    ring(img, vx, vy, vd, GOLD, 9)
    img.alpha_composite(face(card, cx, cy, side, vd), (vx, vy))
    fb = font(BLACK, 44)
    lab = "28 ?"
    l, tp, r, b = fb.getbbox(lab)
    bx = vx + vd / 2 - (r - l) / 2 - 14
    d.rectangle([bx, vy + vd - 22, bx + r - l + 28, vy + vd - 22 + b - tp + 14], fill=GOLD)
    d.text((bx + 14 - l, vy + vd - 15 - tp), lab, font=fb, fill=(0, 0, 0))
    # arrow from the list to her
    d.line([(520, 520), (548, 535)], fill=GOLD, width=8)

    img.convert("RGB").save(HERE / "thumbnail.jpg", quality=92)
    print("thumbnail.jpg")


if __name__ == "__main__":
    main()
