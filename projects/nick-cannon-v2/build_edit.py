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


# ---- Mariah
R = A + "real/"
V2 = A + "v2/"
TV1_C = [0.03, 0.0, 0.83, 0.8]
ABC_C = [0.08, 0.0, 0.76, 0.68]
BC_C = [0.22, 0.02, 0.92, 0.72]
DB_C = [0.25, 0.05, 0.88, 0.69]
ZO_C = [0.215, 0.095, 0.855, 0.735]
BRIT = V2 + "CXi2EZ1jF_U.mp4"
BRIT_C = [0.0, 0.0, 0.85, 0.85]
ALY = V2 + "9ypQQ0DN-ec.mp4"
ALY_C = [0.05, 0.1, 0.85, 0.9]
LAN = V2 + "CvL_oUwbdHg.mp4"
LAN_C = [0.13, 0.02, 0.8, 0.82]
BYE_C = [0.03, 0.03, 0.97, 0.97]
SHAY = V2 + "toGHTTAO6bg.mp4"
SHAY_C = [0.05, 0.0, 0.93, 0.88]
REV = V2 + "e8cX9PRH9tw.mp4"
REV_C = [0.05, 0.1, 0.85, 0.9]
BREI = V2 + "KNpczu1fJ68.mp4"
BREI_C = [0.12, 0.0, 0.88, 0.76]


def money(value, tag_text, at):
    return {"kind": "counter", "value": value, "prefix": "$", "at": at, "tag": tag_text, "size": 150}


shot("Now rewind to 2005", vid(R + "u7Fy13bEykM.mp4", 9.0, TV1_C), [date("2005")], flash=True)
shot("according to Mariah", card(CARD + "et_mariah.jpg"))
shot("spoke it into existence", vid(R + "u7Fy13bEykM.mp4", 44.0, TV1_C))
shot("Then nothing happened", vid(BYE, 208.0, BYE_C))
shot("Until 2008", vid(BYE, 101.0, BYE_C), [date("2008")])
shot("She cast Nick", vid(BYE, 119.9, BYE_C))
shot("And then it moved fast", card(CARD + "bb_mc_hug.jpg"))
shot("On April 30th 2008", card(CARD + "cnn_gown.jpg"), [date("APR 30, 2008")])
shot("Remember Selita", card(ST + "sel_d.jpg"))
shot("With Mariah he got it", card(CARD + "cnn_kiss.jpg"))
shot("And years later he still talks", vid(SHAY, 128.0, SHAY_C))
shot("I mean that was my wife", vid(SHAY, 0, SHAY_C), [src("Club Shay Shay")], sync=True)
shot("For a while", card(CARD + "e_mc_tux.jpg"))
shot("Red carpets", vid(SPL, 12.0, [0.04, 0.04, 0.96, 0.96]))
shot("And on April 30th 2011", card(CARD + "cnn_laugh.jpg"), [date("2011")])
shot("One wife Two kids", card(CARD + "e_mc_tux.jpg", ), [tag("1 WIFE · 2 KIDS", "One wife")])
shot("But a few months later", card(CARD + "gma_hosp.jpg"), [date("2012")])
shot("Yeah I mean I scared", vid(V2 + "zvlg3YXc460.mp4", 0, ABC_C), [src("ABC News · 2012")], sync=True)
shot("So what was it", card(CARD + "gma_nick.jpg"))
shot("Really what it is", vid(V2 + "zvlg3YXc460.mp4", 0, ABC_C), [src("ABC News · 2012")], sync=True)

# ---- the split
shot("By 2014", card(CARD + "cnn_reddress.jpg"), [date("2014")], flash=True)
shot("there was trouble in paradise", full(GFX + "quote_paradise.png", zoom=[1.0, 1.03]))
shot("In December he filed", card(CARD + "vg_event.jpg"))
shot("It was finalized", vid(R + "VgIrbwUwILk.mp4", 62.0, [0.1, 0.0, 0.9, 0.8]), [date("2016")])
shot("And years later Nick admitted", vid(R + "toGHTTAO6bg.mp4", 138.0, [0.05, 0.0, 0.93, 0.88]))
shot("I stand firm", vid(V2 + "QDqDcrEHD6U.mp4", 0, BC_C), [src("The Breakfast Club · 2025")], sync=True)
shot("One marriage", card(CARD + "cnn_whitehat.jpg"), [tag("1 MARRIAGE · 2 KIDS", "One marriage")])

