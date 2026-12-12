"""Build edit.json for a full-length video from a short shot plan.

A 20-minute video has ~350 shots; nobody should write those by hand. Instead write
projects/<slug>/shotplan.json:

{
  "base":   { ...top-level edit.json fields: music, sfx, sfx_volume, sfx_tempo, look, style,
              transition, captions },
  "names":  { "Mariah Carey": ["MARIAH CAREY", "Wife · 2008–2016"], ... },
              -> small lower-third the first time the narrator says the name
  "years":  true,            -> year tag whenever a year (1990–2030) is spoken
                                (same year not repeated within 45 s)
  "target": 3.6,             -> average shot length in seconds (min 2.4, max 5.5)
  "segments": [
    { "from": "first words of the chapter",    # phrase searched in words.json, in order
      "pool": [                                # used round-robin, in this order
        {"vid": "assets/real/x.mp4", "start": 12.0, "end": 40.0, "crop": [x0,y0,x1,y1],
         "dark": 0.2},                         # a clip range; each use advances through it
        {"card": "assets/cards/photo.jpg"},    # photo as a tilted card on blurred bg
        {"img": "assets/img/wide.jpg", "mode": "full"}   # full-screen photo (keep to ~10%)
      ],
      "overlays": [ {"kind": "counter", "value": 3000000, "prefix": "$", "at_phrase": "three million",
                     "tag": "REPORTED", "size": 118, "sfx": "cash"} ] }
  ]
}

Shots start on word boundaries, crossfade into each other, and alternate slow zoom in / out.
Usage:  python tools/auto_edit.py <slug>      -> writes projects/<slug>/edit.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROTS = [-2.5, 2.0, -1.8, 2.4, -2.2, 1.6, -2.6, 2.0, -1.5, 2.2]
NUM = {"twenty": 20, "nineteen": 19}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9$]", "", s.lower())


def find(words: list[str], phrase: str, start: int = 0) -> int:
    """Index of the word where `phrase` starts, at or after word `start`. Matching is done on
    the joined letters, because the voice service sometimes merges tokens ("18th, 2026")."""
    target = norm(phrase)
    if not target:
        return start
    pos, starts = 0, []
    for w in words:
        starts.append(pos)
        pos += len(w)
    joined = "".join(words)
    k = joined.find(target, starts[start] if start < len(starts) else len(joined))
    while k != -1:
        i = max(j for j, p0 in enumerate(starts) if p0 <= k)
        if starts[i] == k or i >= start:   # phrase may begin inside a merged token
            return max(i, start)
        k = joined.find(target, k + 1)
    raise SystemExit(f'phrase not found after word {start}: "{phrase}"')


def year_of(raw: str) -> str | None:
    m = re.search(r"\b(19[89]\d|20[0-3]\d)(s?)\b", raw)
    if not m:
        return None
    return m.group(1) + ("S" if m.group(2) else "")


def main() -> None:
    slug = sys.argv[1]
    proj = ROOT / "projects" / slug
    plan = json.loads((proj / "shotplan.json").read_text("utf-8"))
    wj = json.loads((proj / "out" / "words.json").read_text("utf-8"))
    words = [norm(w["w"]) for w in wj]
    t = [w["start"] for w in wj]
    end_t = wj[-1]["end"] + 1.2
    target = plan.get("target", 3.6)

    # segment start words
    segs, pos = [], 0
    for sg in plan["segments"]:
        i = 0 if pos == 0 and not segs else find(words, sg["from"], pos)
        segs.append((i, sg))
        pos = i + 1
    segs[0] = (0, segs[0][1])

    shots, n_card, n_zoom = [], 0, 0
    for k, (w0, sg) in enumerate(segs):
        w1 = segs[k + 1][0] if k + 1 < len(segs) else len(wj)
        seg_end = t[w1] if w1 < len(wj) else end_t
        cursors = [it.get("start", 0.0) for it in sg["pool"]]
        j, w = 0, w0
        while w < w1:
            # pick the next cut: the word closest to now + target, within limits
            t0 = t[w]
            if seg_end - t0 < 2.4 + target * 0.5:   # rest of the segment is one shot
                nxt = w1
            else:
                cands = [x for x in range(w + 1, w1) if 2.4 <= t[x] - t0 <= 5.5]
                nxt = min(cands, key=lambda x: abs(t[x] - t0 - target)) if cands else w1
            dur = (t[nxt] if nxt < len(wj) else end_t) - t0
            it = sg["pool"][j % len(sg["pool"])]
            zoom = [1.0, 1.06] if n_zoom % 2 == 0 else [1.06, 1.0]
            n_zoom += 1
            if "vid" in it:
                c = j % len(sg["pool"])
                st = cursors[c]
                if "end" in it and st + dur > it["end"]:
                    st = it.get("start", 0.0)          # range used up: loop it
                cursors[c] = st + dur
                bg = {"vid": it["vid"], "start": round(st, 2), "zoom": zoom}
                for key in ("crop", "dark", "fit", "bw"):
                    if key in it:
                        bg[key] = it[key]
            elif "card" in it:
                bg = {"img": it["card"], "mode": "card", "rot": ROTS[n_card % len(ROTS)], "zoom": zoom}
                n_card += 1
            else:
                bg = {k2: v for k2, v in it.items()}
                bg.setdefault("zoom", zoom)
            shots.append({"at": w, "bg": bg, "overlays": []})
            j += 1
            w = nxt
        for ov in sg.get("overlays", []):
            ov = dict(ov)
            if "at_phrase" in ov:
                ov["at"] = find(words, ov.pop("at_phrase"), w0)
            ov.setdefault("at", w0)
            if "until_phrase" in ov:
                ov["until"] = find(words, ov.pop("until_phrase"), ov["at"])
            shot_for(shots, ov["at"])["overlays"].append(ov)

    # lower-thirds on first mention
    for name, (title, sub) in plan.get("names", {}).items():
        try:
            i = find(words, name)
        except SystemExit:
            print(f"  (name never spoken: {name})")
            continue
        s = shot_for(shots, i)
        if not any(o["kind"] == "lower" for o in s["overlays"]):
            s["overlays"].append({"kind": "lower", "title": title, "sub": sub, "at": i})

    # year tags
    if plan.get("years", True):
        last = {}
        for i in range(len(words)):
            y = year_of(wj[i]["w"])
            if y and t[i] - last.get(y, -999) > 45:
                s = shot_for(shots, i)
                if not any(o["kind"] in ("date", "counter") for o in s["overlays"]):
                    s["overlays"].append({"kind": "date", "text": y, "at": i})
                    last[y] = t[i]

    edit = dict(plan.get("base", {}))
    edit.setdefault("look", "natural")
    edit.setdefault("style", "hiphop")
    edit.setdefault("transition", 0.45)
    edit.setdefault("captions", {"show": False})
    edit["shots"] = shots
    (proj / "edit.json").write_text(json.dumps(edit, indent=1, ensure_ascii=False), "utf-8")
    lens = [((t[shots[i + 1]["at"]] if i + 1 < len(shots) else end_t) - t[s["at"]]) for i, s in enumerate(shots)]
    kinds = {}
    for s in shots:
        k = "clip" if "vid" in s["bg"] else ("card" if s["bg"].get("mode") == "card" else "photo")
        kinds[k] = kinds.get(k, 0) + 1
    print(f"wrote {proj / 'edit.json'}: {len(shots)} shots, avg {sum(lens) / len(lens):.1f}s, "
          f"min {min(lens):.1f}s, max {max(lens):.1f}s, {kinds}")


def shot_for(shots: list[dict], i: int) -> dict:
    return max((s for s in shots if s["at"] <= i), key=lambda s: s["at"])


if __name__ == "__main__":
    main()
