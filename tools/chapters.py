"""YouTube chapter timestamps from script headings + real voiceover timings.

    python tools/chapters.py <slug>

Each `## Heading` in script.md becomes a chapter that starts when the narrator says the
first words under it (from out/words.json). The first chapter is forced to 0:00, as YouTube
requires. Prints lines ready to paste into the description.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from voiceover import narration  # noqa: E402


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9$]", "", s.lower())


def chapters(slug: str) -> list[tuple[str, str]]:
    proj = ROOT / "projects" / slug
    md = re.sub(r"<!--.*?-->", "", (proj / "script.md").read_text("utf-8"), flags=re.S)
    words = json.loads((proj / "out" / "words.json").read_text("utf-8"))
    seq = [norm(w["w"]) for w in words]
    sys.path.insert(0, str(ROOT / "tools"))
    from auto_edit import find
    out, pos = [], 0
    for block in re.split(r"^## ", md, flags=re.M)[1:]:
        title, _, body = block.partition("\n")
        try:
            hit = find(seq, " ".join(narration(body).split()[:6]), pos)
        except SystemExit:
            continue
        pos = hit + 1
        t = 0 if not out else int(words[hit]["start"])
        out.append((f"{t // 60}:{t % 60:02d}", title.strip()))
    return out


if __name__ == "__main__":
    for ts, title in chapters(sys.argv[1]):
        print(ts, title)
