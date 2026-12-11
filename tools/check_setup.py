"""One-time setup check. Installs what is missing. No keys, no licence, no device lock.

Usage:  python tools/check_setup.py
"""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys

PACKAGES = {"yt_dlp": "yt-dlp", "edge_tts": "edge-tts"}


def main() -> int:
    ok = True
    if sys.version_info < (3, 9):
        print(f"[X] Python {sys.version.split()[0]} is too old, need 3.9+")
        return 1
    print(f"[OK] Python {sys.version.split()[0]}")

    missing = [pip for mod, pip in PACKAGES.items() if importlib.util.find_spec(mod) is None]
    if missing:
        print(f"[..] installing: {' '.join(missing)}")
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-U", *missing])
        ok &= r.returncode == 0
    for mod, pip in PACKAGES.items():
        print(f"[{'OK' if importlib.util.find_spec(mod) else 'X'}] {pip}")

    for tool, why in {"git": "saving research to GitHub", "ffmpeg": "optional: joining audio/video later"}.items():
        print(f"[{'OK' if shutil.which(tool) else '--'}] {tool} ({why})")

    print("\nReady." if ok else "\nSomething failed above; fix it and run again.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
