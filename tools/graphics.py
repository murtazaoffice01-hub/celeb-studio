"""Story graphics for the edit: a family tree that fills in, quote cards, title cards.

    python tools/graphics.py <slug>          reads projects/<slug>/graphics.json

graphics.json:
    {"out": "assets/gfx",
     "tree": {"title": "THE NICK CANNON LIST",
              "center": {"name": "NICK CANNON", "img": "...jpg", "crop": [x0,y0,x1,y1]},
              "people": [{"name": "MARIAH CAREY", "sub": "2 KIDS", "img": "...", "crop": [...]}, ...]},
     "quotes": [{"id": "stern", "text": "She told me there was no tape.",
                 "by": "NICK CANNON · THE HOWARD STERN SHOW, 2012", "bg": "...jpg"}],
     "titles": [{"id": "list", "text": "THE NICK CANNON LIST", "sub": "IN ORDER. WITH RECEIPTS.", "bg": "...jpg"}]}

Paths are relative to the project folder. crop = fractions of the source image.
Writes 1920x1080 PNGs: tree_0.png (only the centre) ... tree_N.png (N people revealed),
quote_<id>.png, title_<id>.png. Use them in edit.json as {"img": ..., "mode": "full"}.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from render_video import BLACK, BOLD, RED, cover, darken, font, shadowed  # noqa: E402

W, H = 1920, 1080


def P(proj, rel) -> Path:
    """A project-relative path, normalised (Windows refuses long paths that still contain '..')."""
    import os
    return Path(os.path.normpath(proj / rel))


def _crop(im: Image.Image, c):
    if not c:
        return im
    x0, y0, x1, y1 = c
    return im.crop((round(im.width * x0), round(im.height * y0), round(im.width * x1), round(im.height * y1)))


def _face(proj: Path, p: dict, d: int) -> Image.Image:
    im = _crop(Image.open(P(proj, p["img"])).convert("RGB"), p.get("crop"))
    im = ImageOps.fit(im, (d, d), Image.LANCZOS, centering=(0.5, 0.35))
    mask = Image.new("L", (d, d), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, d - 1, d - 1], fill=255)
    out = Image.new("RGBA", (d + 16, d + 16), (0, 0, 0, 0))
    ring = Image.new("L", (d + 16, d + 16), 0)
    ImageDraw.Draw(ring).ellipse([0, 0, d + 15, d + 15], fill=255)
    out.paste((255, 255, 255, 255), (0, 0), ring)
    out.paste(im, (8, 8), mask)
    return out


def _slot(d: int) -> Image.Image:
    out = Image.new("RGBA", (d + 16, d + 16), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    dr.ellipse([0, 0, d + 15, d + 15], fill=(255, 255, 255, 60))
    dr.ellipse([8, 8, d + 7, d + 7], fill=(28, 28, 32, 255))
    f = font(BLACK, int(d * 0.5))
    l, t, r, b = f.getbbox("?")
    dr.text(((d + 16 - (r - l)) / 2 - l, (d + 16 - (b - t)) / 2 - t), "?", font=f, fill=(120, 120, 128))
    return out


def _backdrop(proj: Path, bg: str | None) -> Image.Image:
    if bg:
        im = Image.open(P(proj, bg)).convert("RGB")
        return darken(cover(im, W, H).filter(ImageFilter.GaussianBlur(28)), 0.32)
    top = Image.new("RGB", (1, 2))
    top.putpixel((0, 0), (34, 8, 14))
    top.putpixel((0, 1), (6, 6, 8))
    return top.resize((W, H), Image.BICUBIC)


def _center_text(d: ImageDraw.ImageDraw, cx: float, y: float, text: str, f, fill=(255, 255, 255)):
    l, t, r, b = f.getbbox(text)
    d.text((cx - (r - l) / 2 - l, y - t), text, font=f, fill=fill)


def tree(proj: Path, spec: dict, outdir: Path) -> None:
    people = spec["people"]
    n = len(people)
    back = _backdrop(proj, spec.get("bg"))
    d0 = ImageDraw.Draw(back)
    if spec.get("title"):
        _center_text(d0, W / 2, 46, spec["title"], font(BLACK, 54))
        d0.rectangle([W / 2 - 60, 118, W / 2 + 60, 124], fill=RED)
    cdia, pdia = 240, 224
    cx, cy = W / 2, 170 + cdia / 2 + 8
    xs = [W * (i + 0.5) / n for i in range(n)]
    py = 690
    top = cy + cdia / 2 + 66          # the line starts under the centre name
    bus = top + 40
    for k in range(n + 1):
        img = back.copy().convert("RGBA")
        d = ImageDraw.Draw(img)
        line = (255, 255, 255, 200)
        d.line([(cx, top), (cx, bus)], fill=line, width=5)
        d.line([(xs[0], bus), (xs[-1], bus)], fill=(255, 255, 255, 90), width=5)
        for i in range(n):
            col = line if i < k else (255, 255, 255, 70)
            if i < k:
                d.line([(cx, bus), (xs[i], bus)], fill=line, width=5)
            d.line([(xs[i], bus), (xs[i], py - pdia / 2 - 8)], fill=col, width=5)
        c = _face(proj, spec["center"], cdia)
        img.alpha_composite(shadowed(c), (round(cx - c.width / 2) - 8, round(cy - c.height / 2) - 8))
        _center_text(d, cx, cy + cdia / 2 + 22, spec["center"]["name"], font(BLACK, 30))
        for i, p in enumerate(people):
            face = _face(proj, p, pdia) if i < k else _slot(pdia)
            if i == k - 1:   # the newest one gets a red ring
                ring = Image.new("RGBA", (face.width + 16, face.height + 16), (0, 0, 0, 0))
                ImageDraw.Draw(ring).ellipse([0, 0, face.width + 15, face.height + 15], fill=RED)
                ring.alpha_composite(face, (8, 8))
                face = ring
            img.alpha_composite(shadowed(face), (round(xs[i] - face.width / 2) - 8, round(py - face.height / 2) - 8))
            if i < k:
                _center_text(d, xs[i], py + pdia / 2 + 30, p["name"], font(BLACK, 30))
                if p.get("sub"):
                    f = font(BOLD, 26)
                    l, t, r, b = f.getbbox(p["sub"])
                    bw, bh = r - l + 28, b - t + 16
                    x0, y0 = xs[i] - bw / 2, py + pdia / 2 + 78
                    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=RED)
                    d.text((x0 + 14 - l, y0 + 8 - t), p["sub"], font=f, fill="white")
        img.convert("RGB").save(outdir / f"tree_{k}.png")
    print(f"tree: {n + 1} frames")


def _wrap(text: str, f, max_w: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        nxt = (cur + " " + w).strip()
        if f.getbbox(nxt)[2] > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def quote(proj: Path, q: dict, outdir: Path) -> None:
    img = _backdrop(proj, q.get("bg")).convert("RGBA")
    f = font(BLACK, q.get("size", 66))
    lines = _wrap("“" + q["text"] + "”", f, 1300)
    lh = int(f.size * 1.22)
    fb = font(BOLD, 30)
    bw = 1460
    bh = 120 + lh * len(lines) + 70
    card = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=18, fill=(250, 248, 242, 255))
    d.rectangle([0, 0, 14, bh], fill=RED)
    y = 60
    for ln in lines:
        d.text((80, y), ln, font=f, fill=(18, 18, 18))
        y += lh
    d.text((80, y + 22), "— " + q["by"].upper(), font=fb, fill=(170, 20, 20))
    card = shadowed(card.rotate(q.get("rot", -1.2), expand=True, resample=Image.BICUBIC), off=10, blur=18)
    img.alpha_composite(card, (round(W / 2 - card.width / 2), round(H / 2 - card.height / 2)))
    img.convert("RGB").save(outdir / f"quote_{q['id']}.png")
    print(f"quote_{q['id']}.png")


def title(proj: Path, t: dict, outdir: Path) -> None:
    img = _backdrop(proj, t.get("bg")).convert("RGBA")
    d = ImageDraw.Draw(img)
    f = font(BLACK, t.get("size", 120))
    _center_text(d, W / 2, H / 2 - 110, t["text"], f)
    if t.get("sub"):
        fs = font(BOLD, 40)
        l, tt, r, b = fs.getbbox(t["sub"])
        bw, bh = r - l + 50, b - tt + 26
        x0, y0 = W / 2 - bw / 2, H / 2 + 50
        d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=RED)
        d.text((x0 + 25 - l, y0 + 13 - tt), t["sub"], font=fs, fill="white")
    img.convert("RGB").save(outdir / f"title_{t['id']}.png")
    print(f"title_{t['id']}.png")


def main(slug: str) -> None:
    proj = ROOT / "projects" / slug
    spec = json.loads((proj / "graphics.json").read_text(encoding="utf-8"))
    outdir = proj / spec.get("out", "assets/gfx")
    outdir.mkdir(parents=True, exist_ok=True)
    if spec.get("tree"):
        tree(proj, spec["tree"], outdir)
    for q in spec.get("quotes", []):
        quote(proj, q, outdir)
    for t in spec.get("titles", []):
        title(proj, t, outdir)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
