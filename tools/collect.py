"""Daily raw-signal collector for the celebrity topic engine.

Standard library only, so it runs anywhere Python 3.9+ exists with no install step.
Pulls: competitor YouTube uploads (RSS), Google News searches, celebrity/hip-hop news
RSS feeds, Google Trends US, and Reddit top-of-day. Writes:

    research/<YYYY-MM-DD PKT>/raw.json   every item, machine-readable
    research/<YYYY-MM-DD PKT>/raw.md     human digest + "who is being talked about" heat list

Every source fails soft: a blocked feed is logged in the output, never fatal.
Usage:  python tools/collect.py [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKT = dt.timezone(dt.timedelta(hours=5))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "media": "http://search.yahoo.com/mrss/",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "ht": "https://trends.google.com/trending/rss",
}
errors: list[str] = []


def fetch(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.read()
    except Exception as e:  # noqa: BLE001 - every source must fail soft
        errors.append(f"{url} -> {type(e).__name__}: {e}")
        return None


def text(el, path, ns=NS):
    found = el.find(path, ns)
    return (found.text or "").strip() if found is not None and found.text else ""


def parse_rss(raw: bytes, source: str) -> list[dict]:
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        errors.append(f"{source} -> parse error: {e}")
        return []
    items = []
    for it in root.iter("item"):
        entry = {
            "source": source,
            "title": text(it, "title"),
            "link": text(it, "link"),
            "published": text(it, "pubDate"),
        }
        traffic = text(it, "ht:approx_traffic")
        if traffic:
            entry["traffic"] = traffic
        src = it.find("source")
        if src is not None and src.text:
            entry["outlet"] = src.text.strip()
        items.append(entry)
    for it in root.findall("atom:entry", NS):
        link = it.find("atom:link", NS)
        items.append({
            "source": source,
            "title": text(it, "atom:title"),
            "link": link.get("href", "") if link is not None else "",
            "published": text(it, "atom:published") or text(it, "atom:updated"),
        })
    return items


def youtube(channel: dict) -> list[dict]:
    raw = fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={channel['channel_id']}")
    if not raw:
        return []
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        errors.append(f"YouTube {channel['name']} -> parse error: {e}")
        return []
    out = []
    for e in root.findall("atom:entry", NS):
        stats = e.find("media:group/media:community/media:statistics", NS)
        out.append({
            "source": f"YouTube: {channel['name']}",
            "title": text(e, "atom:title"),
            "link": f"https://www.youtube.com/watch?v={text(e, 'yt:videoId')}",
            "published": text(e, "atom:published"),
            "views": int(stats.get("views", 0)) if stats is not None else None,
        })
    return out


def google_news(query: str) -> list[dict]:
    time.sleep(2)  # Google News answers 429 if queries arrive back to back
    q = urllib.parse.quote(f"{query} when:2d")
    raw = fetch(f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en")
    items = parse_rss(raw, f"Google News: {query}") if raw else []
    return items[:15]


def reddit(sub: str) -> list[dict]:
    """Reddit blocks anonymous .json from many IPs; the Atom feed of top-of-day usually works."""
    time.sleep(4)  # Reddit answers 429 when feeds are requested back to back
    raw = fetch(f"https://www.reddit.com/r/{sub}/top/.rss?t=day&limit=40")
    if not raw:
        return []
    items = parse_rss(raw, f"r/{sub}")
    return [i for i in items if i.get("title")]


NAME_RE = re.compile(r"\b([A-Z][a-z]+(?:\s(?:[A-Z][a-z]+|[A-Z]\.)){1,2})\b")
# Any capitalised phrase containing one of these words is a headline phrase, not a person.
STOPWORDS = {
    "News", "Local", "Weekly", "Times", "Daily", "Mail", "Radio", "Heart", "Alert", "Six", "Page",
    "Entertainment", "Magazine", "Report", "Network", "Media", "Post", "Tonight", "Show", "Awards",
    "What", "Happened", "Remember", "History", "Dating", "Kids", "Years", "After", "Before", "Than",
    "The", "For", "Being", "Test", "Done", "Says", "Breaks", "Silence", "Defends", "Trashes", "Wants",
    "Like", "Felt", "Fighting", "Cry", "Hop", "Hip", "New", "York", "Los", "Angeles", "United",
    "States", "White", "House", "Super", "Bowl", "Real", "Housewives", "Mom", "Dad", "His", "Her",
    "Wife", "Husband", "Actor", "Singer", "Rapper", "Breakup", "Remarries", "Stripper", "And", "Why",
    "How", "Who", "When", "This", "That", "Exclusive", "Watch", "Video", "Photos", "Inside",
}


def heat(items: list[dict]) -> list[tuple[str, int]]:
    counts: collections.Counter[str] = collections.Counter()
    for it in items:
        for name in set(NAME_RE.findall(it.get("title", ""))):
            if not any(w.rstrip(".") in STOPWORDS for w in name.split()):
                counts[name] += 1
    return counts.most_common(40)


def digest(date: str, groups: dict[str, list[dict]], hot: list[tuple[str, int]]) -> str:
    lines = [f"# Raw signals — {date} (PKT)", "",
             "Auto-collected by `tools/collect.py`. This is input for the research agent, not the final picks.", ""]
    lines += ["## Who is being talked about (name mentions across all headlines)", ""]
    lines += [f"- {n} — {c}" for n, c in hot] or ["- (none)"]
    for title, items in groups.items():
        lines += ["", f"## {title} ({len(items)})", ""]
        for it in items:
            extra = []
            if it.get("views") is not None:
                extra.append(f"{it['views']:,} views")
            if "score" in it:
                extra.append(f"{it['score']:,} upvotes, {it['comments']:,} comments")
            if it.get("traffic"):
                extra.append(f"traffic {it['traffic']}")
            if it.get("published"):
                extra.append(it["published"][:16])
            tag = f" — {', '.join(extra)}" if extra else ""
            lines.append(f"- [{it['title']}]({it['link']}) · {it['source']}{tag}")
    if errors:
        lines += ["", "## Sources that failed today", ""] + [f"- {e}" for e in errors]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.datetime.now(PKT).strftime("%Y-%m-%d"))
    args = ap.parse_args()
    cfg = json.loads((ROOT / "config" / "sources.json").read_text(encoding="utf-8"))

    groups: dict[str, list[dict]] = {}
    groups["Competitor uploads (SLOAN, Ryan Neptune)"] = [v for c in cfg["competitors"] for v in youtube(c)]
    groups["Other niche channels"] = [v for c in cfg.get("watch_channels", []) for v in youtube(c)]
    groups["Google News (last 48h)"] = [i for q in cfg["google_news_queries"] for i in google_news(q)]
    feeds = []
    for f in cfg["rss_feeds"]:
        raw = fetch(f["url"])
        if raw:
            feeds += parse_rss(raw, f["name"])[:30]
    groups["Celebrity & hip-hop news feeds"] = feeds
    reddit_items = [p for s in cfg["subreddits"] for p in reddit(s)]
    groups["Reddit top of day"] = reddit_items[:120]

    seen, deduped = set(), {}
    for k, items in groups.items():
        keep = []
        for it in items:
            key = re.sub(r"\W+", "", it.get("title", "").lower())[:80]
            if key and key not in seen:
                seen.add(key)
                keep.append(it)
        deduped[k] = keep

    all_items = [i for v in deduped.values() for i in v]
    hot = heat(all_items)
    out = ROOT / "research" / args.date
    out.mkdir(parents=True, exist_ok=True)
    (out / "raw.json").write_text(json.dumps({"date": args.date, "groups": deduped, "heat": hot,
                                              "errors": errors}, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "raw.md").write_text(digest(args.date, deduped, hot), encoding="utf-8")
    print(f"{len(all_items)} items, {len(errors)} failed sources -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
