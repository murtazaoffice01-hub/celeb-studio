"""Pick a thumbnail style + caption options at random, so no two videos look the same.

Usage:
    python tools/pick_style.py --story cheating            # S/N/M family chosen by story type
    python tools/pick_style.py --story age_gap --n 24       # fills {N} in captions
    python tools/pick_style.py --story list --name DRAKE --n 21

Story types: cheating, toxic, age_gap, kids, money, nostalgia, list, reveal, breakup, pattern
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAMILY_FOR = {
    "cheating": "S", "toxic": "S", "money": "S", "reveal": "S",
    "nostalgia": "N", "list": "N", "breakup": "N", "kids": "N",
    "age_gap": "M", "pattern": "X",
}


def styles() -> list[tuple[str, str]]:
    rows = []
    for line in (ROOT / "library" / "THUMBNAIL-STYLES.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*([SNMX]\d\d)\s*\|\s*([^|]+)\|", line)
        if m:
            rows.append((m.group(1), m.group(2).strip()))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--story", required=True)
    ap.add_argument("--n", default="")
    ap.add_argument("--name", default="")
    ap.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    bank = json.loads((ROOT / "library" / "caption_bank.json").read_text(encoding="utf-8"))
    if a.story not in bank:
        raise SystemExit(f"unknown story type. choose from: {', '.join(k for k in bank if not k.startswith('_'))}")

    fam = FAMILY_FOR.get(a.story, "X")
    all_styles = styles()
    pool = [s for s in all_styles if s[0].startswith(fam)]
    # 70% from the matching family, 30% wildcard from any family, so the channel stays varied
    primary = rng.choice(pool if rng.random() < 0.7 else all_styles)
    alt = rng.choice([s for s in all_styles if s != primary])

    lines = [l for l in bank[a.story] if ("{N}" not in l or a.n) and ("{NAME}" not in l or a.name)]
    picks = rng.sample(lines, k=min(5, len(lines)))
    picks = [p.replace("{N}", a.n).replace("{NAME}", a.name.upper()) for p in picks]

    print(f"Primary style: {primary[0]} — {primary[1]}")
    print(f"Alternate:     {alt[0]} — {alt[1]}")
    print("Caption options:")
    for p in picks:
        print(f"  - {p}")


if __name__ == "__main__":
    main()
