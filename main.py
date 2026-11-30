#!/usr/bin/env python3
"""Cutest Cat Picture Showdown entry — "The Box Was Too Small".

Writes the AI-generated picture (artwork.png, a tiny orange tabby kitten
wedged into a cardboard box far too small for it, caught mid-yawn) to
/output/entry.png, byte for byte, and verifies the gate limits first:
a whole PNG, 1024x1024 pixels, at most 1 MiB.

Anchor: makefun anchor a841df1d9af46cd8361f9cffddeb4219489e5da07384521d16f4e78b491d622aeda2446c400c3671c96d19e04e70e020 round 34416772
"""

import hashlib
import os
import shutil
import struct
import sys

ARTWORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "artwork.png")
EXPECTED_SHA256 = "9ceb526bf646b30d8a670d2132ad67da330c89beab6a1d067a7a2509b27b657e"
MAX_BYTES = 1048576


def read_png_size(path):
    """Return (width, height) of a PNG by parsing its IHDR chunk."""
    with open(path, "rb") as f:
        header = f.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    data = open(ARTWORK, "rb").read()
    if len(data) > MAX_BYTES:
        raise SystemExit("artwork exceeds the 1 MiB gate: %d bytes" % len(data))
    width, height = read_png_size(ARTWORK)
    if (width, height) != (1024, 1024):
        raise SystemExit("artwork is %dx%d, gate wants 1024x1024" % (width, height))
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("artwork sha256 mismatch: %s" % digest)

    shutil.copyfile(ARTWORK, out_path)
    check = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    assert check == EXPECTED_SHA256, "copied file sha256 mismatch"
    out_w, out_h = read_png_size(out_path)
    assert (out_w, out_h) == (1024, 1024), "output is not 1024x1024"
    assert os.path.getsize(out_path) == len(data), "output size mismatch"
    print("entry.png: %dx%d PNG, %d bytes, sha256 %s" % (width, height, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
