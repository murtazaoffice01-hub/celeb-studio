"""Render a fast-paced faceless video, cut on the spoken word.

Inputs (all inside projects/<slug>/):
    edit.json           the edit: shots, overlays, captions map, music, sfx
    out/voiceover.mp3   from tools/voiceover.py
    out/words.json      word timings from tools/voiceover.py

Every shot and overlay is anchored to a WORD INDEX in words.json ("at": 40 means "when the
narrator says word 40"), so pictures, names, years and numbers land exactly on the word.
Run `python tools/render_video.py <slug> --words` to print the numbered words.

Output: projects/<slug>/out/video.mp4 (edit "size", default 1920x1080; 30 fps, H.264 + AAC)

edit.json shot fields
    at        word index where the shot starts (first shot always starts at 0s)
    bg        {"img": path, "mode": "fit"|"card"|"full", "focus": [x,y], "zoom": [z0,z1],
               fit (default) = whole photo centred on a blurred copy of itself, never cropped;
               "full" crops edge-to-edge and is only honoured for landscape photos;
               photo shots zoom at most 1.06 so faces are never cut
               "side": "left"|"center"|"right", "blur": r, "dark": 0..1, "bw": bool}
              {"vid": path, "start": sec, "reverse": bool, "dark": 0..1, "bw": bool,
               "crop": [x0,y0,x1,y1] fractions (reframe out channel logos / news-frame borders),
               "fit": true (show the cropped picture whole on a blurred copy), "zoom": [z0,z1],
               "print": true (low-res source: a small white-border print, never stretched
               full-screen; "rot" degrees tilt)}
              {"split": [pathA, pathB], "focus": [[x,y],[x,y]]}
              {"color": "#hex"}           gradient card
              card photos pop in (scale up with a small overshoot); "pop": false turns it off
    cut       true = hard cut into this shot (default is a crossfade of edit "transition" s)
    flash     white flash on the cut
    sfx       "whoosh" | "impact" (names from edit.json "sfx")
    overlays  list of:
              {"kind": "stamp", "text", "at", "until", "size", "color", "box", "rot", "shake",
               "pos": "center"|"top"|"upper"|"lower" or "xy": [x,y], "tag": "small label"}
              {"kind": "counter", "value", "prefix", "at", "tag", "color", "count_s"}
              {"kind": "lower", "title", "sub", "at"}
              {"kind": "date", "text", "at"}   small year tag, top-left
              {"kind": "src", "text", "at"}    small source label, bottom-right (soundbites)
              {"kind": "vs"}
    glitch    RGB-split glitch for 3 frames on the cut (hip-hop style)

edit.json top-level
    style       "hiphop" (default): no pop/flash, overlays fade+slide in, punchier voice.
                "pop": the old bouncy style.
    look        "natural" (default): real colours, no grain, no glitch, no zoom punch, light
                vignette: real footage looks real (the creator said grain + glitch looked "AI").
                "gritty": dark contrasty grade, film grain, glitch cuts, punch-in.
    music       {"file", "start", "volume", "cuts": [[word_a, word_b], ...]}
                cuts = the beat drops out between those words (hip-hop "stop" before a reveal)
    sfx         {"name": file}; sfx_volume {"name": v}; sfx_tempo {"name": 0.5..1}
    transition  crossfade seconds between shots (default 0.45; 0 = hard cuts)
    captions    {"show": false} hides the word captions
    size        [W, H] output size (default [1920, 1080]); overlays, borders and blurs scale
                with H/1080, so [2560, 1440] gives a true 1440p render
    crf         x264 quality (default 19; ~17 for 1440p uploads)
    card_max_up how far a small photo may be enlarged as a print card (default 1.8; 1.5 keeps
                low-res stills small and sharp)
"""
from __future__ import annotations

import argparse
import functools
import json
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = shutil.which("ffmpeg") or sys.exit("ffmpeg not found. Run: python tools/check_setup.py")
FONT_DIRS = [Path("C:/Windows/Fonts"), ROOT / "assets" / "fonts",
             Path("/usr/share/fonts/truetype/dejavu"), Path("/Library/Fonts")]
IMPACT = ("impact.ttf", "Impact.ttf", "Anton-Regular.ttf", "DejaVuSans-Bold.ttf")
BLACK = ("ariblk.ttf", "Arial Black.ttf", "DejaVuSans-Bold.ttf")
BOLD = ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf")
YELLOW, RED, WHITE = "#FFE600", "#FF2B2B", "#FFFFFF"
POS = {"center": (0.5, 0.45), "top": (0.5, 0.16), "upper": (0.5, 0.3), "lower": (0.5, 0.64)}

W, H, FPS = 1920, 1080, 30
K = 1.0  # overlay / border scale = H / 1080
CARD_MAX_UP = 1.8


