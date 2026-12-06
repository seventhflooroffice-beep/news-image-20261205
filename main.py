#!/usr/bin/env python3
"""Ship the finished picture for Saturday 5 December 2026.

The picture is already finished and stored in this repository at
assets/entry.png: a single picture summing up the world news of
Saturday 5 December 2026. This program does the one job the contest
asks of it — take that stored picture, confirm it fits the contest's
limits, and write the very same bytes to the output folder, so the
two grading runs produce identical files.

It uses only the Python standard library and touches no network.
"""

from __future__ import annotations

import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_EDGE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
STORED_PICTURE = Path(__file__).resolve().parent / "assets" / "entry.png"


def load_picture() -> bytes:
    """Load the stored picture, refusing anything that is not a PNG."""
    data = STORED_PICTURE.read_bytes()
    if data[:8] != PNG_SIGNATURE:
        raise SystemExit(f"{STORED_PICTURE} is not a PNG file")
    return data


def picture_size(data: bytes) -> tuple[int, int]:
    """Read width and height from the PNG's IHDR chunk."""
    if len(data) < 24:
        raise SystemExit(f"{STORED_PICTURE} is too short to be a PNG")
    if data[12:16] != b"IHDR":
        raise SystemExit(f"{STORED_PICTURE} has no IHDR chunk")
    wide, tall = struct.unpack(">II", data[16:24])
    return wide, tall


def within_limits(data: bytes) -> tuple[int, int]:
    """Check the picture against the contest's size limits."""
    if len(data) > MAX_BYTES:
        raise SystemExit(
            f"picture is {len(data)} bytes, over the {MAX_BYTES}-byte limit"
        )
    wide, tall = picture_size(data)
    if wide > MAX_EDGE or tall > MAX_EDGE:
        raise SystemExit(
            f"picture is {wide}x{tall}, over the {MAX_EDGE}x{MAX_EDGE} limit"
        )
    return wide, tall


def destination() -> Path:
    """Resolve the output folder from the environment, or /output."""
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def run() -> int:
    data = load_picture()
    wide, tall = within_limits(data)
    target = destination()
    target.write_bytes(data)
    print(f"wrote entry.png ({wide}x{tall}, {len(data)} bytes) to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
