"""Premium voiceover through AI33 Pro (ai33.pro: ElevenLabs, Minimax, Fish Audio voices).

Writes the same files as tools/voiceover.py, so the edit and the renderer do not change:
    projects/<slug>/out/voiceover.mp3
    projects/<slug>/out/words.json     word timings, SAME word numbering as the free voice

Your key: buy credits on ai33.pro, copy the API key, and put this line in a file called
`.env` in the repo root (that file is git-ignored, never committed):
    AI33_API_KEY=your-key-here
(or set the environment variable AI33_API_KEY). Claude never asks for or types the key.

Usage:
    python tools/voice_ai33.py --find "young american male energetic storytelling"
    python tools/voice_ai33.py <slug> --voice elevenlabs_XXXXXXXX --speed 1.0
    python tools/voice_ai33.py <slug>                # uses AI33_VOICE from .env

Only use voices from the library or a clone of YOUR OWN voice. Never clone a real
creator or celebrity: that is impersonation and gets channels taken down.

Word timings: AI33 is asked for a transcript (with_transcript). Its words are matched onto
the free voice's word list, so "at" indices in edit.json keep pointing at the same words.
If no usable transcript comes back, the free voice's timings are stretched to the new audio
length and the script warns you (check sync before rendering).
"""
from __future__ import annotations

import argparse
import asyncio
import difflib
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
API = "https://api.ai33.pro"
UA = "celeb-studio/1.0"


def env(name: str) -> str | None:
    if os.environ.get(name):
        return os.environ[name].strip()
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            if k.strip() == name and v.strip():
                return v.strip().strip('"').strip("'")
    return None


def key() -> str:
    k = env("AI33_API_KEY")
    if not k:
        sys.exit("No AI33 key. Put AI33_API_KEY=... in the .env file in the repo root "
                 "(buy credits on ai33.pro to get one).")
    return k


def call(method: str, path: str, fields: dict | None = None, query: dict | None = None):
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    headers = {"xi-api-key": key(), "User-Agent": UA, "Accept": "application/json"}
    data = None
    if fields is not None:
        b = uuid.uuid4().hex
        parts = []
        for k, v in fields.items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n')
        data = ("".join(parts) + f"--{b}--\r\n").encode("utf-8")
        headers["Content-Type"] = f"multipart/form-data; boundary={b}"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit(f"AI33 {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")


def fetch(url: str, dest: Path) -> Path:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        dest.write_bytes(r.read())
    return dest


def find_voices(q: str, provider: str) -> None:
    res = call("GET", "/v3/voices", query={"provider": provider, "q": q, "page_size": 30})
    for v in res.get("data", []):
        tags = ", ".join(v.get("tags", [])[:6])
        print(f"{v['voice_id']:45} {v.get('name', '')[:28]:28} {tags}")
        if v.get("preview_url"):
            print(f"{'':45} preview: {v['preview_url']}")


# ------------------------------------------------------------------ word timings
def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9$]", "", w.lower())


def transcript_words(data) -> list[dict]:
    """Accepts the transcript shapes TTS services return; gives [{w,start,end}] in seconds."""
    if isinstance(data, dict):
        al = data.get("alignment") or data.get("normalized_alignment")
        if isinstance(al, dict) and "characters" in al:
            chars = al["characters"]
            st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
            out, cur = [], None
            for c, s, e in zip(chars, st, en):
                if c.isspace():
                    if cur:
                        out.append(cur)
                    cur = None
                elif cur is None:
                    cur = {"w": c, "start": s, "end": e}
                else:
                    cur["w"] += c
                    cur["end"] = e
            if cur:
                out.append(cur)
            return out
        for k in ("words", "data", "transcript", "segments", "items"):
            if k in data:
                return transcript_words(data[k])
        return []
    if isinstance(data, list):
        out = []
        for it in data:
            if not isinstance(it, dict):
                continue
            if "words" in it and isinstance(it["words"], list):
                out += transcript_words(it["words"])
                continue
            w = it.get("word") or it.get("text") or it.get("w")
            s = it.get("start", it.get("start_time", it.get("startTime")))
            e = it.get("end", it.get("end_time", it.get("endTime")))
            if w is None or s is None or e is None:
                continue
            out.append({"w": str(w).strip(), "start": float(s), "end": float(e)})
        if out and max(x["end"] for x in out) > 3600:  # milliseconds
            for x in out:
                x["start"] /= 1000
                x["end"] /= 1000
        return out
    return []