def ks(v: float) -> int:
    return max(1, round(v * K))


def P(proj, rel) -> Path:
    """A project-relative path, normalised (Windows refuses long paths that still contain '..')."""
    import os
    return Path(os.path.normpath(proj / rel))


@functools.lru_cache(maxsize=None)
def font(names: tuple, size: int) -> ImageFont.FreeTypeFont:
    for n in names:
        for d in FONT_DIRS:
            if (d / n).exists():
                return ImageFont.truetype(str(d / n), size)
    return ImageFont.load_default(size)


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- backgrounds
def cover(im: Image.Image, w: int, h: int, focus=(0.5, 0.4)) -> Image.Image:
    s = max(w / im.width, h / im.height)
    r = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x = min(max(0, round(r.width * focus[0] - w / 2)), r.width - w)
    y = min(max(0, round(r.height * focus[1] - h / 2)), r.height - h)
    return r.crop((x, y, x + w, y + h))


def darken(im: Image.Image, k: float) -> Image.Image:
    return Image.blend(im, Image.new("RGB", im.size), k) if k > 0 else im


def finish(im: Image.Image, bg: dict) -> Image.Image:
    if bg.get("blur"):
        im = im.filter(ImageFilter.GaussianBlur(bg["blur"]))
    if bg.get("bw"):
        im = ImageOps.grayscale(im).convert("RGB")
    if bg.get("tint"):
        im = Image.blend(im, Image.new("RGB", im.size, ImageColorRGB(bg["tint"])), 0.45)
    return darken(im, bg.get("dark", 0))