# ---- Brittany
shot("After Mariah came", vid(BRIT, 11.0, BRIT_C), [lower("BRITTANY BELL", "Former Miss Arizona USA", "Brittany")], flash=True)
shot("In February 2017", card(CARD + "uk_bb_nick.jpg"), [date("FEB 2017")])
shot("It's outstanding man", vid(V2 + "UKJA2h13KVg.mp4", 0, [0.06, 0.16, 0.76, 0.86]), [src("Entertainment Tonight · 2017")], sync=True)
shot("And when he was born", card(CARD + "uk_bb_nick.jpg"))
shot("the headlines called", full(GFX + "quote_exgf.png", zoom=[1.0, 1.03]))
shot("Two mothers Three kids", full(GFX + "tree_2.png"), cut=True)
shot("On December 23rd 2020", vid(BRIT, 24.0, BRIT_C), [date("DEC 2020"), tag("4 KIDS", "Four kids")])

# ---- 2021
shot("And then came 2021", vid(TR, 46.0, TR_C), [date("2021")], flash=True)
shot("June 14th 2021", card(CARD + "abby_photo.jpg"), [lower("ABBY DE LA ROSA", "DJ", "Abby")])
shot("Six kids Three mothers", full(GFX + "tree_3.png"), cut=True)
shot("Let me just add", vid(V2 + "e6dFiG-icmo.mp4", 0, [0.21, 0.0, 0.79, 1.0], fit=True), [src("Abby De La Rosa · Instagram")], sync=True)
shot("Nine days later June 23rd", vid(ALY, 14.0, ALY_C), [lower("ALYSSA SCOTT", "Model", "Alyssa")])

shot("Seven kids Four mothers", full(GFX + "tree_4.png"), [tag("9 DAYS APART", "Nine days apart")], cut=True)
shot("Later that year", vid(REV, 139.5, REV_C))
shot("I'm chilling out", vid(REV, 0, REV_C), [src("REVOLT")], sync=True)
shot("He says he almost made it", card(CARD + "e_beanie.jpg"))

# ---- Zen
shot("But in December 2021", vid(A + "real/Zo81P8XbsvY.mp4", 40.0, ZO_C), [date("DEC 2021")], flash=True)
shot("His five-month-old", vid(A + "real/Zo81P8XbsvY.mp4", 95.0, ZO_C))
shot("He didn't hide it", vid(A + "real/Zo81P8XbsvY.mp4", 150.0, ZO_C))
shot("you can't heal", full(GFX + "quote_heal.png", zoom=[1.0, 1.03]))

# ---- monogamy
shot("Two months later in February 2022", full(GFX + "quote_mono.png", zoom=[1.0, 1.03]), [date("FEB 2022")])
shot("And on The Breakfast Club", vid(V2 + "99cWx70jAJc.mp4", 22.0, DB_C))
shot("I understand the institution", vid(V2 + "99cWx70jAJc.mp4", 0, DB_C), [src("The Breakfast Club")], sync=True)

