#!/usr/bin/env python3
"""Entry point for the Sunday 6 December 2026 world-news image.

Copies the front page this repository ships (entry.png, drawn by
draw_poster.py) to the output directory make.fun grades, then verifies
the copy against the competition gate before reporting success:
it must be a whole PNG, at most 1024x1024 pixels, at most 1,048,576
bytes. A copy that fails a cap is an error, not a silent pass.

The program is deterministic: it copies the same shipped bytes every
time, so repeated runs write byte-identical output. Standard library
only, no network.
"""
import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

MAX_WIDTH = 1024
MAX_HEIGHT = 1024
MAX_BYTES = 1_048_576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk (no image library)."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk first")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)

    size = target.stat().st_size
    width, height = png_dimensions(target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"wrote {target} ({width}x{height}, {size} bytes, sha256 {digest})")
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise SystemExit(
            f"gate FAIL: image is {width}x{height}, cap is "
            f"{MAX_WIDTH}x{MAX_HEIGHT}")
    if size > MAX_BYTES:
        raise SystemExit(
            f"gate FAIL: image is {size} bytes, cap is {MAX_BYTES}")
    print("gate OK: within 1024x1024 and 1,048,576 bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
