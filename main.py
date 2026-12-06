#!/usr/bin/env python3
"""Copy the finished 6 December 2026 news poster to the grader's output.

This repository is the entry for make.fun's "Sum up 6 December's world
news in one image" bounty (news-image-20261206). The poster itself —
one 1024x1024 page carrying 28 stories from Sunday 6 December 2026,
14 of them pictured and 14 as one-line briefs, across 11 regions —
is stored beside this script as image.png. It was drawn with an
original renderer written for this entry series; no image libraries
and no network were involved.

All this program does is deliver those bytes, unchanged, to the
place the grading sandbox asks for:

    $MAKEFUN_OUTPUT_DIR/entry.png     (or /output/entry.png)

Should that location refuse the write, the poster is placed next to
this script instead, so a local run still produces entry.png. Only
the Python 3 standard library is used.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

POSTER_SIZE = (1024, 1024)
PNG_MAGIC = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])


def load_poster():
    """Read image.png from this script's folder and sanity-check it."""
    poster = Path(__file__).resolve().parent / "image.png"
    data = poster.read_bytes()
    if data[:8] != PNG_MAGIC:
        raise SystemExit("image.png does not start with a PNG signature")
    # The bounty caps the image at 1 MiB (1048576 bytes).
    if len(data) > 1048576:
        raise SystemExit("image.png exceeds the 1 MiB size limit")
    # Bytes 16..24 of a PNG hold the IHDR width and height.
    if struct.unpack(">II", data[16:24]) != POSTER_SIZE:
        raise SystemExit("image.png is not 1024x1024")
    return data


def destinations():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    yield Path(folder) / "entry.png"
    yield Path(__file__).resolve().parent / "entry.png"


def run():
    data = load_poster()
    digest = hashlib.sha256(data).hexdigest()
    for target in destinations():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        except OSError as exc:
            print("cannot write %s (%s); trying fallback" % (target, exc),
                  file=sys.stderr)
            continue
        print("entry.png -> %s (%d bytes, sha256 %s)"
              % (target, len(data), digest))
        return 0
    print("no writable destination found", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(run())
