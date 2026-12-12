"""Frame grid of a downloaded clip, to pick exact moments for the edit.

    python tools/clip_grid.py projects/<slug>/assets/real/clip.mp4 [--step 4] [--out grid.jpg]

Every thumb is an exact seek, so the label is the real time to put in edit.json "start".
Before rendering, also check the start / middle / end frame of each chosen shot: interviews
and news packages cut to other people or text cards mid-shot.
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

TW, TH = 320, 180


def frame(src: Path, t: float) -> Image.Image:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1",
                          "-vf", f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:-1:-1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(raw) < TW * TH * 3:
        return Image.new("RGB", (TW, TH))
    return Image.frombytes("RGB", (TW, TH), raw[:TW * TH * 3])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", type=Path)
    ap.add_argument("--step", type=float, default=4)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                "csv=p=0", str(a.clip)], capture_output=True, text=True).stdout.strip())
    times = [i * a.step for i in range(int(dur // a.step) + 1) if i * a.step < dur - 0.2]
    cols = 6
    sheet = Image.new("RGB", (TW * cols, TH * ((len(times) + cols - 1) // cols)))
    for i, t in enumerate(times):
        im = frame(a.clip, t)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 64, 18], fill="black")
        d.text((4, 3), f"{int(t // 60)}:{t % 60:04.1f}", fill="yellow")
        sheet.paste(im, ((i % cols) * TW, (i // cols) * TH))
    out = a.out or a.clip.with_suffix(".grid.jpg")
    sheet.save(out, quality=80)
    print(f"{a.clip.name}: {dur:.1f}s, {len(times)} frames -> {out}")


if __name__ == "__main__":
    main()
