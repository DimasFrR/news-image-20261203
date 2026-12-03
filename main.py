#!/usr/bin/env python3
"""Entry program for news-image-20261203.

Copies the entry image shipped in this repository to the output
directory as /output/entry.png, then verifies the copy is a whole
1024x1024 PNG. Standard library only; no network; deterministic:
the same bytes are written on every run.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)

    with open(dst, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        sys.exit("expected 1024x1024, got %sx%s" % (width, height))
    print("entry.png: %d bytes, sha256 %s"
          % (len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
