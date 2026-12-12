"""Writes program.json for the Ethan & Hila v2 video.

    python projects/ethan-hila-v2/gen_program.py && python tools/program.py ethan-hila-v2

Soundbite times are the times in the ORIGINAL YouTube video (from its subtitles). Long videos
were downloaded in sections; SECTIONS maps a source time to the section file and its real start
(measured, since a section can start a little before the requested time).
Facts: ../ethan-hila-klein/research.md only. The affair partner is never named.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = "assets/v2/"
SECTIONS = json.loads((HERE / "sections.json").read_text(encoding="utf-8")) if (HERE / "sections.json").exists() else {}


def src(vid, t0, t1):
    """Map an original-video time range to (file, start, end)."""
    for name, (a, b, real0) in SECTIONS.get(vid, {}).items():
        if a <= t0 and t1 <= b:
            return V + name + ".mp4", round(t0 - real0, 2), round(t1 - real0, 2)
    return V + vid + ".mp4", t0, t1


def sb(vid, t0, t1, who, text):
    f, a, b = src(vid, t0, t1)
    return {"sb": f, "start": a, "end": b, "who": who, "text": text}


def say(text):
    return {"say": text}


E, H = "Ethan Klein", "Hila Klein"
ITEMS = [
    # ---------------- cold open
    sb("V97H7LFUArI", 2.85, 22.25, H, "I found out that my husband, Ethan Klein, has been having an affair for the last six months that I know of, possibly longer. This is a person that I've been in a relationship with for 20 years since I was 19, and I thought I knew him more than anybody."),
    say("That's Hila Klein. And the husband she's talking about is Ethan Klein. One half of h3h3Productions, the H3 Podcast, and one of the most famous couples YouTube ever had."),
    sb("2pBmLSEHBlw", 1929.15, 1936.95, E, "I am sorry for the pain I've caused. It was selfish, pathetic, surreal, and it was the ultimate betrayal of my wife, myself, and my family."),
    say("And here's the crazy part. Rewind almost twenty years, and this is how Ethan described the day he met her."),
    sb("Ec1syKOdlwo", 618.05, 625.3, E, "Honestly, the last thing I expected to find up there was the love of my life."),
    say("A Holocaust museum. A girl in an army uniform. A lawsuit that almost took everything. Three kids. A six hundred thousand dollar studio. "
        "And then, one night in October, all of it was gone."),
    say("This is the full story of Ethan and Hila Klein. In order. With receipts."),

    # ---------------- 2007: Israel
    say("2007. Ethan Klein is about twenty-two. A guy from Ventura, California, who studied English literature at UC Santa Cruz. "
        "That year, he goes to Israel on a Birthright trip. That's a free trip for young Jewish adults, and Israeli soldiers often join the groups for part of the way."),
    say("One of those soldiers was a nineteen-year-old named Hila Hacmon."),
    sb("Ec1syKOdlwo", 189.1, 196.4, H, "I was in the Army in Israel because it's mandatory, and everyone has got to do it."),
    say("So a couple of days into the trip, the soldiers join the group. And Ethan notices one of them right away."),
    sb("Ec1syKOdlwo", 460.7, 471.95, E, "There's this girl that is flipping tall and beautiful, and she's got these huge blue eyes, and I was like, what? And she's got like black hair that is in a crazy contrast to her blue eyes."),
    say("And where did this love story start? Not on a beach. Not at a party. The way they've always told it, it was at a Holocaust museum. Reportedly Yad Vashem, in Jerusalem."),
    sb("Ec1syKOdlwo", 42.6, 48.6, E, "Because me and Hila met at the Holocaust Museum."),
    say("Not exactly a movie meet-cute. But it worked. The trip ended, Ethan flew back home, and for a while, the whole relationship lived on a laptop."),
    sb("Ec1syKOdlwo", 806.2, 814.85, H, "We used to talk on Skype, and at night I would talk to Ethan until like really late, and my parents would always freak out."),
    say("Two countries. Two languages. A whole ocean in between. And somehow, they made it work. Years later, they ended up living together in Israel, in a small apartment, with a camera and a very weird sense of humor."),

    # ---------------- the channel
    say("In 2011, they started a YouTube channel. They called it h3h3Productions. "
        "Ethan was the loud one in front of the camera. Hila was usually behind it, filming, laughing, and quietly making the whole thing work. "
        "For a long time, almost nobody watched."),
    say("And in the middle of all that, they got married."),
    sb("DKpAI_7OMy4", 74.4, 80.45, H, "This was in October of 2012. 10, 10, 2012."),
    say("One marriage. One channel. Both of their names on it. "
        "Then the reaction videos started to blow up. Ethan in a chair, roasting the strangest corners of the internet, Hila cracking up off camera. "
        "In May 2015, they posted a video called Cya Israel. They were moving to America. And that's when everything took off."),
    say("By 2016, h3h3Productions was one of the most talked about channels on YouTube. Not bad for, in Ethan's words..."),
    sb("EaJn5wJGr6w", 53.55, 56.5, E, "We were a couple kids with a dream."),

    # ---------------- the lawsuit
    say("But the bigger they got, the bigger the target. In April 2016, a YouTuber named Matt Hosseinzadeh sued them. "
        "He said one of their reaction videos used his work without permission. And he didn't just sue Ethan. He sued both of them. A month later, they told their fans."),
    sb("fEGVOysbC8w", 0.3, 7.75, E, "Yes, we are being sued for copyright infringement, and it's been hanging over our lives like a cloud these past months."),
    say("And this wasn't about one video. Reaction videos were the whole channel. If a judge decided what they did wasn't allowed..."),
    sb("fEGVOysbC8w", 115.2, 123.9, E, "If they rule against us, we stand not only to lose a ton of money, but literally everything we built our whole career on."),
    say("Then the internet showed up. Philip DeFranco, one of the biggest news creators on YouTube, started a fundraiser for their legal costs. "
        "In three days, it raised more than one hundred and thirty thousand dollars. "
        "And Ethan was clear about why. They didn't give us money because they like us, he said. People gave because this case could decide what fair use means for everyone on YouTube."),
    say("And they didn't just spend it. They put the money into a special account, held in trust by a law firm, to help protect fair use for other creators too. "
        "They even gave it a joke name: the Fair Use Protection Account. Serious fight. Silly name. Both of them in it together."),
    say("The case dragged on for more than a year. Depositions. Motions. Lawyers. "
        "And then, on August 23rd, 2017, a federal judge in New York, Katherine Forrest, ruled. Their video was fair use, as a matter of law. "
        "The next day, they posted this."),
    sb("9eN0CIyF2ok", 21.0, 35.25, E, "After a year and a half of doing depositions, filing summaries, motions, hundreds of thousands of dollars later... dude, we won the court case."),
    say("Think about that. The biggest fight of their career, and they won it as a team. Both names on the lawsuit. Both names on the win."),

    # ---------------- podcast and brand
    say("And by then, they'd already started the next chapter. In December 2016, the first episode of the H3 Podcast went up. "
        "It grew into a full studio show. Guests. Spin-offs. A crew. And for millions of fans, it became a daily habit."),
    say("At the same time, Hila built something of her own. In July 2017, she launched Teddy Fresh, a clothing brand with her designs. "
        "Ethan tweeted that he'd never been this excited about anything. And a couple of years later..."),
    sb("y7mGWz-RfpY", 1.6, 8.15, H, "Teddy Fresh is now in stores at Urban Outfitters, and I had to come check it out in person, because it's so exciting to me."),
    say("So now there were two businesses. The podcast, with Ethan at the center. And Teddy Fresh, with Hila at the center. "
        "And each one fed the other. One couple, two companies, and the couple was the glue."),

    # ---------------- family
    say("Then the family started growing. At the end of 2018, they told the audience they were pregnant. And Ethan could not stop talking about her."),
    sb("EtgxTKuN018", 248.75, 254.75, E, "I have to say, it's been such a joy. Hila has been radiant, she's been beautiful."),
    say("Their first son, Theodore, was born in June 2019. Their second son, Bruce, arrived in February 2022."),
    sb("PCJSDkCH9fs", 88.9, 94.7, E, "So, baby Bruce is here. It was a crazy experience."),
    say("And in February 2023, they announced a third baby, their son Sunny. "
        "By now, the podcast felt like a family show. They went through their old wedding photos on air. They celebrated Hila's business on air. "
        "Fans watched them become parents on air. For a lot of people, Ethan and Hila were proof you could build a business with your partner, raise a family, and stay in love, all in public."),

    # ---------------- the studio
    say("Fast forward to July 2026. The show comes back from a break, and the crew walks into a brand new studio. A build that cost around six hundred thousand dollars."),
    sb("PWrDg8cLYgQ", 3.55, 8.45, E, "Everybody's back in studio. But not the same studio. New studio."),
    say("From the outside, this was the peak. Bigger studio. Bigger show. A beauty brand, Teddy Glow, that Hila had launched just months earlier. "
        "But according to Hila, something had already gone wrong."),

    # ---------------- the collapse
    say("Let's line up the dates, using Hila's own account. She says that earlier in 2026, she started getting suspicious. Late nights. Chatting with people. Ethan pulling away. "
        "And on October 13th, she finally pushed. She wanted to see his messages."),
    sb("V97H7LFUArI", 397.25, 407.3, H, "I'm still waiting. I need to see the messages. And he finally handed me the phone, and I looked on WhatsApp, on text messages. There's nothing. He deleted everything."),
    say("So she told him to tell her what was going on. And according to Hila, this was the first version she got."),
    sb("V97H7LFUArI", 433.05, 444.8, H, "So back in May, there was an incident with this person. We kissed one time when I was drunk, and it was just the one kiss, and I freaked out, and that's all that ever happened."),
    say("Back in May. Which means, if her account is right, that by the time fans saw that shiny new studio in July, something had already happened. Hila didn't believe the story. A few days later, she messaged him."),
    sb("V97H7LFUArI", 524.7, 530.25, H, "Just so you know, I don't believe it was just a kiss. And then he replied, it wasn't. I'm so sorry."),
    say("First it was a kiss. Then it was more. Then, by her account, it was a full affair that lasted at least six months. "
        "Who was it with? Ethan later said it was an employee. Neither of them has publicly named that person, so we won't either."),
    say("October 13th, 2026 is now the date of separation in their divorce papers. And for nine days, the public knew nothing."),
    say("Then, on October 22nd, Ethan announced the H3 Podcast was going on an indefinite hiatus. And that same night, Hila posted on Instagram. "
        "My husband has been having an affair. I have been fed lie after lie for months. "
        "She said she was living a nightmare she can't wake up from, and called it a profound betrayal."),
    say("The next day, the crew spoke. We're disgusted by Ethan's actions, they wrote. We all deserved better. Hila, us, and you. "
        "And Ethan said he would remove his ownership from the podcasts, from Teddy Fresh, and from Teddy Glow. "
        "Everything they built together, he was signing his name off of."),
    say("And for the fans, this one hit different. Remember 2016? When Ethan and Hila got sued, people literally paid to protect this couple. "
        "Then they watched them get married, become parents, and build a business, all on the internet. Some of them had been watching for over ten years. "
        "So when Hila wrote that she'd been fed lie after lie, a lot of fans felt like the story they'd been watching every week wasn't the whole story."),

    # ---------------- divorce
    say("On November 2nd, Hila filed for divorce in Los Angeles. She asked for joint custody, spousal support, and for Ethan to pay her legal fees. "
        "And she asked to get her maiden name back. Hacmon. "
        "A week later, Ethan filed his response. He agreed to joint custody, but asked the court not to award financial support to either side."),
    say("Then, on November 19th, Hila posted a video called, an update. Thirty minutes, alone on camera, in her own words."),
    sb("V97H7LFUArI", 25.25, 27.2, H, "When we started out, we didn't have anything."),
    sb("V97H7LFUArI", 32.95, 40.6, H, "We built our career together, family, kids, the whole entire thing, and I always thought we would grow all together."),
    sb("V97H7LFUArI", 40.65, 53.95, H, "When I found out, it was like my whole entire life just shattered in front of me. And it was just like the floor just disappeared. All of a sudden, I realized that this person has been lying to me every single day."),
    sb("V97H7LFUArI", 68.05, 69.8, H, "I'm now divorcing Ethan."),
    sb("V97H7LFUArI", 1552.55, 1557.5, H, "But the reality is that I'm now a single mom with three kids and four dogs."),
    say("Four days after that video, Hila said she was stepping away from the new show. She said she loves the crew like her own family. "
        "And the next day, November 24th, Ethan posted his first real admission. The affair was entirely my fault, he wrote. I am sorry for the pain I've caused. "
        "And in early December, a judge signed an order splitting one of their investment accounts fifty-fifty. "
        "The couple that once fought a federal lawsuit side by side was now on opposite sides of a court case."),

    # ---------------- Ethan comes back
    say("And then, on December 10th, 2026, Ethan went live. A stream called, I'm back. Alone. No Hila. No original crew. And he didn't sugarcoat where things stood."),
    sb("2pBmLSEHBlw", 1011.28, 1012.8, E, "I got fired from the company."),
    say("Fired. From a company that started in 2011 as a tiny channel the two of them made together. "
        "He said he's single now, and in therapy. And when he tried to explain why he did it, he stopped himself."),
    sb("2pBmLSEHBlw", 1773.4, 1792.2, E, "For the most part, I just, I failed as a person. And it's obviously something in me was missing. There was something wrong with me, something fundamentally, some deep insecurity."),
    say("And about Hila, he said this."),
    sb("2pBmLSEHBlw", 1996.25, 2005.0, E, "We're co-parents now. And even in her righteous indignation, she has been beyond graceful in her approach to me as her children's father."),

    # ---------------- where it stands
    say("So where are they now? Separated. The divorce is still open in Los Angeles, with no ruling yet on support or property. "
        "They share custody of their three sons. Hila has her brands, Teddy Fresh and Teddy Glow. And Ethan is back on camera, for the first time since 2011, without her."),
    say("Put the whole thing together. 2007, a Birthright trip and a soldier with blue eyes. 2011, a channel. 2012, a wedding. 2017, a federal court win, together. "
        "Then a podcast, two brands, three kids, and a six hundred thousand dollar studio. "
        "And in 2026, an affair with someone inside the very business they built together."),
    say("Ethan Klein's whole career was a partnership. And the one person he couldn't afford to lose was the one he betrayed. He said it himself."),
    sb("2pBmLSEHBlw", 2331.35, 2333.0, E, "This was my fault."),
    say("And back in 2017, sitting next to her, telling the story of how they met, he said this."),
    sb("Ec1syKOdlwo", 1001.75, 1004.6, E, "God, I don't even know where I would be if we never met."),
    say("Now, he's about to find out. So what do you think? Can Ethan Klein's career survive without Hila? Or was Hila the real reason it worked all along? Tell me in the comments."),
]

prog = {"voice": "en-US-AndrewMultilingualNeural", "rate": "+12%", "pitch": "+1Hz", "items": ITEMS}
(HERE / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False), encoding="utf-8")
n = sum(len(i["say"].split()) for i in ITEMS if "say" in i)
b = sum(i["end"] - i["start"] for i in ITEMS if "sb" in i)
print(f"{len(ITEMS)} items, {n} narration words (~{n / 175:.1f} min), {sum('sb' in i for i in ITEMS)} soundbites ({b:.0f} s)")
