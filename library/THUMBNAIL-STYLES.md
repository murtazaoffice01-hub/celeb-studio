# 30 thumbnail styles

Every style is faceless-safe: nobody's face on it except the celebrities in the story.
`tools/pick_style.py` picks one at random per project (plus caption lines), so two videos
on the same man never get the same thumbnail. Codes S = SLOAN family, N = Ryan Neptune
family, M = @mensavings carousel family, X = mixed.

**Global rules** (from the viral library, see `sauce/`):
- Caption 2–4 words, never repeats the title, reads at phone size.
- He is the biggest face. Women in his story are smaller.
- Max 4 receipt items in a collage. One red circle, one red arrow, not five.
- 1280×720, high contrast, faces slightly brightened.

| Code | Name | Layout | Caption treatment | Use for |
|---|---|---|---|---|
| S01 | Receipts Wall | Him centre, 2 women sides, collage of tweets/texts/headlines behind | Yellow caps, black outline, bottom | Cheating, leaks, exposés |
| S02 | Flames | S01 + pink/red flames rising bottom corners | Yellow caps, black outline | Toxic, abusive, worst-case stories |
| S03 | Court Paper | Him + one woman, court document ("Divorce Decree", "Paternity") angled behind | Yellow caps | Divorce, custody, lawsuits |
| S04 | Circle the Clue | Him big left, small circled face in background with red arrow | Yellow caps | Secret partner, secret child |
| S05 | Triple Threat | Three faces in a row, equal size, him in middle | Yellow caps | Love triangles |
| S06 | Phone Screen | Him left, iPhone right showing a text/DM screenshot | Yellow caps | Leaked texts/DMs |
| S07 | Split Verdict | Left half him smiling (then), right half him serious (now), crack line | Yellow caps | "It got worse" stories |
| S08 | Headline Stack | Him centre, 3 stacked news headlines tilted behind | Yellow caps | Multi-scandal roundups |
| S09 | Red Glow | Dark background, him lit red from one side, one woman ghosted behind | Yellow caps | Dark history |
| S10 | Mugshot Energy | Him against height-chart wall graphic (no real mugshot unless public record) | Yellow caps | Legal-flag subjects only |
| N01 | The List | "[NAME]'S LIST" header top, row of partners' faces under it | Black condensed, one red word | Complete dating history |
| N02 | What Happened | Vintage photo of him, plain light background | Black text, one red word, "?" | Where-is-he-now |
| N03 | Was It Love | Wedding/couple photo, him + her | "WAS IT LOVE?" style, red keyword | Marriages that ended |
| N04 | Inset Receipt | Her face big, red-boxed inset photo of him with red arrow | Black text, red word, trailing "..." | Cheating discovered |
| N05 | Then & Now | 2000s photo left, today right, thin divider | Black text, red word | Nostalgia, fall-from-fame |
| N06 | Family Photo | Him + kids' mothers in a fake "family portrait" grid | Black text, red number ("12 KIDS") | Baby mothers |
| N07 | Cracked Frame | Couple photo with a crack graphic through it | Black text, red word | "Perfect couple" breakups |
| N08 | Era Card | Him in era outfit, year stamp big ("2004") | Black text | Single-era deep dives |
| N09 | Clean Duo | Him + her, white background, no clutter | Black text, red word | Calm, story-led videos |
| N10 | Lineup | Him centre, 6–8 small partner faces in a half-circle around him | Black text, red number | "21 women" style |
| M01 | Age Tags | Him + her, white "24yr" / "19yr" tags on each | Bold white caps, one cyan word | Age-gap spine |
| M02 | Year Stamp | Couple photo, big white "1999–2005" bottom | White caps | Single relationship chapter |
| M03 | Young vs Old Inset | Young him full frame, circle inset of him now with current partner | White caps, cyan keyword | Lifelong pattern |
| M04 | Cyan Arrow | Him left, cyan arrow to circle inset right | White caps | Reveal of new partner |
| M05 | Carousel Cover | Black background, him centre, divider line, logo-free | White/cyan caps, 3 lines | Repackaging for Shorts/IG |
| X01 | Scoreboard | Him + counter graphic ("EXES: 21 · KIDS: 4") | Yellow numbers | Data-heavy videos |
| X02 | Timeline Strip | Him top, filmstrip of partners along the bottom with years | Short yellow caption | Year-by-year videos |
| X03 | Before the Money | Him pre-fame photo + first girlfriend, sepia | Black text, red word | Origin stories |
| X04 | Mirror | Him and his father/mentor side by side, same pose | Yellow caps | "Repeating cycles" |
| X05 | Blank Space | Him + an empty silhouette with "?" | Yellow caps | "Who is she?" mystery |

## Caption colour rule
- Scandal / toxic / legal stories → S-family yellow-on-black.
- Nostalgia / love story / where-is-he-now → N-family black with one red word.
- Age-gap or carousel repurposing → M-family white with one cyan word.
