#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

Writes the entry picture to /output/entry.png. The picture was made with an
image model from a prompt written for this bounty (allowed by the rules):
a round robot vacuum in a tiny cowboy hat, side brush twitching like a
gunslinger's hand, locked in a high-noon stare-down on a living-room rug
with one lone red-striped sock standing its ground, a dust-bunny tumbleweed
rolling between them. No text anywhere in the image.

The program itself is deliberately boring and deterministic: it copies the
shipped PNG byte-for-byte, so every run produces the identical picture.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "standoff.png")
DESTINATION = "/output/entry.png"
MAX_BYTES = 1024 * 1024  # gate: at most 1 MiB
MAX_SIDE = 1024  # gate: at most 1024 by 1024 pixels
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path: str) -> tuple[int, int]:
    """Read (width, height) from the PNG IHDR chunk, stdlib only."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR first chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing picture: {SOURCE}", file=sys.stderr)
        return 1
    size = os.path.getsize(SOURCE)
    if size == 0 or size > MAX_BYTES:
        print(f"picture size {size} outside gate limits", file=sys.stderr)
        return 1
    try:
        width, height = png_dimensions(SOURCE)
    except (OSError, ValueError) as error:
        print(f"bad picture: {error}", file=sys.stderr)
        return 1
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"picture {width}x{height} exceeds {MAX_SIDE}x{MAX_SIDE}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    # Copy via a temp file in the same directory, then rename, so the
    # destination is never a half-written picture.
    staging = DESTINATION + ".tmp"
    shutil.copyfile(SOURCE, staging)
    os.replace(staging, DESTINATION)
    print(f"wrote {DESTINATION} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
