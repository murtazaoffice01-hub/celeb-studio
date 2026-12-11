# "Video banao" — the full package for one topic

Everything lands in `projects/<slug>/` (slug = short kebab name, e.g. `nba-youngboy-list`).
Ask only what's missing: which topic (a number from `research/LATEST.md`, or a name), target
length (default 20 min), A-style or B-style title as the lead (default: both offered).

## 1. research.md
Start from `library/subjects/<slug>.md` if it exists; otherwise create it from
`_TEMPLATE.md` first. Then add anything new from a fresh search (last 30 days). Every fact
has a link. This file is the only source the script may use.

## 2. script.md — the voiceover
- Length: **150 words per minute.** 15 min ≈ 2,250 words · 20 min ≈ 3,000 · 25 min ≈ 3,750.
- Structure from `sauce/our-formula.md`:
  cold open (most shocking fact, out of order) → why now + the spine → chronological
  chapters, one relationship each, 90–150 seconds → the pattern named → where he is now →
  question for the comments.
- Voice: documentary storyteller. Second person sometimes ("you remember..."). Short
  sentences. A mini-hook at the end of every chapter that pulls into the next.
- Every chapter restates the spine number ("She was 19. He was 24. Remember that number.").
- Use "reportedly" / "allegedly" exactly as `research.md` supports.
- Markdown headings = chapter names (they become chapter cards). Editor notes go in
  `[square brackets]` — the voiceover tool skips them. Example:
  `[ON SCREEN: Page Six headline, 14 Mar 2019]`

## 3. titles.md
5 options, ranked:
- 2 × SLOAN style (A-templates in `sauce/our-formula.md`), checked against
  `library/VIRAL-KEYWORDS.md`
- 2 × Ryan Neptune style (B-templates), incl. the trailing ".." variant
- 1 × wildcard
Each under 70 characters where possible; the name in the first 3 words.

## 4. thumbnail.md
1. `python tools/pick_style.py --story <type> ...` → primary + alternate style, 5 captions.
2. Write: chosen style, caption, which faces (with links to usable photos), which receipt
   items go in the collage, where the red circle/arrow goes.
3. **AI image prompt** (for Midjourney / Ideogram / ChatGPT image), one per style, describing
   the layout, colours and text exactly. Real faces must come from real photos composited
   in an editor; the prompt is for background/collage/layout.

## 5. description.md
- 2–3 sentence hook paragraph (contains the name + "dating history" / "relationships").
- Chapters with timestamps (from the script headings, estimated at 150 wpm).
- Sources list (every link from `research.md`).
- 10–15 tags.

## 6. broll.md — shot list
For every chapter: the photos, headlines, tweets/posts and documents to show, with links.
Mark which are news photos (licence needed or use under commentary/fair-use judgment) and
suggest stock alternatives (Storyblocks / Envato search terms) for generic shots.

## 7. Voiceover (free)
```
python tools/voiceover.py <slug>
```
→ `projects/<slug>/out/voiceover.mp3` + `voiceover.srt` (captions synced to the audio).
Default voice `en-US-AndrewMultilingualNeural`; `--list` shows others.

## 8. Log it
When the creator says the video is made or uploaded, add a line to `produced.md`.
