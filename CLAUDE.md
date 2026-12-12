# Celeb Studio — instructions for Claude

This repo is a faceless YouTube production system for **male celebrity relationship-history
videos** (rappers, actors, singers, musicians), 15–25 min, voiceover storytelling. The
creator talks to you in Roman Urdu or English. **Always reply in Roman Urdu or English —
never in Devanagari/Hindi script**, even if their message arrives in Devanagari.

Before any command below: `git pull` so you have the latest daily research.

## Commands

| The creator says | You do |
|---|---|
| **"setup karo"** | `python tools/check_setup.py`, then confirm everything is OK. |
| **"new topics"** / "naye topics" / "aaj ke topics" | Read `research/LATEST.md`. Present the 3 topics in Roman Urdu: title (A + B), score, why now, why it lasts, thumbnail idea, comparable competitor video. If `LATEST.md` is more than 36 hours old, say so and offer to run the research now. |
| **"research abhi karo"** | Run `playbook/daily-research.md` end to end, then present the top 3. |
| **"video banao <topic # or name>"** | Run `playbook/video-package.md`. Ask only what's missing. |
| **"is ki voice banao"** | **Premium (the creator's choice):** if `.env` has `AI33_API_KEY`, run `python tools/voice_ai33.py <slug>` (voice from `AI33_VOICE`, speed 1.0). It writes the same `out/voiceover.mp3` + `out/words.json` with the same word numbering, so the edit doesn't change. If there's no key, say so and offer the free voice: `python tools/voiceover.py <slug>` (Andrew, `+12%`, `+1Hz`). Never ask the creator to paste the key in chat — they put it in `.env` themselves. |
| **"voice dhoondo <style>"** | `python tools/voice_ai33.py --find "<style words>"` — show names + preview links. Library voices or a clone of the creator's OWN voice only. **Never clone a real creator or celebrity** (SLOAN, Ryan Neptune, anyone): it's impersonation and gets channels removed. Offer the closest library voice instead. |
| **"video render karo <slug>"** | Write `projects/<slug>/edit.json` (shots anchored to word indices — see the docstring of `tools/render_video.py` and `projects/ray-j-sample/edit.json`), then `python tools/render_video.py <slug>`. See **Edit style** below. Frame-check before handing over. Stock from Storyblocks goes in `projects/<slug>/assets/` (git-ignored, never commit). |
| **"thumbnail ideas <slug>"** | `python tools/pick_style.py --story <type> ...` + write `thumbnail.md` |
| **"ye video bana li" / "upload kar di"** | Append to `produced.md`: date, subject, title used, link if given. Commit + push. |
| **"subject dhoondo"** | Pick 5 men from `library/subjects/index.json` not in `produced.md`; for each, check `library/competitors/*.csv` coverage and give a quick score. |
| **"library update karo"** | `python tools/build_library.py`, then update `library/VIRAL-DNA.md` if conclusions changed. |
| **"report dikhao"** | Summarise `research/<latest date>/report.md` — the whole niche picture today. |

## Edit style (the creator's rules, from feedback on the first sample)

- **Realistic, not "AI".** `"look": "natural"` (default): real colours, no film grain, no RGB
  glitch, no zoom punch, light vignette. The creator said grain + glitch + dark grade made real
  clips look AI-made. Overlays still fade/slide in (`"style": "hiphop"`); no flashes, shake or bounce.
- **No word captions** (`"captions": {"show": false}`). On-screen text is only: a small name
  lower-third, a small year tag, the money counter, the final title. Keep text compact and crisp
  (the renderer's sizes); never big stamps.
- **Smooth, never jumpy.** Every shot crossfades into the next (`"transition": 0.45`). Every shot
  has a slow zoom, alternating in (`[1.0, 1.06]`) and out (`[1.07, 1.0]`), on clips and photos.
  Shots of 2–5 s; if a picture would last under 2 s, merge it with a neighbour.
- **No channel logos on screen.** Reframe them out with `"crop"` (E! NEWS bottom-right, AP / Rap-Up
  / TVC top-right, show bugs bottom-left). News packages that show a photo inside a studio frame:
  crop to the photo and add `"fit": true` so it sits whole on a blurred copy. Credit every source
  in the YouTube description (credits.md has the list).
- **No black VHS / static / "PLAY" screens.** They read as irrelevant black filler. Every shot shows
  a person or a real thing from the story.
- **No whoosh/impact/hit sound effects.** The only SFX is a soft, slowed cash sound on a money
  amount (`sfx_tempo` ≈ 0.75, volume ≈ 0.3).
- **Minimal text, maximum visuals.** Allowed on screen (no word captions): a small name lower-third the
  first time a person appears, a small year tag (`date`), the money counter, and the final title.
  No big stamps. Every beat of the story gets real footage or a photo instead.
- **Music:** hip-hop beat with dynamics (intro → drop → breakdown), low (`volume` ≈ 0.14, ducked
  under the voice). Line the drop up with the story start, and use `music.cuts` to drop the beat
  out right before a big reveal.
- **Voice:** AI33 Pro (ElevenLabs library voice), energetic and conversational — a storyteller
  talking to a friend, NOT a news reporter. ~160–170 wpm — not rushed (the creator said +25% sounded like reading a checklist). The free Edge voice sounds like
  "reporting"; use it only when there's no AI33 key, and say so.
- **Photos = cards (the creator's favourite).** ~90% of photo shots use `"mode": "card"`: the
  photo as a tilted white-border print on a blurred, darkened copy of itself; alternate `"rot"`
  (-2.5, 2.0, -1.8 ...) and zoom in/out. Full-screen photos only 5–10% of photo shots (e.g. one
  under a money counter). News clips that only show a still photo: cut the photo out as a still
  (ffmpeg crop on the clip, logos excluded, scale to 1000 px tall) into `assets/cards/` and use it as
  a card. Real moving footage (interviews, shows, music videos) stays full-frame.
- **Year tag is big enough to read** (font 60, top-left); name lower-thirds stay small.
- **Photos are never stretched or cropped into the face.** Default `"mode": "fit"`: the whole
  photo centred on a blurred copy of itself; small photos (< 800 px tall) automatically become a
  tilted print card. Zoom on photos is capped at 1.06. `"full"` (edge-to-edge) only for landscape
  photos.
- **Pacing: a shot every 3–5 s** (average ~3 s), not faster — 1.5 s cuts disturbed the viewer.
  Picture changes on the word it illustrates.
- **Real footage first: stock at the minimum (0–15%), ideally none.** Show the person being talked about: interviews,
  official music videos, the reality show, news segments, event photos. Find clips with
  `python -m yt_dlp "ytsearch8:<name> <topic>"`, ask the creator before downloading, download
  720p video-only to `projects/<slug>/assets/real/` (git-ignored), `python tools/clip_grid.py <clip>`, and use
  3–5 s pieces. Put the money counter over a real clip of the person (darkened), not over stock cash. Mix in the
  good photos (whole, on blurred background) for eras with no video. Skip frames that show
  minors in focus or anything sexual. Prefer official channels (artist, network, E!, AP).
  Some videos refuse download (403 / bot check): skip them, never use the creator's cookies.

## Where things are

- `library/VIRAL-DNA.md` — **start here**: what wins, with numbers
- `library/top_viral.csv`, `library/competitors/*.csv` — every SLOAN / Ryan Neptune video with outlier score
- `library/TITLE-PATTERNS.md`, `library/VIRAL-KEYWORDS.md` — computed title analysis
- `library/THUMBNAIL-STYLES.md` (30 styles), `library/caption_bank.json` — thumbnail system
- `library/subjects/` — male subject index + sourced relationship files
- `sauce/` — the decoded formulas of SLOAN, Ryan Neptune and our blend
- `playbook/` — daily research, scoring, video package procedures
- `research/<date>/` — raw signals, full report, top 3; `research/LATEST.md` = newest top 3
- `projects/<slug>/` — one folder per video
- `produced.md` — what's already been made

## Rules
- Subject of a video is always a man. Women appear as chapters in his story.
- Nothing invented. Every fact has a link. Use "reported", "alleged", "confirmed" correctly.
- `legal: true` subjects: court records and verdicts only.
- No minors as the focus.
- Never present a score as a view guarantee.
