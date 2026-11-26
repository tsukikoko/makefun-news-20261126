#!/usr/bin/env python3
"""Entry program for make.fun's "Sum up 26 November's world news in one
image" bounty (news-image-20261126).

The image was drawn by draw.py (kept in this repository) from the day's
reported stories. Because this repository is pushed through a text-only
channel, the PNG is stored base64-encoded in image_data.txt; this
program decodes it and writes the exact PNG bytes to /output/entry.png.
Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
/output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Standard library only, no network, deterministic: every run writes the
same bytes, and the output is left readable by every user (mode 0644).
"""
import base64
import os
import stat
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def main() -> None:
    encoded = (HERE / "image_data.txt").read_text(encoding="ascii")
    data = base64.b64decode("".join(encoded.split()))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / "entry.png"
    dest.write_bytes(data)
    os.chmod(dest, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
