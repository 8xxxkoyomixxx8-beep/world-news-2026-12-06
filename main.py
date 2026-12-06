#!/usr/bin/env python3
"""Deliver entry.png for the news-image-20261206 entry.

The picture itself was drawn beforehand by draw.py and is committed in
this repository.  This program - the part the harness runs - checks the
committed file chunk by chunk, confirms it stays inside the contest
limits (a PNG of at most 1024x1024 pixels and 1048576 bytes), and then
copies it byte for byte into the output directory.  Standard library
only, so it runs in the sealed sandbox with nothing installed.
"""

import os
import struct
import sys
import zlib

LIMIT_EDGE = 1024
LIMIT_BYTES = 1_048_576
SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_header(data):
    """Validate every chunk's CRC; return (width, height) from IHDR."""
    if data[:8] != SIGNATURE:
        raise ValueError("not a PNG file")
    pos = 8
    dims = None
    finished = False
    while pos < len(data):
        if pos + 12 > len(data):
            raise ValueError("chunk overruns the file")
        (length,) = struct.unpack_from(">I", data, pos)
        ctype = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if len(body) != length:
            raise ValueError("short chunk body")
        (crc_seen,) = struct.unpack_from(">I", data, pos + 8 + length)
        if zlib.crc32(ctype + body) & 0xFFFFFFFF != crc_seen:
            raise ValueError("bad CRC on %s chunk" % ctype.decode("latin1"))
        if ctype == b"IHDR":
            dims = struct.unpack_from(">II", body, 0)
        pos += 12 + length
        if ctype == b"IEND":
            finished = True
            break
    if dims is None:
        raise ValueError("IHDR chunk missing")
    if not finished:
        raise ValueError("IEND chunk missing")
    if pos != len(data):
        raise ValueError("extra bytes after IEND")
    return dims


def check_file(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > LIMIT_BYTES:
        raise ValueError("file too large: %d bytes" % len(data))
    w, h = read_header(data)
    if w > LIMIT_EDGE or h > LIMIT_EDGE:
        raise ValueError("image too big: %dx%d" % (w, h))
    return data, w, h


def main(argv):
    root = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(root, "entry.png")
    try:
        data, w, h = check_file(src)
    except (OSError, ValueError) as err:
        print("entry.png failed validation: %s" % err, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    print("OK %s (%dx%d, %d bytes)" % (dest, w, h, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