def align(target: list[dict], heard: list[dict]) -> tuple[list[dict], float]:
    """Put the heard (AI33) times onto the target word list. Returns (words, match ratio)."""
    a = [norm(x["w"]) for x in target]
    b = [norm(x["w"]) for x in heard]
    times: list[tuple[float, float] | None] = [None] * len(target)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    matched = 0
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            h = heard[blk.b + k]
            times[blk.a + k] = (h["start"], h["end"])
            matched += 1
    # fill gaps (numbers read as words, etc.) by spreading over the neighbours' time
    n = len(times)
    i = 0
    while i < n:
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < n and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i > 0 else 0.0
        t1 = times[j][0] if j < n else (heard[-1]["end"] if heard else t0 + 0.3 * (j - i))
        step = max(0.05, (t1 - t0) / (j - i))
        for k in range(i, j):
            times[k] = (t0 + step * (k - i), t0 + step * (k - i + 1))
        i = j
    out = [{"w": t["w"], "start": round(s, 3), "end": round(e, 3)} for t, (s, e) in zip(target, times)]
    return out, matched / max(1, len(target))


def duration(mp3: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    return float(r.stdout.strip())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--voice", help="prefixed voice id, e.g. elevenlabs_XXXX (or AI33_VOICE in .env)")
    ap.add_argument("--speed", type=float, default=float(env("AI33_SPEED") or 1.0),
                    help="0.5-1.5; 1.0 = natural pace (the creator found faster too rushed)")
    ap.add_argument("--find", metavar="QUERY", help="search the AI33 voice library")
    ap.add_argument("--provider", default="elevenlabs")
    a = ap.parse_args()

    if a.find:
        find_voices(a.find, a.provider)
        return 0
    if not a.slug:
        ap.error("give a project slug, or --find to search voices")
    voice = a.voice or env("AI33_VOICE")
    if not voice:
        sys.exit("No voice. Pass --voice elevenlabs_XXXX or put AI33_VOICE=... in .env "
                 "(find one with --find).")

    import voiceover  # the free voice gives the reference word list (same numbering)
    proj = ROOT / "projects" / a.slug
    out = proj / "out"
    out.mkdir(parents=True, exist_ok=True)
    text = voiceover.narration((proj / "script.md").read_text(encoding="utf-8"))

    ref_dir = out / "_ref"
    ref_dir.mkdir(exist_ok=True)
    asyncio.run(voiceover.speak(text, "en-US-AndrewMultilingualNeural", "+25%",
                                ref_dir / "ref.mp3", ref_dir / "ref.srt"))
    target = json.loads((ref_dir / "words.json").read_text(encoding="utf-8"))

    print(f"AI33: {voice} at speed {a.speed} ({len(text.split())} words)...")
    res = call("POST", "/v3/text-to-speech",
               {"text": text, "voice_id": voice, "speed": a.speed, "with_transcript": "true",
                "file_name": a.slug})
    tid = res.get("task_id") or sys.exit(f"AI33 did not start a task: {res}")
    meta = {}
    for _ in range(180):
        time.sleep(3)
        task = call("GET", f"/v1/task/{tid}")
        st = str(task.get("status", "")).lower()
        meta = task.get("metadata") or {}
        if meta.get("audio_url") and st not in ("pending", "processing", "queued", "running"):
            break
        if st in ("error", "failed", "fail", "cancelled"):
            sys.exit(f"AI33 task failed: {json.dumps(task)[:400]}")
    else:
        sys.exit("AI33 task still not done after 9 minutes; run again later.")

    mp3 = fetch(meta["audio_url"], out / "voiceover.mp3")
    dur = duration(mp3)
    heard = []
    if meta.get("json_url"):
        try:
            heard = transcript_words(json.loads(fetch(meta["json_url"], ref_dir / "ai33.json")
                                                .read_text(encoding="utf-8")))
        except (ValueError, OSError):
            heard = []
    if heard:
        words, ratio = align(target, heard)
        print(f"timings from AI33 transcript: {ratio:.0%} of words matched exactly")
        if ratio < 0.7:
            print("WARNING: low match. Frame-check the sync before handing the video over.")
    else:
        k = dur / max(0.1, target[-1]["end"] + 0.3)
        words = [{"w": t["w"], "start": round(t["start"] * k, 3), "end": round(t["end"] * k, 3)}
                 for t in target]
        print("WARNING: no transcript from AI33; stretched the reference timings. "
              "Frame-check the sync before handing the video over.")
    (out / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
    if meta.get("srt_url"):
        fetch(meta["srt_url"], out / "voiceover.srt")
    print(f"wrote {mp3} ({dur:.1f}s) and words.json ({len(words)} words, same numbering)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
