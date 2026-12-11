# Daily research — the procedure

Runs every day at **2:00 PM Pakistan time** as a cloud scheduled task, and also whenever
someone says "research abhi karo". Budget: about an hour of real research. Output goes in
`research/<YYYY-MM-DD>/` (date in Pakistan time) and `research/LATEST.md`.

## 0. Load the brain (5 min)
Read, in this order:
1. `library/VIRAL-DNA.md` — what wins, with numbers
2. `sauce/our-formula.md` — our title templates, thumbnail rules, script structure
3. `playbook/scoring.md` — how to score
4. `produced.md` — topics already made (never suggest again)
5. The last 14 days of `research/*/top3.md` — don't repeat a suggestion

## 1. Collect raw signals (5 min)
```
python tools/collect.py
```
Then read `research/<today>/raw.md`. It has competitor uploads, Google News, celebrity and
hip-hop gossip feeds, Google Trends and Reddit, plus a "who is being talked about" heat list.
Some sources fail on some days; that's listed at the bottom and is fine.

## 2. Go wide on the web (25–35 min)
Use WebSearch and WebFetch. Do **at least 30 searches/reads**. Cover:

- **X / Twitter:** search `site:x.com <name>` and "<name> trending" for the names in the heat
  list. Also search for what Pop Base, Pop Crave, DailyLoud, Kurrco, The Shade Room,
  HipHopAllDay and Akademiks are posting about men in hip-hop/R&B/Hollywood.
- **Instagram / Facebook:** these can't be read directly. Search for news articles that
  quote Instagram posts or stories ("posted on Instagram", "Instagram story", "IG live").
- **Celebrity news:** TMZ, Page Six, People, E! News, Us Weekly, Hollywood Life, Bossip, The
  Jasmine Brand, Baller Alert, XXL, Complex, Vibe, HotNewHipHop, AllHipHop.
- **Google News:** "rapper girlfriend", "baby mama", "split", "divorce", "custody",
  "paternity", "engaged", "secret child", "ex speaks out", "age gap" — last 72 hours.
- **YouTube:** what did SLOAN and Ryan Neptune upload in the last week, and how is it doing?
  What male subjects appear in YouTube search results for "<name> dating history" and
  "<name> list" — and their view counts?
- **Evergreen bench:** pick 3–5 names from `library/subjects/index.json` with no news peg
  today but strong depth, so there's always a strong evergreen option.

Write down every candidate as you go: man's name, news peg (with link), why it could carry
15–25 minutes.

## 3. Shortlist and score (10 min)
- 10–20 candidates → score each with `playbook/scoring.md`.
- For each, check `library/competitors/*.csv` (search the CSV for his name): has SLOAN or
  Ryan Neptune covered him? Views and outlier? Put the link in.
- Keep the **top 3** and 3 **reserves**.

## 4. Build the top 3 (15 min)
For each of the top 3:
1. Run `python tools/pick_style.py --story <type> [--n N] [--name NAME]` for thumbnail style
   and caption options.
2. Create or update `library/subjects/<slug>.md` from `_TEMPLATE.md`: the sourced
   relationship timeline. Every row needs a link. Gaps stay gaps.
3. Write the topic block (format below).

## 5. Write the outputs
- `research/<date>/report.md` — **the full picture of the niche today**: what's moving, who's
  trending and why, what competitors posted and how it's doing, all candidates with scores,
  and anything worth watching tomorrow.
- `research/<date>/top3.md` — the 3 topic blocks + the 3 reserves (one line each).
- `research/LATEST.md` — copy of today's `top3.md` with the date at the top.

### Topic block format
```
## 1. <A-style title>   🔥 if high ceiling
**Alt title (Neptune style):** <B-style title>
**Score:** 82/100 — name 20 · depth 18 · peg 12 · DNA 10 · spine 10 · gap 6 · heat 6
**Format:** The List / What Happened To / Dark History / Inside
**Why now:** <the news peg in one or two lines> (links)
**Why it lasts:** <why this is still watchable in 3 years>
**The spine:** <the one repeating pattern>
**Comparable:** <closest SLOAN/Neptune video, views, outlier, link> or "untouched"
**Thumbnail:** <style code + name> · caption: "<2–4 words>" · faces: <who>
**Chapters (≈20 min):**
  0:00 cold open — <the most shocking fact>
  1:00 why now + the spine
  2:00 <years> — <partner> — <what happened>
  ...
  18:00 the pattern + where he is now
**Key facts (sourced):** bullets, each with a link
**Risk:** none / legal: court records only / one disputed claim (say which)
```

## 6. Weekly refresh (Mondays only)
```
python tools/build_library.py
```
If the top patterns changed, update `library/VIRAL-DNA.md` in plain words.

## 7. Save
```
git add -A
git commit -m "research: <date>"
git push origin HEAD:main
```
If pushing to `main` is refused, push to `research/<date>` instead and say so at the top of
`report.md`.

## Rules — never break these
- **Men only** as the subject of a video.
- **Nothing invented.** Every fact has a named source and a link. "Reported" / "alleged" /
  "confirmed" used correctly. If two sources disagree, say so.
- Subjects with `legal: true`: court filings and verdicts only.
- No minors as the focus of any topic.
- Don't suggest anything in `produced.md` or in the last 14 days of suggestions, unless a
  big new development happened — then say so explicitly.
