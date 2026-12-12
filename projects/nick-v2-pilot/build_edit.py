"""Line-by-line edit for the Nick Cannon v2 pilot: every shot is pinned to the words it shows.

    python projects/nick-v2-pilot/build_edit.py     (after tools/program.py nick-v2-pilot)

A shot starts on a phrase (searched forward from the previous shot). "sync": true on a soundbite
shot plays the clip from the moment that word is spoken in the source, so lips match the voice.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from auto_edit import find as _find, norm  # noqa: E402

words = json.loads((HERE / "out" / "words.json").read_text(encoding="utf-8"))
toks = [w["w"] for w in words]
ntoks = [norm(t) for t in toks]


def find(_t, phrase, start=0):
    return _find(ntoks, phrase, start)
A = "../nick-cannon-list/assets/"
TR = A + "v2/WR-wo2hHMig.mp4"
TR_C = [0.02, 0.08, 0.92, 0.98]            # Netflix bug top-right
CHR = A + "v2/KFbPnbA55M4.mp4"
CHR_C = [0.22, 0.0, 0.78, 0.9]              # vertical podcast in the middle
N07 = A + "v2/y9mDcpQWkkE.mp4"
N07_C = [0.1, 0.0, 0.9, 0.8]                # burned-in name bar at the bottom
MV07_C = [0.1, 0.06, 0.9, 0.86]
LDC = A + "real/pYh6aNsS0fE.mp4"
LDC_C = [0.0, 0.0, 0.86, 0.86]              # WB bug bottom-right
DRUM = A + "v2/LCel5idVuZg.mp4"
DRUM_C = [0.13, 0.13, 0.87, 0.87]   # letterboxed VHS transfer
KIM = A + "v2/CZAWweWhLDY.mp4"
SPL = A + "v2/0fPt8j_Gbvg.mp4"
# Selita: runway footage is lingerie, so only face close-up stills from it (assets/stills/sel_*.jpg)
AP = A + "v2/h3fN_AZ9EVM.mp4"
AP_C = [0.0, 0.1, 0.9, 1.0]
BYE = A + "real/UqfLVDIZcP8.mp4"
CARD = A + "cards/"
ST = "assets/stills/"
GFX = "assets/gfx/"

ZIN, ZOUT = [1.0, 1.06], [1.07, 1.0]
shots, last = [], 0
rot = iter([-2.5, 2.0, -1.8, 2.4, -2.2, 1.6, -2.0, 2.2, -1.6, 2.0] * 5)


def shot(phrase, bg, ov=(), **kw):
    global last
    i = 0 if not shots else find(toks, phrase, last + (1 if shots else 0))
    last = i
    bg = dict(bg)
    if kw.pop("sync", False):
        w = words[i]
        assert "src_t" in w, f"'{phrase}' is not inside a soundbite"
        bg["start"] = round(w["src_t"] - 0.05, 3)
    if "img" in bg and bg.get("mode") == "card":
        bg.setdefault("rot", next(rot))
    bg.setdefault("zoom", ZIN if len(shots) % 2 == 0 else ZOUT)
    s = {"at": i, "bg": bg, **kw}
    if ov:
        s["overlays"] = [dict(o, at=find(toks, o["at"], i)) if isinstance(o.get("at"), str) else dict(o)
                         for o in ov]
    shots.append(s)


def vid(path, start, crop=None, **kw):
    return {"vid": path, "start": start, **({"crop": crop} if crop else {}), **kw}


def card(path, **kw):
    return {"img": path, "mode": "card", **kw}


def full(path, **kw):
    return {"img": path, "mode": "full", "zoom": [1.0, 1.0], "pop": False, **kw}


def src(text):
    return {"kind": "src", "text": text}


def tag(text, at):
    return {"kind": "stamp", "text": text, "at": at, "size": 58, "box": "#E0161E", "pos": "lower"}


def date(text, at=None):
    return {"kind": "date", "text": text, **({"at": at} if at else {})}


def lower(title, sub, at):
    return {"kind": "lower", "title": title, "sub": sub, "at": at}


NETFLIX = src("Netflix · Raising the Cannons (2026)")

# ---- cold open
shot("I have", vid(TR, 8.75, TR_C), [NETFLIX])                          # Nick on the sofa, shrugging
shot("six women and", vid(TR, 18.1, TR_C), [NETFLIX])                  # split screen: Nick with different women
shot("twelve children", full(GFX + "tree_0.png", zoom=[1.0, 1.04]), cut=True)   # empty tree, kids never shown
shot("And five of those", vid(A + "v2/9ypQQ0DN-ec.mp4", 14.0, [0.05, 0.1, 0.85, 0.9]), [date("2022", "five")])
for k, name in enumerate(["Mariah Carey", "Brittany Bell", "Abby De La Rosa", "Alyssa Scott", "Bre Tiesi", "LaNisha Cole"]):
    shot(name, full(GFX + f"tree_{k + 1}.png"), cut=True)
shots[-6]["cut"] = False
shot("And now Netflix", vid(TR, 54.0, TR_C), [NETFLIX])                # Bre and Nick on the sofa
shot("My ego", vid(TR, 57.27, TR_C), [NETFLIX], sync=True)            # Nick at the window, the real moment
shot("from Mariah", vid(BYE, 119.9, [0.03, 0.03, 0.97, 0.97]))        # Mariah and Nick, Bye Bye video (2008)
shot("Nick Cannon was Mariah", card(CARD + "cnn_gown.jpg"))
shot("And before Mariah", card(CARD + "love_nc.jpg"))
shot("there was a list", card(ST + "selita_nick.jpg"))
shot("This is a world", vid(TR, 82.46, TR_C), [NETFLIX], sync=True)
shot("So let's go through", full(GFX + "title_list.png", zoom=[1.0, 1.04]), flash=True)

# ---- Christina Milian
shot("2002", vid(DRUM, 19.5, DRUM_C), [date("2002"), lower("NICK CANNON", "Age 22", "Nick")], flash=True)
shot("and then he lands", vid(DRUM, 96.0, DRUM_C))
shot("A year later", vid(LDC, 55.2, LDC_C), [date("2003")])
shot("his love interest", vid(LDC, 51.0, LDC_C), [lower("CHRISTINA MILIAN", "Singer & actress", "Christina")])
shot("Off screen", card(CARD + "love_nc.jpg"))
shot("And years later", vid(CHR, 71.0, CHR_C, fit=True), [date("2019")])
shot("One time", vid(CHR, 0, CHR_C, fit=True), [src("Christina Milian · 2019")], sync=True)
shot("She was away", vid(CHR, 72.2, CHR_C, fit=True))
shot("So I was like", vid(CHR, 0, CHR_C, fit=True), [src("Christina Milian · 2019")], sync=True)
shot("And Nick's reaction", vid(N07, 38.0, MV07_C), [date("2007")])
shot("I would say", vid(N07, 0, N07_C), [src("Nick Cannon · 2007 interview")], sync=True)
shot("But I still", vid(N07, 0, N07_C), [src("Nick Cannon · 2007 interview")], sync=True, cut=True)
shot("Fast forward", card(CARD + "e_glasses.jpg"), [date("2023")])
shot("Christina is the one", card(CARD + "love_c.jpg"), [tag("1 WOMAN · 0 KIDS", "Woman number one")])

# ---- Kim Kardashian
shot("2006", vid(KIM, 1.0, [0.04, 0.04, 0.96, 0.96]), [date("2006")], flash=True)
shot("and the woman", vid(KIM, 57.0, [0.04, 0.04, 0.96, 0.96]), [lower("KIM KARDASHIAN", "Hyde, Hollywood", "Kim")])
shot("And on Howard Stern", card(CARD + "zo_check.jpg"), [date("2012")])
shot("Quote", full(GFX + "quote_stern.png", zoom=[1.0, 1.03]))
shot("Two years later", vid(SPL, 41.6, [0.04, 0.04, 0.96, 0.96]), [date("2014")])
shot("he brought Kim", vid(SPL, 30.0, [0.04, 0.04, 0.96, 0.96]))
shot("Mariah Carey doesn't", full(GFX + "quote_headline.png", zoom=[1.0, 1.03]))
shot("Woman number two", card(ST + "kim_nick_car.jpg"), [tag("2 WOMEN · 0 KIDS", "Woman number two")])

# ---- Selita Ebanks
shot("Then early 2007", card(ST + "sel_a.jpg"), [date("2007")], flash=True)
shot("Victoria's Secret model", card(ST + "sel_b.jpg"), [lower("SELITA EBANKS", "Victoria's Secret model", "Selita")])
shot("A few months later", card(ST + "selita_nick2.jpg"), [date("MAY 7, 2007", "May")])
shot("The giant MTV", full(GFX + "title_marry.png", zoom=[1.0, 1.05]))
shot("A twelve", card(ST + "selita_nick.jpg"))
shot("A party", vid(N07, 20.0, MV07_C))
shot("Five months later", card(ST + "sel_d.jpg"), [date("OCT 2007")])
shot("Her rep", card(ST + "sel_c.jpg"))
shot("But Selita put", full(GFX + "quote_selita.png", zoom=[1.0, 1.03]))
shot("Woman number three", card(ST + "selita_nick2.jpg"), [tag("3 WOMEN · 1 RING · 0 KIDS", "Woman number three")])
shot("And less than seven", vid(AP, 33.0, AP_C), [date("2008")])
shot("Nick Cannon married", vid(BYE, 120.0, [0.03, 0.03, 0.97, 0.97], zoom=[1.0, 1.08]), flash=True)

edit = {
    "size": [1920, 1080], "fps": 30, "style": "hiphop", "look": "natural",
    "captions": {"show": False}, "transition": 0.35, "cut_lead": 0.05, "tail": 1.8,
    "music": {"file": A + "audio/music_backthen.mp3", "start": 0, "volume": 0.09},
    "shots": shots,
}
(HERE / "edit.json").write_text(json.dumps(edit, indent=1), encoding="utf-8")
print(f"{len(shots)} shots")
for a, b in zip(shots, shots[1:] + [None]):
    t0 = words[a["at"]]["start"]
    t1 = words[b["at"]]["start"] if b else words[-1]["end"]
    flag = "  <-- short" if t1 - t0 < 1.0 else ""
    print(f'{t0:6.1f} {t1 - t0:4.1f}s  {" ".join(toks[a["at"]:a["at"] + 4])[:40]:40s} {a["bg"].get("vid", a["bg"].get("img", ""))[-28:]}{flag}')
