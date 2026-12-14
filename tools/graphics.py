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
Writes 1920x1080 PNGs (or graphics.json "size", e.g. [2560, 1440]; everything scales): tree_0.png (only the centre) ... tree_N.png (N people revealed),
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
K = 1.0  # scale vs 1080p


def S(v: float) -> int:
    return round(v * K)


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
    b = S(8)
    out = Image.new("RGBA", (d + 2 * b, d + 2 * b), (0, 0, 0, 0))
    ring = Image.new("L", (d + 2 * b, d + 2 * b), 0)
    ImageDraw.Draw(ring).ellipse([0, 0, d + 2 * b - 1, d + 2 * b - 1], fill=255)
    out.paste((255, 255, 255, 255), (0, 0), ring)
    out.paste(im, (b, b), mask)
    return out


def _slot(d: int) -> Image.Image:
    e = S(8)
    out = Image.new("RGBA", (d + 2 * e, d + 2 * e), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    dr.ellipse([0, 0, d + 2 * e - 1, d + 2 * e - 1], fill=(255, 255, 255, 60))
    dr.ellipse([e, e, d + e - 1, d + e - 1], fill=(28, 28, 32, 255))
    f = font(BLACK, int(d * 0.5))
    l, t, r, b = f.getbbox("?")
    dr.text(((d + 2 * e - (r - l)) / 2 - l, (d + 2 * e - (b - t)) / 2 - t), "?", font=f, fill=(120, 120, 128))
    return out


def _backdrop(proj: Path, bg: str | None) -> Image.Image:
    if bg:
        im = Image.open(P(proj, bg)).convert("RGB")
        return darken(cover(im, W, H).filter(ImageFilter.GaussianBlur(28 * K)), 0.32)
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
        _center_text(d0, W / 2, S(46), spec["title"], font(BLACK, S(54)))
        d0.rectangle([W / 2 - S(60), S(118), W / 2 + S(60), S(124)], fill=RED)
    cdia, pdia = S(240), S(224)
    cx, cy = W / 2, S(170) + cdia / 2 + S(8)
    xs = [W * (i + 0.5) / n for i in range(n)]
    py = S(690)
    top = cy + cdia / 2 + S(66)          # the line starts under the centre name
    bus = top + S(40)
    lw, e = S(5), S(8)
    for k in range(n + 1):
        img = back.copy().convert("RGBA")
        d = ImageDraw.Draw(img)
        line = (255, 255, 255, 200)
        d.line([(cx, top), (cx, bus)], fill=line, width=lw)
        d.line([(xs[0], bus), (xs[-1], bus)], fill=(255, 255, 255, 90), width=lw)
        for i in range(n):
            col = line if i < k else (255, 255, 255, 70)
            if i < k:
                d.line([(cx, bus), (xs[i], bus)], fill=line, width=lw)
            d.line([(xs[i], bus), (xs[i], py - pdia / 2 - e)], fill=col, width=lw)
        c = _face(proj, spec["center"], cdia)
        img.alpha_composite(shadowed(c), (round(cx - c.width / 2) - e, round(cy - c.height / 2) - e))
        _center_text(d, cx, cy + cdia / 2 + S(22), spec["center"]["name"], font(BLACK, S(30)))
        for i, p in enumerate(people):
            face = _face(proj, p, pdia) if i < k else _slot(pdia)
            if i == k - 1:   # the newest one gets a red ring
                ring = Image.new("RGBA", (face.width + 2 * e, face.height + 2 * e), (0, 0, 0, 0))
                ImageDraw.Draw(ring).ellipse([0, 0, face.width + 2 * e - 1, face.height + 2 * e - 1], fill=RED)
                ring.alpha_composite(face, (e, e))
                face = ring
            img.alpha_composite(shadowed(face), (round(xs[i] - face.width / 2) - e, round(py - face.height / 2) - e))
            if i < k:
                _center_text(d, xs[i], py + pdia / 2 + S(30), p["name"], font(BLACK, S(30)))
                if p.get("sub"):
                    f = font(BOLD, S(26))
                    l, t, r, b = f.getbbox(p["sub"])
                    bw, bh = r - l + S(28), b - t + S(16)
                    x0, y0 = xs[i] - bw / 2, py + pdia / 2 + S(78)
                    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=RED)
                    d.text((x0 + S(14) - l, y0 + S(8) - t), p["sub"], font=f, fill="white")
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
    f = font(BLACK, S(q.get("size", 66)))
    lines = _wrap("“" + q["text"] + "”", f, S(1300))
    lh = int(f.size * 1.22)
    fb = font(BOLD, S(30))
    bw = S(1460)
    bh = S(120) + lh * len(lines) + S(70)
    card = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=S(18), fill=(250, 248, 242, 255))
    d.rectangle([0, 0, S(14), bh], fill=RED)
    y = S(60)
    for ln in lines:
        d.text((S(80), y), ln, font=f, fill=(18, 18, 18))
        y += lh
    d.text((S(80), y + S(22)), "— " + q["by"].upper(), font=fb, fill=(170, 20, 20))
    card = shadowed(card.rotate(q.get("rot", -1.2), expand=True, resample=Image.BICUBIC), off=S(10), blur=S(18))
    img.alpha_composite(card, (round(W / 2 - card.width / 2), round(H / 2 - card.height / 2)))
    img.convert("RGB").save(outdir / f"quote_{q['id']}.png")
    print(f"quote_{q['id']}.png")


def title(proj: Path, t: dict, outdir: Path) -> None:
    img = _backdrop(proj, t.get("bg")).convert("RGBA")
    d = ImageDraw.Draw(img)
    f = font(BLACK, S(t.get("size", 120)))
    _center_text(d, W / 2, H / 2 - S(110), t["text"], f)
    if t.get("sub"):
        fs = font(BOLD, S(40))
        l, tt, r, b = fs.getbbox(t["sub"])
        bw, bh = r - l + S(50), b - tt + S(26)
        x0, y0 = W / 2 - bw / 2, H / 2 + S(50)
        d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=RED)
        d.text((x0 + S(25) - l, y0 + S(13) - tt), t["sub"], font=fs, fill="white")
    img.convert("RGB").save(outdir / f"title_{t['id']}.png")
    print(f"title_{t['id']}.png")


def main(slug: str) -> None:
    global W, H, K
    proj = ROOT / "projects" / slug
    spec = json.loads((proj / "graphics.json").read_text(encoding="utf-8"))
    W, H = spec.get("size", [1920, 1080])
    K = H / 1080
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
