#!/usr/bin/env python3
"""main.py — entry program for make.fun news-image-20261127.

Writes entry.png to the output directory. Deterministic byte copy:
no network, no randomness, no clock. The image itself is produced by
compose_frontpage.py (run at build time) and shipped in this repository.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
