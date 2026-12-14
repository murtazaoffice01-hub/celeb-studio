"""Writes program.json for "The DARK History of Leonardo DiCaprio's Girlfriends (THE AGE GAP LIST)".

    python projects/dicaprio-v2/gen_program.py && python tools/program.py dicaprio-v2

Soundbite times are times in the original YouTube video (from its auto-subtitles).
Only Leo and the women themselves speak. Facts: research.md (every date/age checked on a page).
Rumours are said as "reported". Leo was born November 11, 1974.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = "assets/v2/"


def sb(vid, t0, t1, who, text):
    return {"sb": V + vid + ".mp4", "start": t0, "end": t1, "who": who, "text": text}


def say(text):
    return {"say": text}


L = "Leonardo DiCaprio"
ITEMS = [
    # ---------------- cold open
    say("Gisele, nineteen when they met. Bar Refaeli, twenty. Blake Lively, twenty-three. Toni Garrn, twenty. Nina Agdal, twenty-four. Camila Morrone, twenty. "
        "Different women. Different countries. Different decades. And one man who just keeps getting older."),
    sb("tYOdfQJd_P4", 471.45, 472.55, L, "That's true."),   # 60 Minutes 2013, told "you're not getting any younger"
    say("In 2019, somebody on Reddit put it all on one chart. His age going up, year after year. Hers, stuck at a ceiling. And the ceiling was twenty-five."),
    say("It was posted on the dataisbeautiful forum, and it got more than twenty thousand upvotes. According to that chart, the average age of his girlfriends was just under twenty-three."),
    say("It went viral. Then it went viral again. Because every few years, Leonardo DiCaprio seemed to prove it right."),
    sb("tYOdfQJd_P4", 221.05, 222.95, L, "Well, you can't believe what you read."),
    say("And along the way, we're keeping score. For every woman, two numbers. How old Leo was, and how old she was. Watch the gap. Because the gap only goes one way."),
    say("Okay. So let's not believe what we read. Let's look at the receipts. Every relationship, in order. How it started, how old she was, and how old she was when it ended."),
    say("Because the most interesting part of this story isn't the rule. It's what happened when, for the first time in twenty-five years, a girlfriend turned twenty-six. And stayed."),
    say("This is the dark history of Leonardo DiCaprio's girlfriends. The age gap list."),

    # ---------------- Leo before the list
    say("Leonardo DiCaprio was born in Los Angeles in November 1974. He was acting in commercials as a kid, and by his teens he was already being nominated for an Oscar. "
        "Then came 1997. Titanic. The biggest movie in the world. And overnight, a twenty-three-year-old became the most famous face on the planet."),
    say("They called it Leomania. Screaming fans. Magazine covers. Teenagers taping him to their walls. And when reporters asked him how he was dealing with all of it..."),
    sb("_Oxp6absIhY", 40.3, 46.4, L, "I don't really know. I don't know how I'm handling it. I'm just sort of dealing with it as it comes, like, on a day-to-day basis."),
    say("He even got chased through a museum in Paris by a crowd of fans."),
    sb("_Oxp6absIhY", 57.0, 61.0, L, "Yeah, yeah, it was pretty hilarious. I was like whizzing by the Mona Lisa."),
    sb("_Oxp6absIhY", 49.45, 51.2, L, "Absolutely. Yeah, I do all the time."),
    say("That was him, asked if he could still go out in public. Sure he could. But everywhere he went, there were cameras. And everywhere there were cameras, there was a model next to him."),
    say("So this is the guy. Young, rich, famous, and suddenly every woman in the world knew his name. Years later, he described the whole thing like this."),
    sb("tYOdfQJd_P4", 17.7, 25.8, L, "I look at being an actor as an incredible opportunity. I think that it's almost like winning the lottery in a lot of ways."),
    say("And the first big relationship of the lottery years started in 1999."),

    # ---------------- Gisele
    say("Gisele Bundchen. A Brazilian model who was about to become the biggest supermodel in the world. "
        "She was born in July 1980. When they met in 1999, she was nineteen. Leo was twenty-four. And here's how she described him, right at the start."),
    sb("XU9omFwiLTw", 0.0, 8.6, "Gisele Bundchen", "I met him a few months ago with one of my best friends in New York, and he was just like a very nice guy, and he's almost my age, so we kind of got along together."),
    say("Almost my age. Remember that line, because it's the last time anyone on this list says it."),
    say("For five years, they were Hollywood's golden couple. Runways, premieres, vacations. In 2004, People magazine put them on its list of the most beautiful couples. "
        "And in 2005, Gisele went with him to the Oscars, when he was nominated for The Aviator."),
    say("From the outside, it looked perfect. But Gisele later said that, on the inside, she was going through panic attacks and depression. "
        "She started changing her life. Less smoking, less drinking, less work. And in her memoir, Lessons, she wrote about the moment she realized where the relationship was going."),
    say("Was I alone in wanting to do some serious soul-searching while he stayed the same? In the end, unfortunately, the answer was yes."),
    say("While he stayed the same. They split in 2005. Gisele had turned twenty-five that summer. Leo was thirty."),
    say("Scoreboard. Leo, thirty. Gisele, twenty-five. The gap, almost six years. Remember that number, because it's the smallest gap you're going to see in this entire video."),
    say("Gisele went on to marry Tom Brady in 2009. They had two kids, and divorced in 2022. And Leo? By the end of 2005, Leo was already in Las Vegas."),

    # ---------------- Bar Refaeli
    say("November 2005. A party in Las Vegas for members of U2. That's where Leo met Bar Refaeli, an Israeli model. She was twenty years old. He had just turned thirty-one."),
    say("This one got serious. In 2007, he went with her to Israel. They met the president, Shimon Peres. They visited her hometown. "
        "And when Leo talked about Israel later, he talked about it like a guy who'd been there with someone he cared about."),
    sb("Xh4adRKtCUA", 29.85, 34.95, L, "Israel was great. I had a great time there. I mean, how could you not love that place?"),
    say("But talking about her? Different story. In 2009, Bar landed the cover of the Sports Illustrated swimsuit issue, and went on David Letterman. He asked her how she met Leonardo."),
    sb("fkTcfHb7pwk", 239.8, 240.55, "Bar Refaeli", "You cannot."),
    say("He tried again."),
    sb("fkTcfHb7pwk", 243.85, 246.1, "Bar Refaeli", "You can. I'm not gonna respond."),
    say("And when an Israeli reporter played a word association game with Leo, and the word was Bar..."),
    sb("Xh4adRKtCUA", 118.3, 123.0, L, "Let's see. I knew you're gonna get to that. No comment."),
    say("No comment. That's the DiCaprio method. Say nothing. Let the photos talk. "
        "They split in 2009, when she was twenty-four. They got back together in 2010. And in May 2011, it was reported they had ended it for good, and would stay friends. "
        "Bar Refaeli was twenty-five."),
    say("Scoreboard. Leo, thirty-six. Bar, twenty-five. The gap, almost eleven years. It doubled."),
    say("Bar Refaeli married Israeli businessman Adi Ezra in 2015. They have three kids."),
    say("Two serious relationships. Two women who were twenty-five when it ended. At this point, it's a coincidence. But watch what happens next."),

    # ---------------- Blake
    say("2011. Leo is thirty-six. And the next name is Blake Lively, the star of Gossip Girl. She was twenty-three. Before Leo, she'd spent about three years with her Gossip Girl co-star, Penn Badgley. "
        "That summer they were photographed together in Italy, holding hands. It was short. By October it was reportedly over, and Blake started dating Ryan Reynolds. "
        "They got married less than a year later, and they're still married today."),
    say("Scoreboard. Leo, thirty-six. Blake, twenty-four by the end. The gap, almost thirteen years."),

    # ---------------- Erin
    say("Then, in December 2011, Victoria's Secret Angel Erin Heatherton. She was twenty-two. Leo was thirty-seven. "
        "They went to Hawaii. They went to Cannes. On paper, it was the same story as before. Supermodel, twenties, private vacations, and almost no public comments."),
    say("Scoreboard. Leo, thirty-seven. Erin, twenty-three. The gap, fourteen years."),
    say("It lasted until November 2012. She was twenty-three. Years later, Erin said Victoria's Secret had told her to lose weight before her last shows, and she walked away from that world. "
        "Today she's married, a mom, and runs a fitness studio in Chicago."),

    # ---------------- Toni
    say("2013. Leo is thirty-eight. And the new girlfriend is German model Toni Garrn. She was twenty. Almost eighteen years younger."),
    say("This was one of his longer ones, about a year and a half. Concerts, vacations, the south of France. There were even reports they were moving in together. "
        "Then, in late 2014, it was reported they had split. Toni was twenty-two. Leo had just turned forty."),
    say("Scoreboard. Leo, forty. Toni, twenty-two. The gap, almost eighteen years."),
    say("Toni later married British actor Alex Pettyfer, in 2020. They have a daughter, and in 2023 she announced they were divorcing."),
    say("And this is where the internet really started paying attention. Because Leo was forty. And the women weren't getting any older."),

    # ---------------- Kelly
    say("In 2015, it was model and actress Kelly Rohrbach. She was twenty-five. They were photographed together in New York that June, at an after-party for the fashion awards. "
        "By December, it was reportedly over. The reason given? Busy schedules. Kelly went on to play CJ Parker in the Baywatch movie, and later married into the Walton family."),
    say("Ended at twenty-five. Again. Scoreboard. Leo, forty-one. Kelly, twenty-five. The gap, fifteen years."),
    say("Around that time, a magazine asked him about marriage. He was forty-one. And he said you can't predict marriage, you can't plan it. It's going to happen when it happens."),
    say("And while all this was happening, Leo's career was hitting its peak. In February 2016, he finally won his Oscar, for The Revenant."),
    sb("xZT0m8k9_3g", 15.66, 19.51, L, "This film, it was such a big part of my life. It really was."),

    # ---------------- Nina
    say("May 2016. Three months after the Oscar. Leo is forty-one. And he's seen with Danish model Nina Agdal. She was twenty-four."),
    say("They spent a year together. Beach days in Malibu. Thanksgiving in Charleston. In the summer of 2016, they were even in a car accident together in the Hamptons. Both of them were okay."),
    say("And then, in May 2017, the split. Reports said it was amicable, and that Leo just wasn't ready to take the next step. "
        "Nina Agdal had turned twenty-five two months earlier."),
    say("Scoreboard. Leo, forty-two. Nina, twenty-five. The gap, seventeen years."),
    say("Nina is now married to Logan Paul. They have a daughter together. Meanwhile, the next woman on this list was still in her teens when Leo started dating Nina."),

    # ---------------- Camila
    say("December 2017. Leo is forty-three. And he's linked to Camila Morrone, an Argentine American model and actress. She was twenty. The age gap? Twenty-three years."),
    say("And this time, the public didn't stay quiet. In July 2019, Camila posted an old photo of Humphrey Bogart and Lauren Bacall, a famous Hollywood couple with a big age gap. "
        "The comments exploded. People wrote that it would be over the minute she turned twenty-five. So she answered."),
    sb("khALLbGjOT0", 4.3, 19.5, "Camila Morrone", "I just read some of the comments on my Instagram, and my God, people are so mean, and like full of anger with people that they know nothing about."),
    sb("khALLbGjOT0", 24.05, 29.75, "Camila Morrone", "I just hope on this Friday that people learn to live with a little less hatred."),
    say("A few months later, she told the Los Angeles Times that there are so many relationships in Hollywood with big age gaps, and that anyone should be able to date who they want to date."),
    say("And in February 2020, Leo did something he almost never does. He brought her to the Oscars. Their first official event together."),
    say("This was the longest relationship he'd had since Gisele. Four years. Five, by some counts. They reportedly spent lockdown together. Vacations in Saint-Tropez. People started saying this one was different. Maybe this was the one that breaks the rule."),
    say("Camila Morrone turned twenty-five in June 2022."),
    say("On August 31st, 2022, it was reported that they had split."),
    say("Scoreboard. Leo, forty-seven. Camila, twenty-five. The gap, twenty-three years. The biggest one yet."),
    say("Three months. That's how long it took. And the internet lost its mind. Somebody updated the Reddit chart with one more line. The jokes wrote themselves. "
        "To be fair, nobody knows who ended it, or why. Neither of them ever said. But the timing was impossible to ignore."),
    say("Camila went on to get an Emmy nomination for Daisy Jones and the Six, and in 2024 she started dating Cole Bennett. And Leo? Within weeks, there was a new name."),

    # ---------------- Gigi
    say("September 2022. Reports said Leo and Gigi Hadid were, quote, getting to know each other. They were seen together at New York Fashion Week, at parties in Milan. "
        "And here's the twist. Gigi was twenty-seven. If it was real, this was the first time in decades that Leo was seen with a woman over twenty-five."),
    say("But it never became official. By January 2023, reports said they weren't exclusive. And by spring, it had faded away. Neither of them ever confirmed it. "
        "So the one time the rule looked broken, it wasn't even a relationship. It was a rumor."),
    say("And then, in the summer of 2023, Leo was seen with one of Gigi's friends."),

    # ---------------- Vittoria
    say("Vittoria Ceretti. An Italian supermodel, discovered at fourteen through a modeling contest, who has been on the cover of Vogue more than twenty times."),
    sb("9QjuhE2epio", 0.1, 2.5, "Vittoria Ceretti", "Hello Vogue. This is Vittoria Ceretti."),
    say("In August 2023, they were photographed getting ice cream in Santa Barbara, and then kissing at a club in Ibiza. "
        "She had just come out of a marriage to a music producer. She was twenty-five. Leo was forty-eight."),
    say("Scoreboard, day one. Leo, forty-eight. Vittoria, twenty-five. The gap, almost twenty-four years. The biggest gap on this entire list."),
    say("Twenty-five. Exactly the number. So the internet did the math. Give it a year. Maybe less."),
    say("But a year went by. Then two. In November 2024, Leo turned fifty, and she was there. A reporter had asked him a few months before how he got to almost fifty."),
    sb("-Eyg8rBlktM", 3.35, 4.45, L, "I have no idea."),
    say("In March 2025, Vittoria gave a rare interview to Vogue France. She said being called somebody's girlfriend was extremely annoying. "
        "She said they met in Milan, and that she preferred not to go into details. And when they asked if she'd seen Titanic? Who hasn't seen it? It's an iconic film."),
    say("In that same year, Leo did an interview with Esquire. Director Paul Thomas Anderson told him his emotional maturity was thirty-two. And Leo said that at fifty, he felt emotionally thirty-five. "
        "The internet did not let that one go."),
    say("And here's what Vittoria has said about herself, the kind of person she is with the people she lets in."),
    sb("9QjuhE2epio", 224.95, 234.45, "Vittoria Ceretti", "I love to be the first friend that my friends call. I love to be the one that they talk to, and they can confide into. They feel like they can trust."),

    # ---------------- 2026, the twist
    say("June 2024, she turned twenty-six. June 2025, twenty-seven. And the jokes changed. Now it wasn't, when will he leave. It was, why hasn't he?"),
    say("At the Golden Globes in January 2026, the host, Nikki Glaser, looked straight at him and said his career was so impressive, he did it all before his girlfriend turned thirty. Leo laughed and nodded along."),
    say("And then, in March 2026, he broke his own rule. For years, Leo kept his girlfriends off the red carpet. "
        "But at the 2026 Oscars, nominated for One Battle After Another, Vittoria was there. She skipped the carpet. But inside, they sat together, in front of the whole world. Their first awards show as a couple."),
    say("June 2026. Vittoria Ceretti turned twenty-eight. Scoreboard. Leo, fifty-one. Vittoria, twenty-eight, and counting. Three years together. And the first girlfriend in decades to be with him past twenty-five."),
    say("So what's going on now? In the last few weeks, reports have said Leo is under pressure to finally commit. "
        "An insider claimed Vittoria still hopes to get married, and that most of his friends are finally settling down. "
        "Other reports said he was engaged. Sources close to Leo shot that down. And neither of them has said a word."),
    say("Which, if you've watched this far, is exactly what you'd expect."),

    # ---------------- the pattern
    say("So let's put the whole list together. Gisele, twenty-five when it ended. Bar, twenty-five. Blake, twenty-four. Erin, twenty-three. Toni, twenty-two. Kelly, twenty-five. Nina, twenty-five. Camila, twenty-five."),
    say("Eight women. Not one of them past twenty-five when it was over. Over twenty years, Leo went from twenty-four to forty-eight. And the age of the women barely moved."),
    say("Now, is it a rule? Leo has never said there's a rule. Some writers called it a coincidence. And these were all adult women who chose to be with him, and most of them went on to great careers, marriages and families."),
    say("But here's what Leo has always said, every single time somebody asks about his love life."),
    sb("tYOdfQJd_P4", 198.35, 203.3, L, "I'm quite used to that kind of stuff. I didn't find it hard at all."),
    say("And when they asked him straight up about marriage..."),
    sb("tYOdfQJd_P4", 461.9, 463.65, L, "I would never answer that question."),
    say("Is it on the cards, one day?"),
    sb("tYOdfQJd_P4", 464.95, 466.65, L, "I'm sure it will be."),
    say("He said that in 2013. He was thirty-eight. He's fifty-two now. And for the first time, the woman next to him is older than the rule."),
    say("So what do you think? Is Vittoria the one who finally changes Leonardo DiCaprio? Or is this just a longer version of the same story? Tell me in the comments."),
]

prog = {"voice": "en-US-AndrewMultilingualNeural", "rate": "+12%", "pitch": "+1Hz", "items": ITEMS}
(HERE / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False), encoding="utf-8")
n = sum(len(i["say"].split()) for i in ITEMS if "say" in i)
b = sum(i["end"] - i["start"] for i in ITEMS if "sb" in i)
print(f"{len(ITEMS)} items, {n} narration words (~{n / 175:.1f} min), {sum('sb' in i for i in ITEMS)} soundbites ({b:.0f} s)")
