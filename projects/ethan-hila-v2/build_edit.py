"""Line-by-line edit for the Ethan & Hila Klein v2 video: every shot is pinned to the words it shows.

    python projects/ethan-hila-v2/gen_program.py
    python tools/program.py ethan-hila-v2
    python projects/ethan-hila-v2/build_edit.py
    python tools/render_video.py ethan-hila-v2

A shot starts on a phrase (searched forward from the previous shot). sync=True on a soundbite
shot plays the clip from the moment that word is spoken in the source, so lips match the voice.
Rules kept: no minors in focus (ultrasound / bump only, never the babies), the affair partner is
never named or shown, no crew close-ups, no ET anchors (ET clips are cropped, visual only).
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
SEC = json.loads((HERE / "sections.json").read_text(encoding="utf-8")) if (HERE / "sections.json").exists() else {}


def find(_t, phrase, start=0):
    return _find(ntoks, phrase, start)


def secfile(vid, t):
    for name, (a, b, _r) in SEC.get(vid, {}).items():
        if a <= t <= b:
            return "assets/v2/" + name + ".mp4"
    return "assets/v2/" + vid + ".mp4"      # whole video downloaded


R = "../ethan-hila-klein/assets/real/"     # video-only clips (b-roll)
C = "../ethan-hila-klein/assets/cards/"
GF = "assets/gfx/"
V2 = "assets/v2/"                          # clips with audio (soundbites)
EC1 = V2 + "Ec1syKOdlwo.mp4"               # How We Met (2017)
FEG = V2 + "fEGVOysbC8w.mp4"               # We're Being Sued (2016)
WON = V2 + "9eN0CIyF2ok.mp4"               # WE WON THE LAWSUIT (2017), first 150 s
FIRST = V2 + "EaJn5wJGr6w.mp4"             # Reacting to our first video (2015), first 120 s
PREG = V2 + "EtgxTKuN018.mp4"              # we're pregnant (2018), first 300 s
TF = V2 + "y7mGWz-RfpY.mp4"                # Hila vlog, Teddy Fresh in stores
STU = V2 + "PWrDg8cLYgQ.mp4"               # new studio (Jul 2026), first 150 s
WED = V2 + "DKpAI_7OMy4.mp4"               # wedding photos on air (2021), first 240 s
BRU = V2 + "PCJSDkCH9fs.mp4"               # Bruce is born (2022), first 120 s
HUP = secfile("V97H7LFUArI", 10)           # Hila "an update" (Nov 2026)
HUP2 = secfile("V97H7LFUArI", 1555)
S1 = secfile("2pBmLSEHBlw", 1011)          # Ethan "I'm back" stream (Dec 2026)
S2 = secfile("2pBmLSEHBlw", 1780)
S3 = secfile("2pBmLSEHBlw", 1930)
S4 = secfile("2pBmLSEHBlw", 2331)
HUPR = R + "V97H7LFUArI.mp4"               # same videos, first 6 min, for b-roll
STR = R + "2pBmLSEHBlw.mp4"
ET = R + "AaUG2wU_CJM.mp4"
ET_C = [0.14, 0.14, 0.98, 0.98]            # ET bug bottom-left
ISR = R + "EMaaMq8T7Cg.mp4"                # early sketch, their apartment in Israel
CYA = R + "FhQYnvK3khM.mp4"                # Cya Israel (2015)
FUN = R + "CrKkjXMYFzs.mp4"                # 2015 compilation (Western Wall, early videos)
AD = R + "DKpAI_7OMy4.mp4"                 # H3 After Dark set (2021)
GLOW = R + "F4KdTyUx0J8.mp4"               # Teddy Glow launch (2025)
BRUR = R + "PCJSDkCH9fs.mp4"
WONR = R + "9eN0CIyF2ok.mp4"

ZIN, ZOUT = [1.0, 1.06], [1.07, 1.0]
shots, last = [], 0
rot = iter([-2.5, 2.0, -1.8, 2.4, -2.2, 1.6, -2.0, 2.2, -1.6, 2.0] * 20)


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


def src(text):
    return {"kind": "src", "text": text}


def date(text, at=None):
    return {"kind": "date", "text": text, **({"at": at} if at else {})}


def lower(title, sub, at):
    return {"kind": "lower", "title": title, "sub": sub, "at": at}


def tag(text, at):
    return {"kind": "stamp", "text": text, "at": at, "size": 58, "box": "#E0161E", "pos": "lower"}


UPD = src("Hila Klein · \"an update\" · November 2026")
BACK = src("Ethan Klein · \"I'm back\" stream · December 2026")
MET = src("h3h3Productions · How We Met (2017)")
SUED = src("h3h3Productions · We're Being Sued (2016)")

# ================= cold open
shot("I found out", vid(HUP, 0), [UPD, lower("HILA KLEIN", "Married to Ethan since 2012", "husband")], sync=True)
shot("This is a person", card("met_selfie.jpg"))
shot("I thought I knew", vid(HUP, 0), [UPD], sync=True)
shot("And the husband", vid(STR, 61.0), [lower("ETHAN KLEIN", "h3h3Productions · H3 Podcast", "Ethan")])
shot("One half of", card("et_streamys.jpg"))
shot("one of the most famous", vid(FEG, 21.0))
shot("I am sorry for", vid(S3, 0), [BACK], sync=True)
shot("And here's the crazy", card("met_beanie.jpg"))
shot("this is how Ethan described", vid(EC1, 101.0))
shot("Honestly the last thing", vid(EC1, 0), [MET], sync=True)
shot("A Holocaust museum", vid(EC1, 21.0))
shot("A lawsuit that almost", vid(WON, 100.5))
shot("A six hundred thousand", vid(STU, 31.0))
shot("And then one night", card("wed_silhouette.jpg"))
shot("This is the full story", full(GF + "title_main.png"), flash=True)

# ================= 2007, Israel
shot("2007 Ethan Klein", card("met_beanie.jpg"), [date("2007")], flash=True)
shot("A guy from Ventura", card("met_red.jpg"))
shot("That year he goes", vid(FUN, 20.5))
shot("That's a free trip", vid(FUN, 26.0))
shot("One of those soldiers", card("met_idf_bus.jpg"), [lower("HILA HACMON", "Israeli soldier · 19", "Hila")])
shot("I was in the Army", vid(EC1, 0), [MET], sync=True)
shot("So a couple of days", card("met_idf_group.jpg"))
shot("And Ethan notices", card("met_idf_friend.jpg"))
shot("There's this girl", vid(EC1, 0), [MET], sync=True)
shot("got like black hair", card("et_young.jpg"))
shot("And where did this love", vid(EC1, 171.0))
shot("The way they've always", card("met_tent.jpg"))
shot("Because me and Hila", vid(EC1, 30.5), [MET])
shot("Not exactly a movie", vid(EC1, 63.0))
shot("The trip ended", card("et_young2.jpg"))
shot("the whole relationship lived", card("met_beer.jpg"))
shot("We used to talk on Skype", vid(EC1, 0), [MET], sync=True)
shot("Two countries", card("met_hila_mom.jpg"))
shot("And somehow they made", vid(EC1, 351.0))
shot("Years later they ended", vid(ISR, 41.0))
shot("with a camera and", vid(CYA, 51.0))

# ================= the channel
shot("In 2011 they started", vid(FUN, 72.0), [date("2011")], flash=True)
shot("They called it", vid(FIRST, 9.0))
shot("Ethan was the loud one", vid(FIRST, 70.0))
shot("Hila was usually behind", vid(FIRST, 22.0))
shot("For a long time", vid(FUN, 132.0))
shot("And in the middle of all", card("wed_kiss.jpg"), [date("2012")])
shot("This was in October", vid(WED, 0), [src("H3 Podcast · wedding photos on air (2021)")], sync=True)
shot("One marriage", card("wed_carry.jpg"))
shot("Then the reaction videos", vid(FUN, 101.0))
shot("Ethan in a chair", vid(FIRST, 62.0))
shot("Hila cracking up", vid(FIRST, 82.0))
shot("In May 2015", vid(CYA, 165.0), [date("MAY 2015")])
shot("And that's when everything", vid(CYA, 210.0))
shot("By 2016", vid(FEG, 31.0), [date("2016")])
shot("Not bad for", vid(FIRST, 45.0))
shot("We were a couple kids", vid(FIRST, 0), [src("Hila Klein · Reacting to our first video")], sync=True)

# ================= the lawsuit
shot("But the bigger they got", vid(FEG, 61.0), flash=True)
shot("In April 2016", vid(FEG, 181.0), [date("APRIL 2016")])
shot("He said one of their", vid(FEG, 184.0))
shot("And he didn't just sue", vid(FEG, 91.0))
shot("A month later", vid(FEG, 141.0), [date("MAY 2016")])
shot("Yes we are being sued", vid(FEG, 0), [SUED], sync=True)
shot("And this wasn't about", vid(FEG, 251.0))
shot("Reaction videos were", vid(FIRST, 100.0))
shot("If they rule against", vid(FEG, 0), [SUED], sync=True)
shot("Then the internet showed", vid(FEG, 211.0))
shot("In three days", full(GF + "title_fund.png"))
shot("And Ethan was clear", vid(FEG, 271.0))
shot("They didn't give us money", full(GF + "quote_theylike.png"))
shot("People gave because", vid(FEG, 291.0))
shot("And they didn't just spend", card("et_selfie.jpg"))
shot("to help protect", vid(FEG, 150.0))
shot("They even gave it", vid(FIRST, 30.0))
shot("Serious fight", vid(FEG, 341.0))
shot("The case dragged on", vid(WONR, 121.0))
shot("Depositions", vid(WONR, 131.0))
shot("And then on August", vid(WON, 100.5), [date("AUG 23, 2017")])
shot("Their video was fair use", vid(WONR, 250.5))
shot("The next day they posted", vid(WONR, 40.5), [date("AUG 24, 2017")])
shot("After a year and a half", vid(WON, 0), [src("h3h3Productions · WE WON THE LAWSUIT! (2017)")], sync=True)
shot("hundreds of thousands", vid(WONR, 41.5))
shot("dude we won", vid(WON, 0), [src("h3h3Productions · WE WON THE LAWSUIT! (2017)")], sync=True)
shot("Think about that", card("won_court.jpg"))
shot("Both names on the lawsuit", vid(WONR, 52.0))

# ================= podcast and brand
shot("And by then", vid(ET, 2.0, ET_C), flash=True)
shot("In December 2016", vid(AD, 46.0), [date("DEC 2016")])
shot("It grew into a full", vid(AD, 20.0))
shot("Guests", vid(AD, 181.0))
shot("And for millions of fans", vid(ET, 141.0, ET_C))
shot("At the same time Hila", vid(TF, 52.0))
shot("In July 2017", vid(TF, 21.0), [date("JULY 2017")])
shot("Ethan tweeted", full(GF + "quote_excited.png"))
shot("And a couple of years later", vid(TF, 0.5))
shot("Teddy Fresh is now", vid(TF, 0), [src("Hila Klein · vlog")], sync=True)
shot("So now there were two", vid(AD, 12.0))
shot("And Teddy Fresh with Hila", vid(TF, 105.0))
shot("One couple", card("et_streamys.jpg"))

# ================= family
shot("Then the family started", card("et_dog.jpg"), flash=True)
shot("At the end of 2018", vid(PREG, 11.0), [date("DEC 2018")])
shot("And Ethan could not stop", vid(PREG, 31.0))
shot("I have to say", vid(PREG, 0), [src("h3h3Productions · we're pregnant (2018)")], sync=True)
shot("Their first son", vid(PREG, 101.0), [date("2019")])
shot("Their second son", vid(BRUR, 4.0), [date("FEB 2022")])
shot("So baby Bruce", vid(BRU, 0), [src("Ethan Klein · 2022")], sync=True)
shot("And in February 2023", card("et_selfie.jpg"), [date("FEB 2023")])
shot("By now the podcast", vid(AD, 82.0))
shot("They celebrated Hila's", vid(GLOW, 25.0))
shot("Fans watched them become", vid(BRUR, 135.0))
shot("For a lot of people", card("et_park.jpg"))
shot("and stay in love", card("wed_kiss2.jpg"))

# ================= the studio
shot("Fast forward to July 2026", vid(STU, 31.0), [date("JULY 2026")], flash=True)
shot("A build that cost", vid(STU, 22.0),
     [{"kind": "counter", "value": 600000, "prefix": "$", "at": "six hundred thousand", "tag": "NEW STUDIO", "size": 118}])
shot("Everybody's back in studio", vid(STU, 30.5), [src("H3 Show · July 2026")])
shot("From the outside", vid(STU, 46.0))
shot("A beauty brand", vid(GLOW, 36.0))
shot("But according to Hila", vid(HUPR, 6.0))

# ================= the collapse
shot("Let's line up the dates", card("et_selfie.jpg"), flash=True)
shot("Late nights", vid(HUPR, 121.0))
shot("And on October", vid(HUPR, 201.0), [date("OCT 13, 2026")])
shot("I'm still waiting", vid(HUP, 0), [UPD], sync=True)
shot("So she told him", vid(HUPR, 241.0))
shot("So back in May", vid(HUP, 0), [UPD], sync=True)
shot("and it was just the one kiss", vid(STR, 246.0))
shot("Back in May Which means", vid(STU, 56.0))
shot("Hila didn't believe", vid(HUPR, 291.0))
shot("Just so you know", vid(HUP, 0), [UPD], sync=True)
shot("First it was a kiss", card("wed_kiss.jpg"))
shot("Then by her account", vid(HUPR, 331.0))
shot("Who was it with", vid(STR, 291.0))
shot("Neither of them", card("et_night.jpg"))
shot("is now the date of separation", full(GF + "title_sep.png"))
shot("And for nine days", card("et_streamys.jpg"))
shot("Then on October 22nd", vid(ET, 112.0, ET_C), [date("OCT 22, 2026")])
shot("And that same night", vid(ET, 42.0, ET_C))
shot("My husband has been having", full(GF + "quote_ig.png"))
shot("She said she was living", full(GF + "quote_nightmare.png"))
shot("The next day the crew", vid(ET, 92.0, ET_C), [date("OCT 23, 2026")])
shot("We're disgusted", full(GF + "quote_crew.png"))
shot("And Ethan said he would", vid(STR, 301.0))
shot("and from Teddy Glow", vid(GLOW, 32.0))
shot("Everything they built", card("wed_album.jpg"))
shot("And for the fans", vid(AD, 231.0))
shot("Remember 2016", vid(FEG, 31.0))
shot("Then they watched them", card("wed_carry2.jpg"))
shot("Some of them had been", vid(PREG, 61.0))
shot("So when Hila wrote", vid(HUPR, 211.0))

# ================= divorce
shot("On November 2nd", full(GF + "title_case.png"), flash=True)
shot("She asked for joint custody", card("et_divorce.jpg"))
shot("And she asked to get", card("met_idf_bus.jpg"), [tag("HILA HACMON", "Hacmon")])
shot("A week later Ethan filed", vid(STR, 331.0), [date("NOV 9, 2026")])
shot("He agreed to joint", vid(STR, 341.0))
shot("Then on November 19th", vid(HUPR, 16.0), [date("NOV 19, 2026")])
shot("Thirty minutes", vid(HUPR, 101.0))
shot("When we started out", vid(HUP, 0), [UPD], sync=True)
shot("We built our career", vid(HUP, 0), [UPD], sync=True)
shot("and I always thought", card("et_young2.jpg"))
shot("When I found out it was", vid(HUP, 0), [UPD], sync=True)
shot("And it was just like the floor", card("wed_silhouette.jpg"))
shot("All of a sudden", vid(HUP, 0), [UPD], sync=True)
shot("I'm now divorcing", vid(HUP, 0), [UPD], sync=True)
shot("But the reality is", vid(HUP2, 0), [UPD], sync=True)
shot("Four days after", vid(HUPR, 261.0), [date("NOV 23, 2026")])
shot("And the next day November", vid(STR, 311.0), [date("NOV 24, 2026")])
shot("The affair was entirely", full(GF + "quote_fault.png"))
shot("And in early December", vid(R + "DxvQ12HcD60.mp4", 161.0, [0.12, 0.0, 1.0, 0.88]), [date("DEC 2026")])
shot("The couple that once", card("won_court.jpg"))

# ================= Ethan comes back
shot("And then on December 10th", vid(STR, 2.0), [date("DEC 10, 2026")], flash=True)
shot("Alone", vid(STR, 52.0))
shot("I got fired from", vid(S1, 0), [BACK], sync=True)
shot("Fired From a company", card("et_young2.jpg"))
shot("He said he's single", vid(STR, 81.0))
shot("And when he tried", vid(STR, 161.0))
shot("For the most part", vid(S2, 0), [BACK], sync=True)
shot("And it's obviously", vid(STR, 226.0))
shot("There was something wrong", vid(S2, 0), [BACK], sync=True)
shot("And about Hila", vid(HUPR, 151.0))
shot("We're co", vid(S3, 0), [BACK], sync=True)
shot("she has been beyond", card("et_park.jpg"))

# ================= where it stands
shot("So where are they now", vid(HUPR, 332.0), flash=True)
shot("The divorce is still open", card("et_divorce.jpg"))
shot("They share custody", card("et_dog.jpg"))
shot("Hila has her brands", vid(GLOW, 40.0))
shot("And Ethan is back on camera", vid(STR, 201.0))
shot("Put the whole thing", card("met_selfie.jpg"))
shot("a Birthright trip", vid(FUN, 22.0))
shot("2011 a channel", vid(FUN, 73.0))
shot("2012 a wedding", card("wed_kiss2.jpg"))
shot("2017 a federal", vid(WONR, 41.0))
shot("Then a podcast", vid(AD, 12.0))
shot("three kids and a six", vid(STU, 31.0))
shot("And in 2026", vid(HUPR, 46.0))
shot("Ethan Klein's whole career", card("et_streamys.jpg"))
shot("And the one person", vid(HUPR, 176.0))
shot("He said it himself", vid(STR, 251.0))
shot("This was my fault", vid(S4, 0), [BACK], sync=True)
shot("And back in 2017", vid(EC1, 171.0))
shot("God I don't even know", vid(EC1, 0), [MET], sync=True)
shot("Now he's about to", card("et_young.jpg"))
shot("So what do you think", vid(STR, 321.0))
shot("Or was Hila the real", card("met_selfie.jpg"))
shot("Tell me in the comments", full(GF + "title_main.png"))

edit = {
    "size": [1920, 1080], "fps": 30, "style": "hiphop", "look": "natural",
    "captions": {"show": False}, "transition": 0.35, "cut_lead": 0.05, "tail": 2.0,
    "music": {"file": "../nick-cannon-list/assets/audio/music_blacked.mp3", "start": 0, "volume": 0.09},
    "shots": shots,
}
(HERE / "edit.json").write_text(json.dumps(edit, indent=1), encoding="utf-8")
print(f"{len(shots)} shots")
for a, b in zip(shots, shots[1:] + [None]):
    t0 = words[a["at"]]["start"]
    t1 = words[b["at"]]["start"] if b else words[-1]["end"]
    flag = "  <-- short" if t1 - t0 < 1.0 else ("  <-- long" if t1 - t0 > 9 and "src_t" not in words[a["at"]] else "")
    print(f'{t0:6.1f} {t1 - t0:4.1f}s  {" ".join(toks[a["at"]:a["at"] + 4])[:40]:40s} {a["bg"].get("vid", a["bg"].get("img", ""))[-28:]}{flag}')
