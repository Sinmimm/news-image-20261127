#!/usr/bin/env python3
"""main.py — entry program for make.fun news-image-20261127.

Copies the pre-rendered entry.png into the output directory. The image is
produced at build time by compose_frontpage.py and shipped in this repository,
so this program needs no network, no randomness and no clock: two runs write
identical bytes.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
