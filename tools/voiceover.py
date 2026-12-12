"""Free voiceover (Microsoft Edge neural voices via edge-tts) + matching .srt captions.

Reads projects/<slug>/script.md, keeps only the narration (drops markdown headings, lines
starting with '>' and anything in [square brackets], which are editor notes), and writes:

    projects/<slug>/out/voiceover.mp3
    projects/<slug>/out/voiceover.srt

Usage:
    python tools/voiceover.py <slug>
    python tools/voiceover.py <slug> --voice en-US-GuyNeural --rate +5%
    python tools/voiceover.py --list            # show English voices

Good documentary voices: en-US-AndrewMultilingualNeural (default), en-US-GuyNeural,
en-US-ChristopherNeural, en-US-BrianMultilingualNeural, en-GB-RyanNeural.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path

try:
    import edge_tts
except ImportError:
    sys.exit("edge-tts missing. Run: python tools/check_setup.py")

ROOT = Path(__file__).resolve().parent.parent


def narration(md: str) -> str:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)  # source notes / comments
    keep = []
    for line in md.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", ">", "|", "---")):
            continue
        s = re.sub(r"\[[^\]]*\]", "", s)            # editor notes
        s = re.sub(r"[*_`]", "", s)                  # markdown emphasis
        s = re.sub(r"\(\s*https?://[^)]*\)", "", s)  # inline links
        if s.strip():
            keep.append(s.strip())
    return "\n".join(keep)


async def list_voices() -> None:
    for v in await edge_tts.list_voices():
        if v["Locale"].startswith("en-"):
            print(f"{v['ShortName']:40} {v['Gender']}")


async def _speak_chunk(text: str, voice: str, rate: str, pitch: str, mp3: Path) -> list[dict]:
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words = []
    with mp3.open("wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 1e7
                words.append({"w": chunk["text"], "start": round(start, 3),
                              "end": round(start + chunk["duration"] / 1e7, 3)})
    return words


def _chunks(text: str, max_words: int = 320) -> list[str]:
    """Paragraph-aligned pieces: the free service drops long streams (close code 1006)."""
    out, cur, n = [], [], 0
    for para in text.split("\n"):
        k = len(para.split())
        if cur and n + k > max_words:
            out.append("\n".join(cur))
            cur, n = [], 0
        cur.append(para)
        n += k
    if cur:
        out.append("\n".join(cur))
    return out


def _duration(path: Path) -> float:
    import subprocess
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def _srt(words: list[dict], per: int = 7) -> str:
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    lines = []
    for i in range(0, len(words), per):
        g = words[i:i + per]
        lines.append(f"{i // per + 1}\n{ts(g[0]['start'])} --> {ts(g[-1]['end'])}\n"
                     + " ".join(w["w"] for w in g) + "\n")
    return "\n".join(lines)


async def speak(text: str, voice: str, rate: str, mp3: Path, srt: Path, pitch: str = "+0Hz") -> None:
    """Write the mp3, a word-level .srt, and words.json ([{w, start, end}] in seconds),
    which tools/render_video.py uses to cut shots exactly on the spoken word.
    Long scripts are spoken in paragraph-aligned chunks (each retried), then joined."""
    import subprocess
    import tempfile
    parts = _chunks(text)
    tmp = Path(tempfile.mkdtemp(prefix="vo_"))
    words, offset, files = [], 0.0, []
    for i, part in enumerate(parts):
        f = tmp / f"part{i:03d}.mp3"
        for attempt in range(6):
            try:
                ws = await _speak_chunk(part, voice, rate, pitch, f)
                if ws and f.stat().st_size > 0:
                    break
                raise RuntimeError("no audio")
            except Exception as e:  # noqa: BLE001 - service hiccups: wait and retry
                wait = 5 * (attempt + 1)
                print(f"  chunk {i + 1}/{len(parts)} failed ({type(e).__name__}); retry in {wait}s", flush=True)
                await asyncio.sleep(wait)
        else:
            sys.exit(f"voice service kept failing on chunk {i + 1}; try again later")
        words += [{"w": w["w"], "start": round(w["start"] + offset, 3), "end": round(w["end"] + offset, 3)}
                  for w in ws]
        offset += _duration(f)
        files.append(f)
        print(f"  chunk {i + 1}/{len(parts)} done ({offset / 60:.1f} min)", flush=True)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{f.as_posix()}'\n" for f in files), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:a", "libmp3lame", "-b:a", "128k", str(mp3)], check=True)
    srt.write_text(_srt(words), encoding="utf-8")
    (mp3.parent / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--voice", default="en-US-AndrewMultilingualNeural")
    ap.add_argument("--rate", default="+12%",
                    help="+12%% = natural storytelling pace (~165 wpm); +25%% felt like reading a checklist")
    ap.add_argument("--pitch", default="+1Hz", help="slight lift = more energy")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        asyncio.run(list_voices())
        return 0
    if not a.slug:
        ap.error("give a project slug, e.g. python tools/voiceover.py drake-list")
    proj = ROOT / "projects" / a.slug
    script = proj / "script.md"
    if not script.exists():
        sys.exit(f"not found: {script}")
    text = narration(script.read_text(encoding="utf-8"))
    out = proj / "out"
    out.mkdir(parents=True, exist_ok=True)
    words = len(text.split())
    print(f"{words} words ~ {words / 150:.1f} min at 150 wpm. Voice: {a.voice}")
    asyncio.run(speak(text, a.voice, a.rate, out / "voiceover.mp3", out / "voiceover.srt", a.pitch))
    print(f"wrote {out / 'voiceover.mp3'} and voiceover.srt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