def fit_on_blur(im: Image.Image, w: int, h: int, frac=0.9, side="center") -> Image.Image:
    """The WHOLE photo, never cropped, centred on a blurred, darkened copy of itself."""
    back = darken(cover(im, w, h, (0.5, 0.4)).filter(ImageFilter.GaussianBlur(45 * K)), 0.55)
    s = min(w * frac / im.width, h * frac / im.height)
    fg = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    pad = ks(40)
    sh = Image.new("RGBA", (fg.width + 2 * pad, fg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([pad + ks(10), pad + ks(14), pad + fg.width + ks(10), pad + fg.height + ks(14)],
                                 fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(20 * K))
    sh.paste(fg, (pad, pad))
    cx = {"left": 0.32, "center": 0.5, "right": 0.68}[side] * w
    back.paste(sh, (round(cx - sh.width / 2), round(h / 2 - sh.height / 2)), sh)
    return back


def img_mode(im: Image.Image, bg: dict) -> str:
    """Photos are shown whole. "full" (edge-to-edge crop) only for real landscape images."""
    mode = bg.get("mode", "fit")
    if mode == "full" and im.width / im.height < 1.45:
        mode = "fit"
    if mode == "fit" and im.height < 800 * K:  # small photo: a tilted print card looks intentional
        mode = "card"
    return mode


def card_parts(im: Image.Image, bg: dict, CW: int, CH: int):
    """A photo as a tilted white-border print: (blurred background, print sprite, print centre)."""
    focus = bg.get("focus", (0.5, 0.35))
    back = darken(cover(im, CW, CH, focus).filter(ImageFilter.GaussianBlur(40 * K)), 0.5)
    fh = min(round(CH * 0.74), round(im.height * CARD_MAX_UP), round(CW * 0.66 * im.height / im.width))
    fg = im.resize((round(im.width * fh / im.height), fh), Image.LANCZOS)
    if fh > im.height * 1.15:   # upscaled photo: a light unsharp keeps it from looking soft
        fg = fg.filter(ImageFilter.UnsharpMask(radius=2 * K, percent=60, threshold=2))
    fg = ImageOps.expand(fg, border=ks(16), fill="white")
    sh = Image.new("RGBA", (fg.width + ks(80), fg.height + ks(80)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([ks(40), ks(40), ks(40) + fg.width, ks(40) + fg.height], fill=(0, 0, 0, 190))
    sh = sh.filter(ImageFilter.GaussianBlur(18 * K))
    sh.paste(fg, (ks(28), ks(28)))
    sh = sh.rotate(bg.get("rot", -2.5), expand=True, resample=Image.BICUBIC)
    cx = {"left": 0.3, "center": 0.5, "right": 0.7}[bg.get("side", "center")] * CW
    return back, sh, (cx, CH / 2)


def back_out(t: float) -> float:
    """0 -> 1 with a small overshoot (a print landing on the table)."""
    t = min(max(t, 0.0), 1.0) - 1
    return 1 + 2.2 * t ** 3 + 1.2 * t ** 2


def build_canvas(bg: dict, proj: Path) -> Image.Image:
    CW, CH = round(W * 1.25), round(H * 1.25)
    if "img" in bg:
        im = Image.open(P(proj, bg["img"])).convert("RGB")
        focus = bg.get("focus", (0.5, 0.35))
        mode = img_mode(im, bg)
        if mode == "full":
            return finish(cover(im, CW, CH, focus), bg)
        if mode == "fit":
            return finish(fit_on_blur(im, CW, CH, 0.86, bg.get("side", "center")), bg)
        back, sh, (cx, cy) = card_parts(im, bg, CW, CH)
        back = back.copy()
        back.paste(sh, (round(cx - sh.width / 2), round(cy - sh.height / 2)), sh)
        return finish(back, {k: v for k, v in bg.items() if k != "blur"})
    if "split" in bg:
        a = fit_on_blur(Image.open(P(proj, bg["split"][0])).convert("RGB"), CW // 2, CH, 0.86)
        b = fit_on_blur(Image.open(P(proj, bg["split"][1])).convert("RGB"), CW - CW // 2, CH, 0.86)
        c = Image.new("RGB", (CW, CH))
        c.paste(a, (0, 0))
        c.paste(b, (CW // 2, 0))
        ImageDraw.Draw(c).rectangle([CW // 2 - 6, 0, CW // 2 + 6, CH], fill=RED)
        return finish(c, bg)
    top = Image.new("RGB", (1, 2))
    top.putpixel((0, 0), ImageColorRGB(bg.get("color", "#1a0008")))
    top.putpixel((0, 1), (0, 0, 0))
    return finish(top.resize((CW, CH), Image.BICUBIC), bg)


def ImageColorRGB(hexstr: str):
    from PIL import ImageColor
    return ImageColor.getrgb(hexstr)


class Clip:
    """Streams frames of a video file, already scaled/cropped to W x H."""

    def __init__(self, path: Path, start: float, dur: float, reverse: bool, crop=None, fit=False,
                 prnt=False, rot=0.0):
        vf = ""
        x0, y0, x1, y1 = crop or (0, 0, 1, 1)
        if crop:  # [x0, y0, x1, y1] as fractions of the source frame
            vf = f"crop=iw*{x1 - x0:.4f}:ih*{y1 - y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f},"
        sw, shh = src_size(path)
        cw, ch = sw * (x1 - x0), shh * (y1 - y0)
        L = ":flags=lanczos"

        def sharp(scale):  # light unsharp only on upscaled sources
            return ",unsharp=5:5:0.55:5:5:0" if scale > 1.15 else ""
        if prnt:  # low-res source: a framed print on a blurred copy, never stretched full-screen
            ph = int(min(H * 0.66, max(ch * 2.0, H * 0.46))) // 2 * 2
            b = ks(14)
            vf += (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                   f"gblur=sigma={28 * K:.0f},eq=brightness=-0.2[bg];"
                   f"[b]scale=-2:{ph}{L}{sharp(ph / ch)},pad=iw+{2 * b}:ih+{2 * b}:{b}:{b}:white,"
                   f"format=rgba,pad=iw+4:ih+4:2:2:color=black@0,rotate={rot * 3.14159 / 180:.4f}:c=none:ow=rotw({rot * 3.14159 / 180:.4f}):"
                   f"oh=roth({rot * 3.14159 / 180:.4f})[fg];"
                   f"[bg][fg]overlay=(W-w)/2:(H-h)/2,format=rgb24,fps={FPS}")
        elif fit:   # the (cropped) picture whole, centred on a blurred copy of itself
            fw, fh = int(W * 0.9) // 2 * 2, int(H * 0.9) // 2 * 2
            vf += (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                   f"gblur=sigma={28 * K:.0f},eq=brightness=-0.13[bg];"
                   f"[b]scale={fw}:{fh}:force_original_aspect_ratio=decrease{L}{sharp(min(fw / cw, fh / ch))}[fg];"
                   f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS}")
        else:
            vf += (f"scale={W}:{H}:force_original_aspect_ratio=increase{L},crop={W}:{H}"
                   f"{sharp(max(W / cw, H / ch))},fps={FPS}")
        if reverse:
            vf += ",reverse"
        self.p = subprocess.Popen(
            [FFMPEG, "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur + 0.4:.3f}", "-i", str(path),
             "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = Image.new("RGB", (W, H))

    def next(self) -> Image.Image:
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.last = Image.frombytes("RGB", (W, H), b)
        return self.last

    def close(self):
        self.p.kill()


@functools.lru_cache(maxsize=None)
def src_size(path: Path) -> tuple[int, int]:
    r = subprocess.run([shutil.which("ffprobe") or "ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True).stdout.strip().split(",")
    return int(r[0]), int(r[1])


def view(canvas: Image.Image, zoom: float, cx: float, cy: float) -> Image.Image:
    CW, CH = canvas.size
    vw, vh = CW / zoom, CH / zoom
    cx = min(max(cx, vw / 2), CW - vw / 2)
    cy = min(max(cy, vh / 2), CH - vh / 2)
    if canvas.size == (W, H) and zoom == 1:
        return canvas
    return canvas.transform((W, H), Image.AFFINE,
                            (vw / W, 0, cx - vw / 2, 0, vh / H, cy - vh / 2),
                            Image.BICUBIC if K > 1 else Image.BILINEAR)


# ---------------------------------------------------------------- overlays
def shadowed(img: Image.Image, off=8, blur=10, alpha=170) -> Image.Image:
    out = Image.new("RGBA", (img.width + off + blur * 2, img.height + off + blur * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(img.getchannel("A").point(lambda a: a * alpha // 255))
    out.paste(sh, (blur + off, blur + off), sh)
    out = out.filter(ImageFilter.GaussianBlur(blur / 2))
    out.alpha_composite(img, (blur, blur))
    return out


def text_sprite(text, size, color=WHITE, box=None, rot=0, fonts=IMPACT, max_w=None):
    max_w = max_w or W * 0.88
    while True:
        f = font(fonts, size)
        sw = 0 if box else max(4, size // 14)
        l, t, r, b = f.getbbox(text, stroke_width=sw)
        if r - l <= max_w or size < 30:
            break
        size = int(size * 0.9)
    pad = int(size * 0.22) if box else sw + 4
    img = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if box:
        d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=int(size * 0.1), fill=box)
    d.text((pad - l, pad - t), text, font=f, fill=color, stroke_width=sw, stroke_fill="black")
    img = shadowed(img)
    return img.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else img


def lower_sprite(title, sub):
    ft, fs = font(BLACK, ks(46)), font(BOLD, ks(30))
    tw = ft.getbbox(title)[2]
    sw = fs.getbbox(sub.upper())[2] if sub else 0
    w, h = max(tw, sw) + ks(64), ks(118) if sub else ks(76)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, h], fill=(12, 12, 12, 225))
    d.rectangle([0, 0, ks(8), h], fill=RED)
    d.text((ks(30), ks(10)), title, font=ft, fill=WHITE)
    if sub:
        d.text((ks(31), ks(72)), sub.upper(), font=fs, fill=(235, 235, 235))
    return shadowed(img, off=ks(3), blur=ks(4), alpha=120)


def date_sprite(text):
    f = font(BLACK, ks(60))
    l, t, r, b = f.getbbox(text)
    w, h = r - l + ks(70), b - t + ks(34)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, h], fill=(8, 8, 8, 200))
    d.rectangle([0, 0, ks(10), h], fill=RED)
    d.text((ks(38) - l, ks(17) - t), text, font=f, fill=WHITE)
    return shadowed(img, off=ks(3), blur=ks(4), alpha=120)


def glitch(frame: Image.Image, k: int, rnd: random.Random) -> Image.Image:
    """RGB split + a few displaced slices; k = frame index into the glitch (0..2)."""
    from PIL import ImageChops
    amt = [26, 14, 6][k]
    r, g, b = frame.split()
    out = Image.merge("RGB", (ImageChops.offset(r, -amt, 0), g, ImageChops.offset(b, amt, 0)))
    for _ in range(3 - k):
        y = rnd.randrange(0, H - 80)
        hgt = rnd.randrange(12, 70)
        band = out.crop((0, y, W, y + hgt))
        out.paste(ImageChops.offset(band, rnd.choice([-1, 1]) * rnd.randrange(30, 90), 0), (0, y))
    return out


def vs_sprite():
    s = 230
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 6, s - 6, s - 6], fill=RED, outline=WHITE, width=10)
    f = font(IMPACT, 120)
    l, t, r, b = f.getbbox("VS")
    d.text(((s - (r - l)) / 2 - l, (s - (b - t)) / 2 - t), "VS", font=f, fill=WHITE)
    return shadowed(img)


# ---------------------------------------------------------------- captions
def caption_tokens(words, cmap):
    spans = {}
    for k, v in cmap.items():
        a, _, b = k.partition("-")
        spans[int(a)] = (int(b or a), v)
    toks, i = [], 0
    while i < len(words):
        if i in spans:
            j, text = spans[i]
        else:
            j, text = i, words[i]["w"]
        toks.append({"text": text.upper(), "start": words[i]["start"], "end": words[j]["end"]})
        i = j + 1
    return toks


def caption_groups(toks, max_words=3, gap=0.3):
    groups, cur = [], []
    for t in toks:
        if cur and (len(cur) >= max_words or t["start"] - cur[-1]["end"] > gap):
            groups.append(cur)
            cur = []
        cur.append(t)
    if cur:
        groups.append(cur)
    for n, g in enumerate(groups):
        nxt = groups[n + 1][0]["start"] if n + 1 < len(groups) else g[-1]["end"] + 0.4
        g_end = nxt if nxt - g[-1]["end"] < 0.6 else g[-1]["end"] + 0.25
        groups[n] = {"toks": g, "start": g[0]["start"], "end": g_end}
    return groups


@functools.lru_cache(maxsize=512)
def caption_sprite(texts: tuple, active: int, size=68):
    f = font(BLACK, size)
    sw = 10
    space = f.getbbox(" ")[2] + 6
    widths = [f.getbbox(t, stroke_width=sw)[2] for t in texts]
    total = sum(widths) + space * (len(texts) - 1)
    if total > W * 0.86:
        return caption_sprite.__wrapped__(texts, active, int(size * W * 0.86 / total))
    hgt = f.getbbox("AYgj", stroke_width=sw)[3] + 10
    img = Image.new("RGBA", (total + 20, hgt + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 10
    for i, (t, w) in enumerate(zip(texts, widths)):
        d.text((x, 4), t, font=f, fill=YELLOW if i == active else WHITE,
               stroke_width=sw, stroke_fill="black")
        x += w + space
    return shadowed(img, off=5, blur=6)


# ---------------------------------------------------------------- render
def src_sprite(text):
    """Small 'SOURCE' label for a real soundbite or clip, bottom-right."""
    f = font(BOLD, ks(26))
    l, t, r, b = f.getbbox(text.upper())
    w, h = r - l + ks(40), b - t + ks(22)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, h], fill=(10, 10, 10, 190))
    d.rectangle([w - ks(6), 0, w, h], fill=RED)
    d.text((ks(16) - l, ks(11) - t), text.upper(), font=f, fill=(240, 240, 240))
    return img


def paste_center(frame, spr, cx, cy, alpha=1.0, scale=1.0):
    if scale != 1.0:
        spr = spr.resize((max(1, round(spr.width * scale)), max(1, round(spr.height * scale))),
                         Image.BILINEAR)
    if alpha < 1.0:
        spr = spr.copy()
        spr.putalpha(spr.getchannel("A").point(lambda a: int(a * alpha)))
    frame.paste(spr, (round(cx - spr.width / 2), round(cy - spr.height / 2)), spr)


def render(slug: str, preview: bool = False, until: float | None = None, chunk: tuple[int, int] | None = None,
           assemble: int = 0) -> Path:
    global W, H, FPS, K, CARD_MAX_UP
    proj = ROOT / "projects" / slug
    edit = json.loads((proj / "edit.json").read_text(encoding="utf-8"))
    W, H = edit.get("size", [1920, 1080])
    K = H / 1080
    CARD_MAX_UP = edit.get("card_max_up", 1.8)
    FPS = edit.get("fps", 30)
    hiphop = edit.get("style", "hiphop") == "hiphop"
    gritty = edit.get("look", "natural") == "gritty"
    words = json.loads((proj / "out" / "words.json").read_text(encoding="utf-8"))
    D = words[-1]["end"] + edit.get("tail", 1.2)
    lead = edit.get("cut_lead", 0.05)

    def wt(i):  # time of word i
        return words[i]["start"]

    shots = edit["shots"]
    for n, s in enumerate(shots):
        s["t0"] = 0.0 if n == 0 else max(0.0, wt(s["at"]) - lead)
    for n, s in enumerate(shots):
        s["t1"] = shots[n + 1]["t0"] if n + 1 < len(shots) else D
        for ov in s.get("overlays", []):
            ov["t0"] = max(s["t0"], wt(ov["at"]) - 0.03) if "at" in ov else s["t0"]
            ov["t1"] = min(s["t1"], wt(ov["until"]) - 0.05) if "until" in ov else s["t1"]
            if ov["kind"] == "stamp":
                ov["spr"] = text_sprite(ov["text"], ks(ov.get("size", 150)), ov.get("color", WHITE),
                                        ov.get("box"), ov.get("rot", 0))
            elif ov["kind"] == "lower":
                ov["spr"] = lower_sprite(ov["title"], ov.get("sub", ""))
            elif ov["kind"] == "date":
                ov["spr"] = date_sprite(ov["text"])
            elif ov["kind"] == "src":
                ov["spr"] = src_sprite(ov["text"])
            elif ov["kind"] == "vs":
                ov["spr"] = vs_sprite()
            if ov.get("tag"):
                ov["tag_spr"] = text_sprite(ov["tag"], ks(30), WHITE, box=RED, fonts=BOLD)

    show_caps = edit.get("captions", {}).get("show", True)
    groups = caption_groups(caption_tokens(words, edit.get("captions", {}).get("map", {})),
                            edit.get("captions", {}).get("max_words", 3))

    vign = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vign).ellipse([-W * 0.25, -H * 0.35, W * 1.25, H * 1.35], fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(160 * K)).point(lambda v: int((255 - v) * (0.75 if gritty else 0.4)))
    black, white = Image.new("RGB", (W, H)), Image.new("RGB", (W, H), "white")

    out = proj / "out"
    tag = f"_until{int(until)}" if until else ""
    silent = out / f"_video_silent{tag}.mp4"
    nframes = int(min(D, until or D) * FPS)
    # parallel render: --chunk i/N renders one slice (cut on a shot start) to _part<i>.mp4,
    # --assemble N joins the slices and adds the audio
    bounds = None
    if chunk or assemble:
        n_ch = chunk[1] if chunk else assemble
        starts = sorted({round(x["t0"] * FPS) for x in shots})
        cuts = [0] + [min(starts, key=lambda f: abs(f - nframes * k / n_ch)) for k in range(1, n_ch)] + [nframes]
        bounds = cuts
    if chunk:
        silent = out / f"_part{chunk[0]}.mp4"
    # hip-hop look: crushed blacks, cool shadows / warm highlights, moving film grain
    grade = ("eq=contrast=1.12:saturation=0.82:gamma=0.96,"
             "colorbalance=rs=-0.04:bs=0.06:rh=0.05:bh=-0.04,noise=alls=9:allf=t")
    enc = subprocess.Popen(
        [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-"] + (["-vf", grade if gritty else "eq=contrast=1.03:saturation=1.02"]) +
        ["-c:v", "libx264", "-preset", "veryfast" if preview else "medium",
         "-crf", str(edit.get("crf", 19)), "-pix_fmt", "yuv420p", str(silent)],
        stdin=subprocess.PIPE) if not assemble else None
    xf_s = edit.get("transition", 0.45)          # crossfade seconds between shots (0 = hard cut)
    xf_n = max(0, int(round(xf_s * FPS)))
    last_base, xf_from = None, None
    cur, canvas, clip, pop_parts, src_canvas = None, None, None, None, None
    rnd = random.Random(7)
    t_start = time.time()
    f_a, f_b = 0, nframes
    if chunk:
        f_a, f_b = bounds[chunk[0]], bounds[chunk[0] + 1]
    for fi in range(max(0, f_a - 1), f_b) if not assemble else ():
        t = fi / FPS
        s = next(x for x in shots if x["t0"] <= t < x["t1"] or x is shots[-1])
        if s is not cur:
            late = max(0.0, t - s["t0"]) if fi == max(0, f_a - 1) else 0.0   # slice starts mid-shot
            xf_from = last_base if cur is not None else None
            if clip:
                clip.close()
            clip, canvas, cur = None, None, s
            bg = s["bg"]
            if "vid" in bg:
                clip = Clip(P(proj, bg["vid"]), bg.get("start", 0) + late, s["t1"] - s["t0"] + xf_s - late,
                            bg.get("reverse"),
                            bg.get("crop"), bg.get("fit", False), bg.get("print", False), bg.get("rot", 0.0))
            else:
                canvas = build_canvas(bg, proj)
                pop_parts = None
                if "img" in bg and bg.get("pop", True) and img_mode(
                        Image.open(P(proj, bg["img"])), bg) == "card":
                    im = Image.open(P(proj, bg["img"])).convert("RGB")
                    b0, spr0, c0 = card_parts(im, bg, *canvas.size)
                    pop_parts = (finish(b0, {k: v for k, v in bg.items() if k != "blur"}), spr0, c0)
        lf = int(round((t - s["t0"]) * FPS))
        prog = (t - s["t0"]) / max(0.001, s["t1"] - s["t0"])
        bg = s["bg"]
        punch_amt = 0.0 if not gritty else (0.03 if hiphop else 0.07)
        punch = 1 + punch_amt * max(0.0, 1 - lf / 6) if s.get("punch", True) else 1.0
        shake = [0.0, 0.0]
        for ov in s.get("overlays", []):
            k = int((t - ov["t0"]) * FPS)
            if ov.get("shake") and 0 <= k < 9:
                shake = [rnd.uniform(-1, 1) * 18 * K * (1 - k / 9), rnd.uniform(-1, 1) * 18 * K * (1 - k / 9)]
        if clip:
            src = finish(clip.next(), {"dark": bg.get("dark", 0), "bw": bg.get("bw"),
                                       "blur": bg.get("blur")})
            z0, z1 = bg.get("zoom", [1.0, 1.04])
            frame = view(src, punch * (z0 + (z1 - z0) * smooth(prog)), W / 2 + shake[0], H / 2 + shake[1])
        else:
            z0, z1 = bg.get("zoom", [1.0, 1.05])
            if "split" in bg or ("img" in bg and bg.get("mode", "fit") != "full"):
                # whole-photo shots: only a slow, gentle push, never a crop into the face
                z0, z1 = min(z0, 1.03), min(z1, 1.06)
            z = (z0 + (z1 - z0) * smooth(prog)) * punch
            px, py = bg.get("pan", [0, 0])
            CW, CH = canvas.size
            src_canvas = canvas
            POP_N = 11
            if pop_parts and lf < POP_N:   # the print pops in: scale up with a little overshoot
                b0, spr0, (pcx, pcy) = pop_parts
                k = back_out((lf + 1) / POP_N)
                sc = 0.62 + 0.38 * k
                sp = spr0.resize((max(1, round(spr0.width * sc)), max(1, round(spr0.height * sc))), Image.BILINEAR)
                a = min(1.0, (lf + 1) / 4)
                if a < 1:
                    sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
                src_canvas = b0.copy()
                src_canvas.paste(sp, (round(pcx - sp.width / 2), round(pcy - sp.height / 2)), sp)
            frame = view(src_canvas, z, CW / 2 + px * CW * 0.08 * prog + shake[0],
                         CH / 2 + py * CH * 0.08 * prog + shake[1])
        if frame is canvas or (not clip and frame is src_canvas) or (clip and frame is clip.last):
            frame = frame.copy()
        if xf_from is not None and lf < xf_n and not s.get("cut"):
            frame = Image.blend(xf_from, frame, smooth((lf + 1) / (xf_n + 1)))
        last_base = frame.copy()
        frame.paste(black, (0, 0), vign)

        for ov in s.get("overlays", []):
            if not (ov["t0"] <= t < ov["t1"]):
                continue
            k = (t - ov["t0"]) * FPS
            if hiphop:   # fade + slide up, no bounce
                pop, alpha = 1.0, min(1.0, (k + 1) / 7)
                rise = 26 * K * (1 - ease(k / 8))
            else:
                pop, alpha = 1 + 0.35 * (1 - ease(k / 5)), min(1.0, (k + 1) / 3)
                rise = 0
            cx, cy = ov.get("xy", POS.get(ov.get("pos", "center"), POS["center"]))
            cx, cy = cx * W + (shake[0] if ov.get("shake") else 0), cy * H + (shake[1] if ov.get("shake") else 0) + rise
            if ov["kind"] == "lower":
                spr = ov["spr"]
                x = (70 - 700 * (1 - ease(k / 9))) * K
                frame.paste(spr, (round(x), H - round((250 if not show_caps else 420) * K)), spr)
                continue
            if ov["kind"] == "src":
                spr = ov["spr"]
                if alpha < 1:
                    spr = spr.copy()
                    spr.putalpha(spr.getchannel("A").point(lambda a: int(a * alpha)))
                frame.paste(spr, (W - spr.width - ks(56), H - spr.height - ks(56)), spr)
                continue
            if ov["kind"] == "date":
                spr = ov["spr"]
                if alpha < 1:
                    spr = spr.copy()
                    spr.putalpha(spr.getchannel("A").point(lambda a: int(a * alpha)))
                frame.paste(spr, (ks(60), round(56 * K + rise)), spr)
                continue
            if ov["kind"] == "counter":
                v = ov["value"] * smooth((t - ov["t0"]) / ov.get("count_s", 0.7))
                spr = text_sprite(f'{ov.get("prefix", "")}{int(v):,}', ks(ov.get("size", 190)),
                                  ov.get("color", "#3CFF7A"))
                paste_center(frame, spr, cx, cy, alpha, pop if k < 5 else 1.0)
                spr_h = spr.height
            else:
                paste_center(frame, ov["spr"], cx, cy, alpha, pop if k < 5 else 1.0)
                spr_h = ov["spr"].height
            if ov.get("tag_spr"):
                paste_center(frame, ov["tag_spr"], cx, cy - spr_h / 2 - 22 * K, alpha)

        if s.get("flash") and lf < 4:
            frame = Image.blend(frame, white, [0.85, 0.55, 0.3, 0.12][lf])
        if s.get("glitch") and lf < 3 and gritty:
            frame = glitch(frame, lf, rnd)

        g = show_caps and next((g for g in groups if g["start"] - 0.03 <= t < g["end"]), None)
        if g:
            act = max((i for i, tk in enumerate(g["toks"]) if tk["start"] - 0.03 <= t), default=0)
            spr = caption_sprite(tuple(tk["text"] for tk in g["toks"]), act)
            frame.paste(spr, (round(W / 2 - spr.width / 2), H - 70 - spr.height), spr)

        if fi >= f_a:
            enc.stdin.write(frame.tobytes())
        if fi % 150 == 0:
            print(f"  frame {fi}/{nframes}  ({time.time() - t_start:.0f}s)", flush=True)
    if clip:
        clip.close()
    if enc:
        enc.stdin.close()
        enc.wait()
    if chunk:
        print(f"wrote {silent}  (frames {f_a}-{f_b}, {time.time() - t_start:.0f}s)")
        return silent
    if assemble:
        lst = out / "_parts.txt"
        lst.write_text("".join(f"file '_part{i}.mp4'\n" for i in range(assemble)), encoding="utf-8")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-c", "copy", str(silent)], check=True)

    # ---- audio: voice + ducked music + sfx on the cuts
    sfx_files = edit.get("sfx", {})
    events = {k: [] for k in sfx_files}
    for s in shots:
        if s.get("sfx") in events:
            events[s["sfx"]].append(max(0.0, s["t0"] - (0.18 if s["sfx"] == "whoosh" else 0.0)))
        for ov in s.get("overlays", []):
            if ov.get("sfx") in events:
                events[ov["sfx"]].append(ov["t0"])
    cmd = [FFMPEG, "-y", "-v", "error", "-i", str(silent), "-i", str(out / "voiceover.mp3")]
    music = edit.get("music")
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(P(proj, music["file"]))]  # loops under long videos
    st = "aresample=48000,aformat=channel_layouts=stereo"
    vfx = (",highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=3,"
           "acompressor=threshold=0.08:ratio=3.5:attack=4:release=90:makeup=1.6") if hiphop else ""
    fc = [f"[1:a]{st}{vfx},volume=1.1,apad,asplit=2[vo][vosc]"]
    mix = ["[vo]"]
    idx = 2
    if music:
        cuts = "".join(
            f",volume=0:enable='between(t,{wt(a) - 0.12:.3f},{wt(b) - 0.04:.3f})'"
            for a, b in music.get("cuts", []))
        fc.append(f"[2:a]{st},atrim={music.get('start', 0)}:{music.get('start', 0) + D},"
                  f"asetpts=PTS-STARTPTS,volume={music.get('volume', 0.22)}{cuts},afade=t=in:d=0.6,"
                  f"afade=t=out:st={D - 1.6:.2f}:d=1.6[mu0]")
        duck = music.get("duck", "threshold=0.015:ratio=9:attack=10:release=420")
        fc.append(f"[mu0][vosc]sidechaincompress={duck}[mu]")
        mix.append("[mu]")
        idx = 3
    else:
        fc.append("[vosc]anullsink")
    for name, times in events.items():
        if not times:
            continue
        cmd += ["-i", str(P(proj, sfx_files[name]))]
        vol = edit.get("sfx_volume", {}).get(name, 0.5)
        tempo = edit.get("sfx_tempo", {}).get(name)
        slow = f",atempo={tempo},afade=t=in:d=0.08" if tempo else ""
        labels = "".join(f"[{name}{n}]" for n in range(len(times)))
        fc.append(f"[{idx}:a]{st}{slow},volume={vol},asplit={len(times)}{labels}")
        for n, tm in enumerate(times):
            ms = int(tm * 1000)
            fc.append(f"[{name}{n}]adelay={ms}:all=1[{name}d{n}]")
            mix.append(f"[{name}d{n}]")
        idx += 1
    fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")  # YouTube loudness
    final = out / f"video{tag}.mp4"
    cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{min(D, until or D):.3f}", "-movflags", "+faststart", str(final)]
    subprocess.run(cmd, check=True)
    silent.unlink(missing_ok=True)
    print(f"wrote {final}  ({D:.1f}s, {nframes} frames, {time.time() - t_start:.0f}s)")
    return final


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--words", action="store_true", help="print numbered words and exit")
    ap.add_argument("--preview", action="store_true", help="faster, lower-quality encode")
    ap.add_argument("--until", type=float, help="render only the first N seconds (to out/video_untilN.mp4)")
    ap.add_argument("--chunk", help="i/N: render slice i of N (parallel render; then --assemble N)")
    ap.add_argument("--assemble", type=int, default=0, help="join N rendered slices and add the audio")
    a = ap.parse_args()
    if a.words:
        words = json.loads((ROOT / "projects" / a.slug / "out" / "words.json").read_text("utf-8"))
        print("  ".join(f"{i}:{w['w']}@{w['start']}" for i, w in enumerate(words)))
        return 0
    ch = tuple(int(x) for x in a.chunk.split("/")) if a.chunk else None
    render(a.slug, a.preview, a.until, ch, a.assemble)
    return 0


if __name__ == "__main__":
    sys.exit(main())
