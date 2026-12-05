#!/usr/bin/env python3
"""Copy the pre-rendered front page to the grader output directory.

The image (entry.png, 1024x1024, rendered at build time by generator.py)
is shipped in this repo. This program only copies it to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR) and verifies the sha256, so the run is fully
deterministic. Standard library only.
"""
import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = "9ad4695f4a90c4a3e5d362d7ebeb957f1b9c361e4f66e8455b76f9281a78fefd"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as fh:
        magic = fh.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        sys.exit("entry.png is not a PNG file")
    size = os.path.getsize(src)
    if size > 1048576:
        sys.exit("entry.png is %d bytes, over the 1 MiB bounty cap" % size)
    shutil.copyfile(src, dst)
    got = sha256_of(dst)
    if got != EXPECTED_SHA256:
        sys.exit("sha256 mismatch: got %s, expected %s" % (got, EXPECTED_SHA256))
    print("wrote %s sha256=%s" % (dst, got))


if __name__ == "__main__":
    main()
