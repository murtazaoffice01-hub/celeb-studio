"""Build the voice track as narration + real soundbites, the way the big celebrity channels do.

    python tools/program.py <slug> [program file, default program.json]

projects/<slug>/program.json:
    {"voice": "en-US-AndrewMultilingualNeural", "rate": "+12%", "pitch": "+1Hz",
     "items": [
        {"say": "Narration text ..."},
        {"sb": "assets/v2/WR-wo2hHMig.mp4", "start": 16.5, "end": 20.1,
         "text": "I have a relationship with six women and twelve children", "who": "Nick Cannon"},
        ...]}

A soundbite ("sb") is the person's own voice: the narration stops and the clip's audio plays.
Only people from the story speak (never news anchors, hosts or random voices).

Writes out/voiceover.mp3 and out/words.json (same format as tools/voiceover.py, so the edit and
the renderer don't change). Soundbite words carry "sb": <item index>, "src": file, "src_t": the
time in the source clip, so a shot can show the matching picture in sync with the voice.
Also writes out/program_map.json: every item with its start/end in the final track.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from voiceover import _duration, _speak_chunk, _srt  # noqa: E402

GAP_SAY = 0.12   # silence after a narration piece
GAP_SB = 0.35    # breathing room around a soundbite


def P(proj, rel) -> Path:
    """A project-relative path, normalised (Windows refuses long paths that still contain '..')."""
    import os
    return Path(os.path.normpath(proj / rel))


def _silence(path: Path, sec: float) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", f"{sec:.3f}", "-c:a", "libmp3lame", "-b:a", "128k", str(path)], check=True)


def _cut_sb(src: Path, start: float, end: float, out: Path) -> None:
    """The soundbite, levelled to sit with the narration, with tiny fades so it never clicks."""
    d = end - start
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{d:.3f}", "-i", str(src),
                    "-vn", "-ac", "1", "-ar", "24000",
                    "-af", f"loudnorm=I=-17:TP=-2:LRA=9,afade=t=in:d=0.06,afade=t=out:st={max(0, d - 0.12):.3f}:d=0.12",
                    "-c:a", "libmp3lame", "-b:a", "128k", str(out)], check=True)


async def build(slug: str, prog_name: str = "program.json") -> None:
    proj = ROOT / "projects" / slug
    prog = json.loads((proj / prog_name).read_text(encoding="utf-8"))
    voice = prog.get("voice", "en-US-AndrewMultilingualNeural")
    rate, pitch = prog.get("rate", "+12%"), prog.get("pitch", "+1Hz")
    out = proj / "out"
    out.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="prog_"))
    cache = Path(tempfile.gettempdir()) / "celeb_voice_cache"   # narration reused when its text is unchanged (short path: Windows limit)
    cache.mkdir(exist_ok=True)
    parts, words, pmap, t = [], [], [], 0.0
    gap_cache: dict[float, Path] = {}

    def gap(sec: float) -> None:
        nonlocal t
        if sec not in gap_cache:
            gap_cache[sec] = tmp / f"gap_{int(sec * 1000)}.mp3"
            _silence(gap_cache[sec], sec)
        parts.append(gap_cache[sec])
        t += sec

    for n, it in enumerate(prog["items"]):
        piece = tmp / f"p{n:03d}.mp3"
        if "say" in it:
            key = hashlib.sha1(f"{voice}|{rate}|{pitch}|{it['say']}".encode()).hexdigest()[:16]
            cmp3, cjs = cache / f"{key}.mp3", cache / f"{key}.json"
            if cmp3.exists() and cjs.exists():
                shutil.copyfile(cmp3, piece)
                ws = json.loads(cjs.read_text(encoding="utf-8"))
            else:
                ws = None
            for attempt in range(0 if ws else 6):
                try:
                    ws = await _speak_chunk(it["say"], voice, rate, pitch, piece)
                    if ws:
                        break
                except Exception as e:  # the free service drops connections now and then
                    print(f"  item {n}: retry {attempt + 1} ({type(e).__name__})", flush=True)
                await asyncio.sleep(5 * (attempt + 1))
            else:
                if not ws:
                    raise SystemExit(f"voice failed for item {n}")
            if not cjs.exists():
                shutil.copyfile(piece, cmp3)
                cjs.write_text(json.dumps(ws), encoding="utf-8")
            d = _duration(piece)
            for w in ws:
                words.append({"w": w["w"], "start": round(t + w["start"], 3), "end": round(t + w["end"], 3)})
            pmap.append({"i": n, "kind": "say", "start": round(t, 3), "end": round(t + d, 3)})
            parts.append(piece)
            t += d
            gap(GAP_SAY)
        else:
            if parts:
                gap(GAP_SB)
            _cut_sb(P(proj, it["sb"]), it["start"], it["end"], piece)
            d = _duration(piece)
            toks = it["text"].split() or ["…"]
            step = d / len(toks)
            for k, w in enumerate(toks):   # spread over the bite; good enough to anchor shots
                words.append({"w": w, "start": round(t + k * step, 3), "end": round(t + (k + 1) * step, 3),
                              "sb": n, "src": it["sb"], "src_t": round(it["start"] + k * step, 3)})
            pmap.append({"i": n, "kind": "sb", "who": it.get("who", ""), "src": it["sb"],
                         "src_start": it["start"], "start": round(t, 3), "end": round(t + d, 3)})
            parts.append(piece)
            t += d
            gap(GAP_SB)

    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "160k",
                    str(out / "voiceover.mp3")], check=True)
    (out / "words.json").write_text(json.dumps(words, indent=0), encoding="utf-8")
    (out / "voiceover.srt").write_text(_srt([w for w in words if "sb" not in w]), encoding="utf-8")
    (out / "program_map.json").write_text(json.dumps(pmap, indent=1), encoding="utf-8")
    nsb = sum(1 for p in pmap if p["kind"] == "sb")
    print(f"{len(words)} words, {nsb} soundbites, {t:.1f}s ({t / 60:.2f} min)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    asyncio.run(build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "program.json"))
