"""Build the viral library from competitor channels (needs: pip install yt-dlp).

For every competitor in config/sources.json this pulls the full upload list, scores each
video against its neighbours, and writes:

    library/competitors/<slug>.csv  every video: title, views, length, outlier score, link
    library/top_viral.csv           the top outliers across all competitors
    library/TITLE-PATTERNS.md       which title formulas over-perform, with averages
    library/VIRAL-KEYWORDS.md       words that appear far more in outliers than in normal uploads

Outlier score = views / median views of the 30 uploads around it (15 before, 15 after).
That is the same idea as vidIQ's "2x+" badge: it removes the channel's growth curve, so a
2021 video and a 2026 video are compared fairly.

Usage:  python tools/build_library.py            (refresh everything, ~2-4 min)
"""
from __future__ import annotations

import collections
import csv
import json
import re
import statistics
import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    sys.exit("yt-dlp missing. Run: python -m pip install -U yt-dlp")

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library"
WINDOW = 15

PATTERNS = {
    "What Happened To X?": r"\bwhat happened to\b",
    "The X List Is Crazier Than You Remember": r"\blist\b.*\b(crazier|wilder|worse)\b",
    "Than You Remember / Think": r"than (you|we) (remember|think|thought|knew)",
    "TOXIC relationship": r"\btoxic\b",
    "DARK history / past / side": r"\bdark(est)?\b",
    "EXPOSING / EXPOSED": r"\bexpos(ing|ed|es)\b",
    "Tragic life / story": r"\btragic\b",
    "CREEPY": r"\bcreepy\b",
    "SECRET": r"\bsecret\b",
    "Relationship (any)": r"\brelationship",
    "Marriage / divorce": r"\b(marriage|married|divorce)\b",
    "Cheating / affair": r"\b(cheat|cheating|cheater|affair|mistress)\b",
    "Abuse / abusive": r"\babus(e|ive)\b",
    "Parenthetical (...)": r"\(.+\)",
    "Question title ?": r"\?$",
    "Two names (X and Y)": r"\b[A-Z][a-z]+\s(and|&)\s[A-Z][a-z]+",
    "Gets worse / got worse": r"\b(got|gets|getting) (so much )?worse\b",
    "Inside X": r"^inside\b",
}
STOP = set("""a an the and or of to in on for with is are was were be been at by from it its his her
their they he she we you i my our this that these those as but not no so if just who what why how
when than then into about over after before out up down off all more most very can will would
s t x vs""".split())


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def fetch_channel(channel_id: str) -> list[dict]:
    opts = {"extract_flat": "in_playlist", "quiet": True, "no_warnings": True, "skip_download": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"https://www.youtube.com/channel/{channel_id}/videos", download=False)
    rows = []
    for e in info.get("entries") or []:
        if not e or not e.get("id"):
            continue
        rows.append({
            "id": e["id"],
            "title": e.get("title") or "",
            "views": int(e.get("view_count") or 0),
            "minutes": round((e.get("duration") or 0) / 60, 1),
        })
    return rows  # newest first


def score(rows: list[dict]) -> None:
    for i, r in enumerate(rows):
        lo, hi = max(0, i - WINDOW), min(len(rows), i + WINDOW + 1)
        neighbours = [x["views"] for j, x in enumerate(rows[lo:hi], start=lo) if j != i and x["views"] > 0]
        med = statistics.median(neighbours) if neighbours else 0
        r["outlier"] = round(r["views"] / med, 2) if med else 0.0
        r["url"] = f"https://www.youtube.com/watch?v={r['id']}"
        r["thumbnail"] = f"https://i.ytimg.com/vi/{r['id']}/hqdefault.jpg"


