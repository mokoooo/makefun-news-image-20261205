#!/usr/bin/env python3
"""Publish the bundled news-image entry.

Locates the sibling entry.png, validates it, and copies it atomically
into the output directory.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 1_048_576
MAX_DIMENSION = 1024


def fail(reason):
    print(f"error: {reason}", file=sys.stderr)
    return 1


def main():
    try:
        source = Path(__file__).resolve().parent / "entry.png"
        try:
            data = source.read_bytes()
        except OSError as exc:
            return fail(f"cannot read {source}: {exc.strerror or exc}")

        if len(data) > MAX_SIZE:
            return fail(f"entry.png is {len(data)} bytes, over the 1048576-byte limit")
        if len(data) < 8 or data[:8] != PNG_SIGNATURE:
            return fail("entry.png does not start with the PNG signature")
        if len(data) < 33:
            return fail("entry.png is too short to contain an IHDR chunk")
        # Walk the PNG chunk structure, verifying each chunk's CRC.
        offset = 8
        first = True
        seen_iend = False
        width = height = None
        while offset < len(data):
            if len(data) - offset < 8:
                return fail("entry.png has a truncated chunk header")
            chunk_length = struct.unpack(">I", data[offset:offset + 4])[0]
            chunk_type = data[offset + 4:offset + 8]
            chunk_name = chunk_type.decode("ascii", "replace")
            if first and (chunk_type != b"IHDR" or chunk_length != 13):
                return fail("entry.png does not start with a valid IHDR chunk")
            if len(data) - offset - 8 < chunk_length + 4:
                return fail(f"entry.png has a truncated {chunk_name} chunk")
            chunk_data = data[offset + 8:offset + 8 + chunk_length]
            stored_crc = struct.unpack(
                ">I", data[offset + 8 + chunk_length:offset + 12 + chunk_length]
            )[0]
            expected_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
            if stored_crc != expected_crc:
                return fail(f"entry.png has a CRC mismatch in {chunk_name} chunk")
            if first:
                width, height = struct.unpack(">II", chunk_data[0:8])
                bit_depth = chunk_data[8]
                color_type = chunk_data[9]
                compression = chunk_data[10]
                filter_method = chunk_data[11]
                interlace = chunk_data[12]
                valid_depths = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8),
                                4: (8, 16), 6: (8, 16)}
                if color_type not in valid_depths or bit_depth not in valid_depths[color_type]:
                    return fail(
                        f"entry.png has an invalid IHDR bit depth {bit_depth} "
                        f"for color type {color_type}"
                    )
                if compression != 0:
                    return fail(f"entry.png has an invalid IHDR compression method {compression}")
                if filter_method != 0:
                    return fail(f"entry.png has an invalid IHDR filter method {filter_method}")
                if interlace not in (0, 1):
                    return fail(f"entry.png has an invalid IHDR interlace method {interlace}")
                first = False
            if chunk_type == b"IEND":
                if chunk_length != 0:
                    return fail("entry.png IEND chunk must be zero-length")
                seen_iend = True
                offset += 12 + chunk_length
                break
            offset += 12 + chunk_length
        if not seen_iend:
            return fail("entry.png is truncated: missing IEND chunk")
        if offset != len(data):
            return fail("entry.png has trailing data after IEND chunk")
        if not 1 <= width <= MAX_DIMENSION:
            return fail(f"PNG width {width} is outside 1..1024")
        if not 1 <= height <= MAX_DIMENSION:
            return fail(f"PNG height {height} is outside 1..1024")

        output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        try:
            out_dir = Path(output_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            return fail(f"cannot create output directory {output_dir}: {exc.strerror or exc}")

        destination = out_dir / "entry.png"
        staging = out_dir / ".entry.png.tmp"
        try:
            with open(staging, "wb") as handle:
                handle.write(data)
            os.chmod(staging, 0o644)
            os.replace(staging, destination)
        except OSError as exc:
            try:
                staging.unlink(missing_ok=True)
            except OSError:
                pass
            return fail(f"cannot write {destination}: {exc.strerror or exc}")

        try:
            written = destination.read_bytes()
        except OSError as exc:
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass
            return fail(f"cannot re-read {destination}: {exc.strerror or exc}")
        if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass
            return fail("written output does not match entry.png")

        print(f"wrote {destination} ({len(data)} bytes)")
        return 0
    except Exception as exc:  # noqa: BLE001 - spec requires no traceback
        return fail(str(exc) or exc.__class__.__name__)


if __name__ == "__main__":
    sys.exit(main())