# ---- 2022
shot("And then 2022 happened", vid(TR, 44.6, TR_C), [date("2022")], flash=True)
shot("June 28th", card(CARD + "nc_bre.jpg"), [lower("BRE TIESI", "Selling Sunset", "Bre")])
shot("Eight kids Five mothers", full(GFX + "tree_5.png"), cut=True)
shot("September 14th", vid(LAN, 18.0, LAN_C, fit=True), [lower("LANISHA COLE", "The Price Is Right", "LaNisha")])
shot("Nine kids Six mothers", full(GFX + "tree_6.png"), cut=True)
shot("Nine days later September 23rd", vid(BRIT, 30.0, [0.0, 0.0, 0.8, 0.8]), [tag("10 KIDS", "Ten kids")])
shot("November 11th", card(CARD + "abby_photo.jpg"), [tag("11 KIDS", "Eleven")])
shot("December 14th", vid(ALY, 8.5, ALY_C), [tag("12 KIDS", "Twelve")])
shot("Five babies Four mothers", full(GFX + "tree_6.png", zoom=[1.0, 1.05]), [tag("5 BABIES · 1 YEAR", "Five babies")], cut=True)
shot("His explanation", vid(SHAY, 30.0, SHAY_C))
shot("It was a time", vid(SHAY, 0, SHAY_C), [src("Club Shay Shay")], sync=True)
shot("And his own summary", vid(SHAY, 133.0, SHAY_C))
shot("I tell people like this", vid(SHAY, 0, SHAY_C), [src("Club Shay Shay")], sync=True)

# ---- money and health
shot("So how much does", vid(R + "F8LE9WkIdH4.mp4", 7.0, [0.05, 0.0, 0.79, 0.74]), flash=True)
shot("A tabloid estimated", vid(R + "toGHTTAO6bg.mp4", 75.0, [0.05, 0.0, 0.93, 0.88], dark=0.45),
     [money(3000000, "PER YEAR · TABLOID ESTIMATE", "three million")])
shot("Nick says he spends", vid(R + "toGHTTAO6bg.mp4", 140.0, [0.05, 0.0, 0.93, 0.88]))
shot("In 2024 he insured", vid(R + "F8LE9WkIdH4.mp4", 35.0, [0.05, 0.0, 0.79, 0.74], dark=0.4),
     [date("2024"), money(10000000, "INSURANCE · SOAP BRAND PROMO", "ten million")])
shot("Then he said he'd been", card(CARD + "e_beanie.jpg"), [date("NOV 2024")])
shot("And when he looks back", card(CARD + "e_red.jpg"))
shot("So then I looked up", vid(V2 + "QDqDcrEHD6U.mp4", 0, BC_C), [src("The Breakfast Club · 2025")], sync=True)
shot("It was more of being", vid(V2 + "QDqDcrEHD6U.mp4", 0, BC_C), [src("The Breakfast Club · 2025")], sync=True, cut=True)

# ---- now
shot("On November 20th 2026", card(CARD + "e_hosp.jpg"), [date("NOV 20, 2026")], flash=True)
shot("On December 18th", vid(TR, 87.6, TR_C), [date("DEC 18, 2026")])
shot("And in the trailer", card(CARD + "tr_hosp.jpg"))
shot("Today he isn't married", vid(TR, 44.0, TR_C))
shot("romantically involved", card(CARD + "today_moms.jpg"))
shot("and co-parents", full(GFX + "tree_6.png"))
shot("So do the mothers", card(CARD + "nc_bre.jpg"))
shot("No I respect", vid(BREI, 0, BREI_C), [src("Entertainment Tonight · 2022")], sync=True)
shot("And on how it works", vid(BREI, 44.0, BREI_C))
shot("I think I'm navigating", vid(BREI, 0, BREI_C), [src("Entertainment Tonight · 2022")], sync=True)

# ---- the pattern
shot("So the whole list", full(GFX + "title_list.png", zoom=[1.0, 1.04]), flash=True)
shot("Christina a cheating", card(CARD + "love_c.jpg"))
shot("Kim no tape", card(ST + "kim_nick_car.jpg"))
shot("Selita Times Square", card(ST + "sel_a.jpg"))
shot("Mariah married fast", card(CARD + "cnn_smile.jpg"))
shot("Then six mothers", full(GFX + "tree_6.png", zoom=[1.0, 1.05]), [tag("0 WEDDINGS", "Zero weddings")])
shot("Nick moves fast", vid(TR, 82.5, TR_C))
shot("So he changed the rules", card(CARD + "tr_close.jpg"))
shot("Is he the most honest", card(CARD + "e_glasses.jpg"))

edit = {
    "size": [1920, 1080], "fps": 30, "style": "hiphop", "look": "natural",
    "captions": {"show": False}, "transition": 0.35, "cut_lead": 0.05, "tail": 2.5,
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
