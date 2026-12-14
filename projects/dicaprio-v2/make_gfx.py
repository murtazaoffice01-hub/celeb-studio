"""Age-gap graphics for the DiCaprio video (the spine of the story).

    python projects/dicaprio-v2/make_gfx.py

Writes to assets/gfx/:
  chart_open.png   every relationship up to Camila (2022), the 25 line, Leo's age line
  chart_all.png    + Gigi (reported, dashed) + Vittoria (past the line, highlighted)
  score_<id>.png   scoreboard card per woman: LEO <age> · HER <age> · GAP, on a blurred photo
Ages come from birth dates (Wikipedia) and the dates in research.md.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from render_video import BLACK, BOLD, RED, cover, darken, font, shadowed  # noqa: E402

W, H = 2560, 1440        # drawn natively at 1440p (the edit renders at 2560x1440)
K = H / 1080


def S(v):
    return round(v * K)


OUT = HERE / "assets" / "gfx"
OUT.mkdir(parents=True, exist_ok=True)
LEO_BORN = 1974.86
GOLD = (255, 196, 0)

# name, born, start, end
GF = [
    ("GISELE", 1980.55, 1999.9, 2005.8),
    ("BAR", 1985.42, 2005.85, 2011.4),
    ("BLAKE", 1987.65, 2011.35, 2011.8),
    ("ERIN", 1989.17, 2011.95, 2012.85),
    ("TONI", 1992.51, 2013.4, 2014.95),
    ("KELLY", 1990.05, 2015.4, 2015.95),
    ("NINA", 1992.23, 2016.4, 2017.38),
    ("CAMILA", 1997.46, 2017.95, 2022.66),
]
GIGI = ("GIGI (REPORTED)", 1995.31, 2022.7, 2023.3)
VIT = ("VITTORIA", 1998.43, 2023.6, 2026.95)

X0, X1, Y0, Y1 = S(190), S(1780), S(860), S(200)          # plot box (y grows down)
T0, T1, A0, A1 = 1999.0, 2027.5, 17, 55


def px(t, a):
    return X0 + (t - T0) / (T1 - T0) * (X1 - X0), Y0 - (a - A0) / (A1 - A0) * (Y0 - Y1)


def background():
    top = Image.new("RGB", (1, 2))
    top.putpixel((0, 0), (30, 10, 16))
    top.putpixel((0, 1), (8, 8, 10))
    return top.resize((W, H), Image.BICUBIC)


def dashed(d, p0, p1, fill, width, dash=18, gap=12):
    width, dash, gap = S(width), S(dash), S(gap)
    (x0, y0), (x1, y1) = p0, p1
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    n, s = 0.0, True
    while n < L:
        m = min(L, n + (dash if s else gap))
        if s:
            d.line([(x0 + (x1 - x0) * n / L, y0 + (y1 - y0) * n / L),
                    (x0 + (x1 - x0) * m / L, y0 + (y1 - y0) * m / L)], fill=fill, width=width)
        n, s = m, not s


def chart(name, people, extra=()):
    img = background()
    d = ImageDraw.Draw(img)
    fl, fb, ft = font(BOLD, S(30)), font(BLACK, S(38)), font(BLACK, S(70))
    d.text((X0, S(60)), "THE AGE GAP LIST", font=ft, fill="white")
    d.text((X0 + S(4), S(140)), "LEO'S AGE  vs  HER AGE  ·  START TO SPLIT", font=fl, fill=(200, 200, 205))
    for a in range(20, 56, 5):
        x, y = px(T0, a)
        d.line([(X0, y), (X1, y)], fill=(48, 48, 54), width=S(1))
        d.text((X0 - S(70), y - S(18)), str(a), font=fl, fill=(150, 150, 156))
    for yr in range(2000, 2027, 5):
        x, _ = px(yr, A0)
        d.text((x - S(36), Y0 - S(44)), str(yr), font=fl, fill=(150, 150, 156))
    # the 25 line
    a0, a1 = px(T0, 25), px(T1, 25)
    dashed(d, a0, a1, RED, 5)
    d.rectangle([X1 - S(4), a0[1] - S(26), X1 + S(96), a0[1] + S(26)], fill=RED)
    d.text((X1 + S(10), a0[1] - S(21)), "25", font=fb, fill="white")
    # Leo's age
    pts = [px(t, t - LEO_BORN) for t in (1999.9, 2026.95)]
    d.line(pts, fill="white", width=S(8))
    d.text((pts[1][0] - S(150), pts[1][1] - S(62)), "LEO 52", font=fb, fill="white")
    d.text((pts[0][0] - S(10), pts[0][1] - S(96)), "LEO 25", font=fl, fill="white")
    # the women: labels in rows under the plot band, never overlapping
    rows = []
    for nm, born, s, e in list(people) + list(extra):
        col = GOLD if nm == "VITTORIA" else ((170, 170, 178) if "GIGI" in nm else (255, 92, 120))
        p0, p1 = px(s, s - born), px(e, e - born)
        if "GIGI" in nm:
            dashed(d, p0, p1, col, 12, 10, 8)
        else:
            d.line([p0, p1], fill=col, width=S(16))
        a_s, a_e = int(s - born), int(e - born)
        lab = f"{nm} {a_s}" if a_s == a_e else f"{nm} {a_s}-{a_e}"
        f = font(BOLD, S(26))
        l, t, r, b = f.getbbox(lab)
        w = r - l
        cx = (p0[0] + p1[0]) / 2
        if nm in ("VITTORIA",) or "GIGI" in nm:
            y = min(p0[1], p1[1]) - S(48) - (S(62) if "GIGI" in nm else 0)
            x = min(X1 - w, cx - w / 2)
            d.text((x, y), lab, font=f, fill=col)
            continue
        x = max(X0, cx - w / 2)
        row = 0
        while any(rr == row and not (x > xx1 + S(14) or x + w < xx0 - S(14)) for rr, xx0, xx1 in rows):
            row += 1
        rows.append((row, x, x + w))
        y = S(885) + row * S(34)
        d.line([(cx, max(p0[1], p1[1]) + S(10)), (cx, y - S(4))], fill=(90, 60, 70), width=S(2))
        d.text((x, y), lab, font=f, fill=col)
    img.save(OUT / name)
    print(name)


def score(sid, her, leo_age, her_age, gap, bg, note=""):
    im = Image.open(HERE / bg).convert("RGB")
    img = darken(cover(im, W, H).filter(ImageFilter.GaussianBlur(26 * K)), 0.38).convert("RGBA")
    d = ImageDraw.Draw(img)
    fn, fl, fg = font(BLACK, S(230)), font(BOLD, S(46)), font(BLACK, S(64))
    for cx, label, val, col in ((W * 0.3, "LEO", leo_age, (255, 255, 255)), (W * 0.7, her, her_age, GOLD if sid == "vit" else (255, 255, 255))):
        l, t, r, b = fn.getbbox(str(val))
        d.text((cx - (r - l) / 2 - l, S(300) - t), str(val), font=fn, fill=col)
        l, t, r, b = fl.getbbox(label)
        d.text((cx - (r - l) / 2 - l, S(210) - t), label, font=fl, fill=(220, 220, 225))
    txt = f"GAP: {gap}"
    l, t, r, b = fg.getbbox(txt)
    bw, bh = r - l + S(70), b - t + S(36)
    x0, y0 = W / 2 - bw / 2, S(640)
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=RED)
    d.text((x0 + S(35) - l, y0 + S(18) - t), txt, font=fg, fill="white")
    if note:
        l, t, r, b = fl.getbbox(note)
        d.text((W / 2 - (r - l) / 2 - l, S(800) - t), note, font=fl, fill=(230, 230, 235))
    img.convert("RGB").save(OUT / f"score_{sid}.png")
    print(f"score_{sid}.png")


if __name__ == "__main__":
    chart("chart_open.png", GF)
    chart("chart_all.png", GF, [GIGI, VIT])
    C = "assets/cards/"
    SCORES = [("gis", "GISELE", 30, 25, "ALMOST 6 YEARS", "gis.jpg", "AT THE SPLIT · 2005"),
         ("bar", "BAR", 36, 25, "ALMOST 11 YEARS", "bar.jpg", "AT THE SPLIT · 2011"),
         ("blake", "BLAKE", 36, 24, "ALMOST 13 YEARS", "blake_60m.jpg", "AT THE SPLIT · 2011"),
         ("erin", "ERIN", 37, 23, "14 YEARS", "erin.jpg", "AT THE SPLIT · 2012"),
         ("toni", "TONI", 40, 22, "ALMOST 18 YEARS", "toni_port.jpg", "AT THE SPLIT · 2014"),
         ("kelly", "KELLY", 41, 25, "15 YEARS", "kelly.jpg", "AT THE SPLIT · 2015"),
         ("nina", "NINA", 42, 25, "17 YEARS", "nina.jpg", "AT THE SPLIT · 2017"),
         ("cam", "CAMILA", 47, 25, "23 YEARS", "cam.jpg", "AT THE SPLIT · 2022"),
         ("vit", "VITTORIA", 48, 25, "ALMOST 24 YEARS", "vit.jpg", "DAY ONE · 2023"),
         ("vit2", "VITTORIA", 51, 28, "STILL TOGETHER", "vit2.jpg", "JUNE 2026")]
    for sid, her, la, ha, gap, bg, note in SCORES:
        if (HERE / C / bg).exists():
            score(sid, her, la, ha, gap, C + bg, note)
        else:
            print("missing card", bg)