def write_csv(path: Path, rows: list[dict], extra: tuple[str, ...] = ()) -> None:
    cols = (*extra, "title", "views", "minutes", "outlier", "url", "thumbnail")
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def pattern_report(per_channel: dict[str, list[dict]]) -> str:
    out = ["# Title patterns — which formulas over-perform", "",
           "Built by `tools/build_library.py` from the full upload lists. "
           "**Avg outlier** above 1.0 means the formula beats that channel's normal video. "
           "Patterns with fewer than 5 videos are shown but are not reliable.", ""]
    for name, rows in per_channel.items():
        base = [r for r in rows if r["outlier"] > 0]
        out += [f"## {name} ({len(base)} videos)", "",
                "| Pattern | Videos | Avg outlier | Hit rate (2x+) | Best example |",
                "|---|---|---|---|---|"]
        lines = []
        for label, rx in PATTERNS.items():
            hits = [r for r in base if re.search(rx, r["title"], re.I if label != "Two names (X and Y)" else 0)]
            if not hits:
                continue
            avg = statistics.mean(r["outlier"] for r in hits)
            rate = sum(r["outlier"] >= 2 for r in hits) / len(hits)
            best = max(hits, key=lambda r: r["outlier"])
            lines.append((avg, f"| {label} | {len(hits)} | {avg:.2f}x | {rate:.0%} | "
                                f"[{best['title'][:70]}]({best['url']}) — {best['outlier']}x |"))
        out += [l for _, l in sorted(lines, reverse=True)] + [""]
    return "\n".join(out)


def keyword_report(per_channel: dict[str, list[dict]]) -> str:
    out = ["# Viral keywords", "",
           "Words that show up far more often in a channel's **top 10% outliers** than in its "
           "other uploads. **Lift 3.0** = three times more common in hits. Minimum 4 hit-titles.", ""]
    for name, rows in per_channel.items():
        base = sorted((r for r in rows if r["outlier"] > 0), key=lambda r: r["outlier"], reverse=True)
        if len(base) < 30:
            continue
        top = base[: max(10, len(base) // 10)]
        rest = base[len(top):]

        def words(rs):
            c = collections.Counter()
            for r in rs:
                c.update({w for w in re.findall(r"[a-z']+", r["title"].lower()) if w not in STOP and len(w) > 2})
            return c

        ct, cr = words(top), words(rest)
        rows_out = []
        for w, n in ct.items():
            if n < 4:
                continue
            lift = (n / len(top)) / ((cr[w] + 1) / (len(rest) + 1))
            rows_out.append((lift, w, n, cr[w]))
        rows_out.sort(reverse=True)
        out += [f"## {name}", "", "| Word | Lift | In hits | In others |", "|---|---|---|---|"]
        out += [f"| {w} | {lift:.1f} | {n}/{len(top)} | {o}/{len(rest)} |" for lift, w, n, o in rows_out[:40]]
        out.append("")
    return "\n".join(out)


def main() -> int:
    cfg = json.loads((ROOT / "config" / "sources.json").read_text(encoding="utf-8"))
    (LIB / "competitors").mkdir(parents=True, exist_ok=True)
    per_channel: dict[str, list[dict]] = {}
    for c in cfg["competitors"]:
        print(f"fetching {c['name']} ...", flush=True)
        rows = fetch_channel(c["channel_id"])
        score(rows)
        per_channel[c["name"]] = rows
        write_csv(LIB / "competitors" / f"{slug(c['name'])}.csv", rows)
        print(f"  {len(rows)} videos", flush=True)

    top = []
    for name, rows in per_channel.items():
        ranked = sorted((r for r in rows if r["outlier"] > 0), key=lambda r: r["outlier"], reverse=True)
        top += [{**r, "channel": name} for r in ranked[:100]]
    top.sort(key=lambda r: r["outlier"], reverse=True)
    write_csv(LIB / "top_viral.csv", top, extra=("channel",))
    (LIB / "TITLE-PATTERNS.md").write_text(pattern_report(per_channel), encoding="utf-8")
    (LIB / "VIRAL-KEYWORDS.md").write_text(keyword_report(per_channel), encoding="utf-8")
    print(f"top_viral.csv: {len(top)} rows. Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
