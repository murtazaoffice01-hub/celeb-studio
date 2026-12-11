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
| **"is ki voice banao"** | `python tools/voiceover.py <slug> --rate +12%` (writes mp3 + `out/words.json` word timings) |
| **"video render karo <slug>"** | Write `projects/<slug>/edit.json` (shots anchored to word indices — see the docstring of `tools/render_video.py` and `projects/ray-j-sample/edit.json`), then `python tools/render_video.py <slug>`. Young audience: cut every 1.5–3 s, every name/year/number spoken gets an on-screen stamp on that exact word. Frame-check before handing over. Stock from Storyblocks goes in `projects/<slug>/assets/` (git-ignored, never commit). |
| **"thumbnail ideas <slug>"** | `python tools/pick_style.py --story <type> ...` + write `thumbnail.md` |
| **"ye video bana li" / "upload kar di"** | Append to `produced.md`: date, subject, title used, link if given. Commit + push. |
| **"subject dhoondo"** | Pick 5 men from `library/subjects/index.json` not in `produced.md`; for each, check `library/competitors/*.csv` coverage and give a quick score. |
| **"library update karo"** | `python tools/build_library.py`, then update `library/VIRAL-DNA.md` if conclusions changed. |
| **"report dikhao"** | Summarise `research/<latest date>/report.md` — the whole niche picture today. |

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
