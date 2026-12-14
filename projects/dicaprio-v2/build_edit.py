"""Line-by-line edit for "The DARK History of Leonardo DiCaprio's Girlfriends (THE AGE GAP LIST)".

    python projects/dicaprio-v2/gen_program.py
    python tools/program.py dicaprio-v2
    python projects/dicaprio-v2/make_gfx.py && python tools/graphics.py dicaprio-v2
    python projects/dicaprio-v2/build_edit.py
    python tools/render_video.py dicaprio-v2

A shot starts on a phrase (searched forward from the previous shot). sync=True on a soundbite
shot plays the clip from the moment that word is spoken in the source, so lips match the voice.
Rules kept: every woman shown is an adult; no bikini / beach paparazzi frames; no movie clips,
no Oscars telecast footage; channel logos cropped out; only Leo and the women speak.
The recurring spine is the score card (gfx/score_*.png): Leo's age vs hers, every chapter.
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


V = "assets/v2/"
C = "assets/cards/"
GF = "assets/gfx/"

# --- soundbite sources (audio is in the voice track; these are the matching pictures)
TY = V + "tYOdfQJd_P4.mp4"      # 60 Minutes Australia, 2013
TYC = [0.12, 0.0, 1.0, 0.88]    # 60 bug bottom-left
OX = V + "_Oxp6absIhY.mp4"      # The Insider, 1998
OXC = [0.17, 0.03, 0.83, 0.78]
XU = V + "XU9omFwiLTw.mp4"      # ET archive, Gisele 2000
XUC = [0.2, 0.11, 1.0, 0.77]
XH = V + "Xh4adRKtCUA.mp4"      # Israeli TV, 2010
XHC = [0.1, 0.0, 0.9, 0.8]      # Hebrew subtitles cut off
FK = V + "fkTcfHb7pwk.mp4"      # Late Show with David Letterman, 2009
FKC = [0.13, 0.03, 0.87, 0.95]
KM = V + "xZT0m8k9_3g.mp4"      # Live with Kelly and Michael, after the Oscars 2016 (720p upload)
KMC = [0.3, 0.0, 1.0, 0.8]
KH = V + "khALLbGjOT0.mp4"      # Camila Morrone, Instagram video, 2019
KHC = [0.27, 0.0, 0.73, 0.88]
VG = V + "9QjuhE2epio.mp4"      # Vogue France, Vittoria Ceretti, 2025
VGC = [0.1, 0.0, 0.9, 0.8]      # French subtitles cut off
EY = V + "-Eyg8rBlktM.mp4"      # ABC, 2023

# --- b-roll
FT = V + "FTydN1FnkEg.mp4"      # ET 1997 interview, Leo at 22
FTC = [0.14, 0.02, 0.86, 0.98]
TI = V + "7xnU4e0tkA0.mp4"      # premiere red carpet, late 1990s
TIC = [0.12, 0.12, 0.86, 1.0]
AE = V + "aEvHml1mJHw.mp4"      # VH1 The Fabulous Life (2004)
AEC = [0.13, 0.0, 0.8, 0.82]
CO = V + "COukwsUAIaA.mp4"      # Oscars 2005 red carpet, Leo & Gisele
COC = [0.13, 0.08, 0.87, 1.0]
N2 = V + "2nrHaQdvE1w.mp4"      # Fashion TV, Oscars 2005 carpet
N2C = [0.16, 0.15, 0.86, 0.87]
PS = V + "9USk9ulHHqY.mp4"      # PopSugar, Leo & Blake 2011
PSC = [0.02, 0.06, 0.86, 0.9]
P9 = V + "P9-vnDo1Bhg.mp4"      # PopSugar, Leo & Blake 2011
DW = V + "DwUAE4Pml4w.mp4"      # Leo in Hawaii, 2012 (only the Leo-only frames are used)
DWC = [0.25, 0.0, 0.85, 0.9]
KE = V + "LH6EqVFr9aY.mp4"      # Leo & Kelly, 2015
KEC = [0.15, 0.05, 0.85, 0.95]
NI = V + "rgFiXNgpGbg.mp4"      # ET, Leo & Nina after the Hamptons crash, 2016
NIC = [0.12, 0.0, 1.0, 0.86]
NW = V + "yFR3qZK4-kM.mp4"      # Leo & Nina, 2016
NWC = [0.13, 0.02, 0.75, 0.98]
JQ = V + "jqLh6u2WJX0.mp4"      # Leo & Camila compilation
JQC = [0.05, 0.0, 0.93, 0.88]
QU = V + "QUoJKV3HbUg.mp4"      # ET, Leo & Camila split, 2022
QUC = [0.14, 0.0, 1.0, 0.72]
G9 = V + "Ge9vtci04aI.mp4"      # E! News, Leo & Gigi, 2022
G9C = [0.0, 0.0, 0.84, 0.84]
ST = V + "sTbLJUdjwe0.mp4"      # Leo & Vittoria walking, 2024
STC = [0.12, 0.12, 0.74, 1.0]
EM = V + "em-GZFZhI04.mp4"      # One Battle After Another premiere, 2025
EMC = [0.0, 0.09, 0.86, 1.0]
UZ = V + "Uz41CaFZciY.mp4"      # Oscars 2026 portraits
G7 = V + "9pjGGHhVq3Q.mp4"      # E! News, Golden Globes 2026
G7C = [0.0, 0.15, 0.82, 0.68]
SH = V + "h4Qk6MAD1Yo.mp4"      # Saint-Tropez harbour
SHC = [0.15, 0.2, 0.8, 0.82]
FV = V + "65j8qTXvPwM.mp4"      # FashionTV, Chopard party, Cannes, May 2011 (Bar Refaeli)
FVC = [0.2, 0.12, 0.9, 0.86]   # FTV logo top-left, name caption bottom-right cut off
CN = V + "8nYH7AFXNRE.mp4"      # Conan (TBS), Bar Refaeli, 2012
CNC = [0.0, 0.0, 1.0, 1.0]
TO = V + "8K9smkJqdhI.mp4"      # BILD, Toni Garrn
TOC = [0.22, 0.1, 0.9, 1.0]
EP = V + "epPG8WppP6Y.mp4"      # Leo & Kelly Rohrbach, 2015
EPC = [0.12, 0.03, 0.88, 0.78]
# Clips below 720p (OX 300p, XH 360p, FK 240p) are only used for their soundbites,
# shown as a framed print (PR) instead of being stretched full-screen.
PR = {"print": True}

ZIN, ZOUT = [1.0, 1.06], [1.07, 1.0]
shots, last = [], 0
rot = iter([-2.5, 2.0, -1.8, 2.4, -2.2, 1.6, -2.0, 2.2, -1.6, 2.0] * 40)


def shot(phrase, bg, ov=(), **kw):
    global last
    i = 0 if not shots else find(toks, phrase, last + 1)
    last = i
    bg = dict(bg)
    if kw.pop("sync", False):
        w = words[i]
        assert "src_t" in w, f"'{phrase}' is not inside a soundbite"
        assert w["src"].endswith(bg["vid"].split("/")[-1]), f"'{phrase}': bite is from {w['src']}"
        bg["start"] = round(w["src_t"] - 0.05, 3)
    if "img" in bg and bg.get("mode") == "card":
        bg.setdefault("rot", next(rot))
        bg.setdefault("zoom", [1.0, 1.06])   # photos always get a slow push-in
    if bg.get("print"):
        bg.setdefault("rot", next(rot) * 0.6)
        bg.setdefault("zoom", [1.0, 1.04])
    bg.setdefault("zoom", ZIN if len(shots) % 2 == 0 else ZOUT)
    s = {"at": i, "bg": bg, **kw}
    if ov:
        s["overlays"] = [dict(o, at=find(toks, o["at"], i)) if isinstance(o.get("at"), str) else dict(o)
                         for o in ov]
    shots.append(s)


def vid(path, start, crop=None, **kw):
    return {"vid": path, "start": start, **({"crop": crop} if crop else {}), **kw}


def card(name, **kw):
    return {"img": C + name, "mode": "card", **kw}


def full(path, **kw):
    return {"img": path, "mode": "full", "zoom": [1.0, 1.03], "pop": False, **kw}


def gfx(name):
    return full(GF + name)


def src(text):
    return {"kind": "src", "text": text}


def date(text, at=None):
    return {"kind": "date", "text": text, **({"at": at} if at else {})}


def lower(title, sub, at):
    return {"kind": "lower", "title": title, "sub": sub, "at": at}


M60 = src("60 Minutes Australia · 2013")
INS = src("The Insider · 1998")
ISR = src("Israeli TV interview · 2010")
LET = src("Late Show with David Letterman · 2009")
CAMIG = src("Camila Morrone · Instagram · July 2019")
VOGUE = src("Vogue France · 2025")

# ================= cold open (moving footage, quick cuts, an early bite)
shot("Gisele nineteen", vid(XU, 12.0, XUC))
shot("Bar Refaeli twenty", vid(FV, 36.2, FVC))
shot("Blake Lively twenty", vid(TY, 459.0, TYC))
shot("Toni Garrn twenty", vid(TO, 20.0, TOC, fit=True))
shot("Nina Agdal twenty", vid(NI, 61.6, [0.0, 0.0, 0.49, 0.84], fit=True))
shot("Camila Morrone twenty", vid(QU, 84.0, QUC))
shot("Different women", vid(EM, 6.35, EMC))          # crowd only: whip-pan into an interview at ~8.9
shot("Different countries", vid(JQ, 40.3, JQC))
shot("Different decades", vid(TI, 58.0, TIC, fit=True))   # young Leo, 1997
shot("And one man", vid(TY, 35.0, TYC))
shot("That's true", vid(TY, 0, TYC), [M60, lower("LEONARDO DICAPRIO", "Actor · born November 11, 1974", "That's")], sync=True)
shot("In 2019 somebody", gfx("chart_open.png"))
shot("His age going up", vid(UZ, 30.0))
shot("Hers stuck", gfx("chart_open.png"))
shot("It was posted", vid(TY, 421.0, TYC))
shot("According to that chart", gfx("title_rule.png"))
shot("It went viral", vid(UZ, 16.0))
shot("Because every few years", vid(NI, 4.0, NIC))
shot("Well you can't", vid(TY, 0, TYC), [M60], sync=True)
shot("And along the way", vid(TY, 37.6, TYC))
shot("For every woman", gfx("score_gis.png"))
shot("Watch the gap", gfx("score_cam.png"))
shot("Okay So let's not", vid(UZ, 54.0))
shot("Every relationship in order", vid(JQ, 60.5, JQC))
shot("Because the most interesting", vid(VG, 85.0, VGC))
shot("a girlfriend turned", vid(ST, 4.0, STC, fit=True))
shot("This is the dark history", full(GF + "title_main.png"))

# ================= Leo before the list
shot("Leonardo DiCaprio was born", card("leo_22.jpg"), [date("1974")])
shot("He was acting in commercials", vid(FT, 20.0, FTC, fit=True))
shot("Then came 1997", vid(TI, 20.0, TIC, fit=True), [date("1997")])
shot("And overnight", card("leo_titanic.jpg"))
shot("They called it Leomania", vid(TI, 45.0, TIC, fit=True))
shot("Teenagers taping", vid(FT, 95.0, FTC, fit=True))
shot("I don't really know", vid(OX, 0, OXC, **PR), [INS], sync=True)
shot("He even got chased", vid(TI, 71.5, TIC, fit=True))
shot("Yeah yeah it was pretty", vid(OX, 0, OXC, **PR), [INS], sync=True)
shot("Absolutely Yeah", vid(OX, 0, OXC, **PR), [INS], sync=True)
shot("That was him", vid(TI, 90.0, TIC, fit=True))
shot("But everywhere he went", vid(TI, 100.0, TIC, fit=True))
shot("there was a model", vid(XU, 24.0, XUC))
shot("So this is the guy", card("leo_60m.jpg"))
shot("Years later he described", vid(TY, 102.0, TYC))
shot("I look at being", vid(TY, 0, TYC), [M60], sync=True)
shot("And the first big", card("gis.jpg"))

# ================= Gisele
shot("Gisele Bundchen A Brazilian", card("gis_2000.jpg"), [lower("GISELE BÜNDCHEN", "Brazilian supermodel · born July 1980", "Gisele")])
shot("She was born in July", card("gis3.jpg"))
shot("When they met in 1999", vid(XU, 22.75, XUC), [date("1999")])
shot("Leo was twenty-four", vid(FT, 60.0, FTC, fit=True))
shot("I met him a few months", vid(XU, 0, XUC), [src("Entertainment Tonight archive · 2000")], sync=True)
shot("Almost my age Remember", card("gis2.jpg"))
shot("For five years", vid(XU, 19.2, XUC))
shot("Runways premieres", card("gis_runway.jpg"))
shot("In 2004 People magazine", card("gis3.jpg"), [date("2004")])
shot("And in 2005 Gisele went", card("gis_osc_60m.jpg"), [date("2005")])
shot("when he was nominated", vid(XU, 11.7, XUC))
shot("From the outside", card("gis2.jpg"))
shot("But Gisele later said", card("gis_int.jpg"))
shot("She started changing", card("gis_vh1.jpg"))
shot("And in her memoir", card("gis_osc05b.jpg"))
shot("Was I alone", full(GF + "quote_gisele.png"))
shot("While he stayed the same", card("leo_60m.jpg"))
shot("They split in 2005", vid(TY, 466.3, TYC))
shot("Gisele had turned", card("gis.jpg"))
shot("Scoreboard Leo thirty Gisele", gfx("score_gis.png"))
shot("Remember that number", gfx("score_gis.png"))
shot("Gisele went on to marry", card("gis2.jpg"))
shot("And Leo By the end", vid(TY, 391.5, TYC))

# ================= Bar Refaeli
shot("November 2005 A party", vid(FV, 35.1, FVC), [date("2005")])
shot("That's where Leo met", vid(CN, 8.4, CNC), [lower("BAR REFAELI", "Israeli model · born June 1985", "Bar")])
shot("He had just turned", vid(TY, 106.5, TYC))   # 60 Min close-up (40.24+ is a Titanic film clip)
shot("This one got serious", card("bar_leo.jpg"), [date("2007")])
shot("They met the president", card("bar.jpg"))
shot("And when Leo talked", vid(XH, 16.0, XHC, **PR))
shot("Israel was great", vid(XH, 0, XHC, **PR), [ISR], sync=True)
shot("But talking about her", vid(CN, 76.0, CNC), [date("2009")])
shot("went on David Letterman", vid(FK, 140.0, FKC, **PR))
shot("You cannot", vid(FK, 0, FKC, **PR), [LET], sync=True)
shot("You can I'm not", vid(FK, 0, FKC, **PR), [LET], sync=True)
shot("And when an Israeli", vid(XH, 96.0, XHC, **PR))
shot("Let's see I knew", vid(XH, 0, XHC, **PR), [ISR], sync=True)
shot("No comment That's", vid(CN, 130.5, CNC))
shot("They split in 2009", card("bar_conan.jpg"))
shot("They got back together", card("bar_leo.jpg"), [date("2010")])
shot("And in May 2011", vid(FV, 33.55, FVC), [date("2011")])   # Bar only: FTV cuts to Jane Fonda at 39.32
shot("Bar Refaeli was twenty-five", vid(CN, 29.0, CNC))
shot("Scoreboard Leo thirty-six Bar", gfx("score_bar.png"))
shot("Bar Refaeli married", vid(CN, 168.8, CNC))
shot("Two serious relationships", card("gis.jpg"))
shot("At this point", card("bar.jpg"))
shot("But watch what happens", vid(TY, 210.0, TYC))

# ================= Blake
shot("2011 Leo is thirty-six", card("leo_cannes.jpg"), [date("2011")])
shot("Blake Lively the star", card("blake_60m.jpg"), [lower("BLAKE LIVELY", "Actress, Gossip Girl · born August 1987", "Blake")])
shot("Before Leo she'd", card("blake_photo.jpg"))
shot("That summer they were", vid(TY, 455.0, TYC))
shot("By October", vid(TY, 457.0, TYC))
shot("They got married less", card("blake_night.jpg"))
shot("Scoreboard Leo thirty-six Blake", gfx("score_blake.png"))

# ================= Erin
shot("Then in December 2011", card("erin.jpg"), [date("2011"), lower("ERIN HEATHERTON", "Victoria's Secret Angel · born March 1989", "Victoria's")])
shot("Leo was thirty-seven They", card("leo_cannes.jpg"))
shot("They went to Hawaii", vid(DW, 30.0, DWC, fit=True))
shot("On paper", card("erin_leo.jpg"))
shot("private vacations", vid(DW, 33.0, DWC, fit=True))
shot("Scoreboard Leo thirty-seven", gfx("score_erin.png"))
shot("It lasted until", card("erin_leo.jpg"), [date("2012")])
shot("Years later Erin", card("erin.jpg"))
shot("Today she's married", vid(TY, 521.0, TYC))

# ================= Toni
shot("2013 Leo is thirty-eight", card("toni_port.jpg"), [date("2013"), lower("TONI GARRN", "German model · born July 1992", "Toni")])
shot("She was twenty Almost", card("toni_runway.jpg"))
shot("This was one of his longer", card("toni_cannes.jpg"))
shot("Concerts vacations", card("toni_leo.jpg"))
shot("There were even reports", card("leo_cannes.jpg"))
shot("Then in late 2014", vid(TY, 437.5, TYC), [date("2014")])
shot("Scoreboard Leo forty Toni", gfx("score_toni.png"))
shot("Toni later married", card("toni_port.jpg"))
shot("They have a daughter", card("toni_runway.jpg"))
shot("And this is where the internet", gfx("chart_open.png"))
shot("Because Leo was forty", vid(TY, 430.0, TYC))

# ================= Kelly
shot("In 2015 it was model", card("kelly.jpg"), [date("2015"), lower("KELLY ROHRBACH", "Model & actress · born January 1990", "Kelly")])
shot("They were photographed together", card("kelly_leo.jpg"))
shot("By December", vid(EP, 20.0, EPC))
shot("Kelly went on to play", card("kelly.jpg"))
shot("Ended at twenty-five", card("kelly_leo.jpg"))
shot("Scoreboard Leo forty-one", gfx("score_kelly.png"))
shot("Around that time", vid(TY, 540.0, TYC), [date("2016")])
shot("And he said you can't", full(GF + "quote_marriage.png"))
shot("And while all this", card("leo_gg.jpg"))
shot("In February 2016", vid(NI, 20.0, NIC), [date("2016")])
shot("This film it was", vid(KM, 0, KMC), [src("Live with Kelly and Michael · February 2016")], sync=True)

# ================= Nina
shot("May 2016 Three months", card("nina_leo2.jpg"))
shot("And he's seen with Danish", card("nina_carpet.jpg"), [lower("NINA AGDAL", "Danish model · born March 1992", "Danish")])
shot("They spent a year", card("nina_leo.jpg"))
shot("In the summer of 2016", card("nina_walk.jpg"))
shot("And then in May 2017", card("nina_si.jpg"), [date("2017")])
shot("and that Leo just", vid(NI, 36.0, NIC))
shot("Nina Agdal had turned", card("nina.jpg"))
shot("Scoreboard Leo forty-two", gfx("score_nina.png"))
shot("Nina is now married", card("nina_carpet.jpg"))
shot("Meanwhile the next woman", vid(NI, 24.0, NIC))

# ================= Camila
shot("December 2017 Leo is", card("cam_carpet.jpg"), [date("2017"), lower("CAMILA MORRONE", "Model & actress · born June 1997", "Camila")])
shot("an Argentine American", card("cam_cannes.jpg"))
shot("The age gap Twenty-three", card("cam_leo_event.jpg"))
shot("And this time the public", vid(QU, 13.0, QUC))
shot("posted an old photo", card("cam_leo_psg.jpg"), [date("2019")])
shot("The comments exploded", card("cam_ig.jpg"))
shot("I just read some", vid(KH, 0, KHC, fit=True), [CAMIG], sync=True)
shot("I just hope on this", vid(KH, 0, KHC, fit=True), [CAMIG], sync=True)
shot("A few months later", card("cam_lacma.jpg"))
shot("anyone should be able", full(GF + "quote_camila.png"))
shot("And in February 2020", vid(JQ, 12.0, JQC), [date("2020")])
shot("He brought her to the Oscars", card("cam_leo_osc.jpg"))
shot("This was the longest", vid(JQ, 64.0, JQC))
shot("They reportedly spent", card("cam_leo_event.jpg"))
shot("People started saying", card("cam_leo_walk.jpg"))
shot("Maybe this was the one", card("cam_cannes.jpg"))
shot("Camila Morrone turned", card("cam_carpet.jpg"), [date("2022")])
shot("On August 31st", full(GF + "title_split.png"))
shot("Scoreboard Leo forty-seven", gfx("score_cam.png"))
shot("Three months That's how", gfx("chart_all.png"))
shot("The jokes wrote", vid(QU, 72.0, QUC))
shot("To be fair", card("cam_leo_shop.jpg"))
shot("But the timing", card("cam_osc.jpg"))
shot("Camila went on", card("cam_lacma.jpg"))
shot("and in 2024 she started", card("cam_carpet.jpg"))
shot("And Leo Within weeks", vid(G9, 20.0, G9C))

# ================= Gigi
shot("September 2022", card("gigi.jpg"), [date("2022"), lower("GIGI HADID", "Model · born April 1995", "Gigi")])
shot("They were seen together", card("gigi2.jpg"))
shot("And here's the twist", card("gigi_met.jpg"))
shot("If it was real", card("leo_2022.jpg"))
shot("But it never became", card("gigi_vma.jpg"))
shot("By January 2023", vid(G9, 29.5, G9C), [date("2023")])
shot("Neither of them ever confirmed", vid(G9, 50.5, G9C))
shot("So the one time", gfx("chart_all.png"))
shot("And then in the summer", card("vit_cafe.jpg"))

# ================= Vittoria
shot("Vittoria Ceretti An Italian", vid(VG, 140.0, VGC), [lower("VITTORIA CERETTI", "Italian model · born June 1998", "Vittoria")])
shot("who has been on the cover", vid(VG, 560.0, VGC))
shot("Hello Vogue", vid(VG, 0, VGC), [VOGUE], sync=True)
shot("In August 2023", card("vit_walk.jpg"), [date("2023")])
shot("She had just come out", vid(VG, 300.0, VGC))
shot("Scoreboard day one", gfx("score_vit.png"))
shot("Twenty-five Exactly", gfx("chart_all.png"))
shot("But a year went by", vid(ST, 1.0, STC, fit=True), [date("2024")])
shot("A reporter had asked", vid(EY, 0.5))
shot("I have no idea", vid(EY, 0), [src("ABC · 2023")], sync=True)
shot("In March 2025", vid(VG, 56.0, VGC), [date("2025")])
shot("She said being called", vid(VG, 336.0, VGC))
shot("She said they met in Milan", vid(VG, 280.0, VGC))
shot("Who hasn't seen it", card("leo_titanic.jpg"))
shot("In that same year", vid(EM, 24.0, EMC))
shot("his emotional maturity", vid(EM, 42.0, EMC))
shot("And Leo said that at fifty", card("leo_obaa.jpg"))
shot("The internet did not", vid(UZ, 80.0))
shot("And here's what Vittoria", vid(VG, 420.0, VGC))
shot("I love to be the first", vid(VG, 0, VGC), [VOGUE], sync=True)

# ================= 2026, the twist
shot("June 2024 she turned", card("vit.jpg"))
shot("And the jokes changed", vid(VG, 56.0, VGC))
shot("At the Golden Globes", vid(G7, 0.5, G7C), [date("2026")])
shot("looked straight at him", vid(G7, 36.0, G7C))
shot("Leo laughed and nodded", vid(G7, 32.0, G7C))
shot("And then in March 2026", vid(UZ, 22.0))
shot("For years Leo kept", card("leo_gg.jpg"))
shot("But at the 2026 Oscars", vid(UZ, 72.0))
shot("She skipped the carpet", card("osc26_leo.jpg"))
shot("Their first awards show", vid(UZ, 100.0))
shot("June 2026 Vittoria", card("vit2.jpg"))
shot("Scoreboard Leo fifty-one", gfx("score_vit2.png"))
shot("And the first girlfriend", gfx("chart_all.png"))
shot("So what's going on now", full(GF + "title_pressure.png"))
shot("An insider claimed", vid(VG, 644.0, VGC))
shot("Other reports said", card("vit_walk.jpg"))
shot("Which if you've watched", vid(TY, 382.5, TYC))

# ================= the pattern
shot("So let's put the whole", gfx("chart_all.png"))
shot("Gisele twenty-five when", gfx("score_gis.png"))
shot("Bar twenty-five Blake", gfx("score_bar.png"))
shot("Erin twenty-three Toni", gfx("score_toni.png"))
shot("Kelly twenty-five Nina", gfx("score_nina.png"))
shot("Camila twenty-five Eight", gfx("score_cam.png"))
shot("Not one of them", gfx("chart_all.png"))
shot("Over twenty years", card("leo_22.jpg"))
shot("And the age of the women", gfx("chart_all.png"))
shot("Now is it a rule", vid(TY, 532.0, TYC))
shot("And these were all adult", card("gis.jpg"))
shot("and most of them", card("kelly_leo.jpg"))
shot("But here's what Leo", vid(TY, 342.0, TYC))
shot("I'm quite used", vid(TY, 0, TYC), [M60], sync=True)
shot("And when they asked him", vid(TY, 538.0, TYC))
shot("I would never answer", vid(TY, 0, TYC), [M60], sync=True)
shot("Is it on the cards", vid(TY, 334.0, TYC))
shot("I'm sure it will be", vid(TY, 0, TYC), [M60], sync=True)
shot("He said that in 2013", vid(UZ, 60.0))
shot("And for the first time", card("vit2.jpg"))
shot("So what do you think", vid(ST, 2.0, STC, fit=True))
shot("Or is this just", card("cam_leo_osc.jpg"))
shot("Tell me in the comments", full(GF + "title_main.png"))

edit = {
    "size": [2560, 1440], "crf": 17, "card_max_up": 1.5, "fps": 30, "style": "hiphop", "look": "natural",
    "captions": {"show": False}, "transition": 0.35, "cut_lead": 0.05, "tail": 2.0,
    "music": {"file": "../nick-cannon-list/assets/audio/music_blacked.mp3", "start": 0, "volume": 0.09},
    "shots": shots,
}
(HERE / "edit.json").write_text(json.dumps(edit, indent=1), encoding="utf-8")
print(f"{len(shots)} shots")
for a, b in zip(shots, shots[1:] + [None]):
    t0 = words[a["at"]]["start"]
    t1 = words[b["at"]]["start"] if b else words[-1]["end"]
    flag = "  <-- short" if t1 - t0 < 1.5 else ("  <-- long" if t1 - t0 > 7 and "src_t" not in words[a["at"]] else "")
    print(f'{t0:6.1f} {t1 - t0:4.1f}s  {" ".join(toks[a["at"]:a["at"] + 4])[:40]:40s} {a["bg"].get("vid", a["bg"].get("img", ""))[-28:]}{flag}')
