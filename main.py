"""Deliver the finished front page to the grader's output directory.

The picture itself -- one newspaper page summing up the world news of
Saturday 5 December 2026 -- is already finished and committed in this
repository as ``entry.png``. This program draws nothing and changes
nothing: it only checks that the committed picture is a whole, genuine
PNG inside the size limit -- every chunk's checksum verified, the chunk
sequence well-formed, and nothing after the final chunk -- then lays
its exact bytes down as ``entry.png``
in the grader's output directory, and reads the copy back to prove it
matches the original byte for byte.
"""

import os
import struct
import sys
import zlib
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
BYTE_LIMIT = 1_048_576
PICTURE = "entry.png"
WORLD_READABLE = 0o644


def fail(message):
    """Print a clean, named failure and stop with a non-zero exit."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def validate_png_chunks(blob):
    """Walk the PNG chunk structure and check the picture is whole.

    Verifies every chunk's CRC against its type and data, that the
    chunk sequence is well-formed (IHDR first, IEND last, at least one
    IDAT in between), and that the file ends exactly at the end of the
    IEND chunk with no trailing bytes.
    """
    offset = len(PNG_MAGIC)
    first = True
    seen_idat = False
    seen_iend = False
    while offset < len(blob):
        if offset + 8 > len(blob):
            fail("committed picture is truncated inside a chunk header")
        length = struct.unpack(">I", blob[offset:offset + 4])[0]
        chunk_type = blob[offset + 4:offset + 8]
        data_start = offset + 8
        data_end = data_start + length
        if data_end + 4 > len(blob):
            fail(
                f"committed picture is truncated inside a "
                f"{chunk_type.decode('latin-1')} chunk"
            )
        stored_crc = struct.unpack(">I", blob[data_end:data_end + 4])[0]
        actual_crc = zlib.crc32(blob[offset + 4:data_end]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail(
                f"committed picture has a bad CRC in its "
                f"{chunk_type.decode('latin-1')} chunk"
            )
        if first and chunk_type != b"IHDR":
            fail("committed picture does not start with an IHDR chunk")
        first = False
        if chunk_type == b"IDAT":
            seen_idat = True
        if chunk_type == b"IEND":
            seen_iend = True
            if data_end + 4 != len(blob):
                fail("committed picture has trailing bytes after IEND")
            break
        offset = data_end + 4
    if not seen_iend:
        fail("committed picture has no IEND chunk")
    if not seen_idat:
        fail("committed picture has no IDAT chunk")


def read_committed_picture(repo_dir):
    """Read the picture shipped in this repository and sanity-check it."""
    picture = repo_dir / PICTURE
    try:
        blob = picture.read_bytes()
    except FileNotFoundError:
        fail(f"committed picture {picture} is missing from the repository")
    except OSError as exc:
        fail(f"could not read committed picture {picture}: {exc}")
    if not blob.startswith(PNG_MAGIC):
        fail("committed picture is not a PNG file (bad signature)")
    if len(blob) > BYTE_LIMIT:
        fail(
            f"committed picture is {len(blob)} bytes, "
            f"over the {BYTE_LIMIT}-byte limit"
        )
    validate_png_chunks(blob)
    return blob


def resolve_output_dir():
    """Find the grader's output directory and make sure it exists."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    folder = Path(chosen)
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        fail(f"could not create output directory {folder}: {exc}")
    return folder


def write_picture(blob, folder):
    """Write the picture atomically, then make it world-readable."""
    target = folder / PICTURE
    staging = folder / (PICTURE + ".staging")
    try:
        with open(staging, "wb") as handle:
            handle.write(blob)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(staging, target)
    except OSError as exc:
        try:
            staging.unlink(missing_ok=True)
        except OSError:
            pass
        fail(f"could not write output picture {target}: {exc}")
    try:
        os.chmod(target, WORLD_READABLE)
    except OSError as exc:
        fail(f"could not set permissions on output picture {target}: {exc}")
    return target


def check_copy(blob, target):
    """Read the delivered picture back and compare it with the original."""
    try:
        delivered = target.read_bytes()
    except OSError as exc:
        fail(f"could not read back output picture {target}: {exc}")
    if delivered != blob:
        fail("output picture does not match the committed picture")


def main():
    repo_dir = Path(__file__).resolve().parent
    blob = read_committed_picture(repo_dir)
    folder = resolve_output_dir()
    target = write_picture(blob, folder)
    check_copy(blob, target)
    print(f"wrote {target} ({len(blob)} bytes)")


if __name__ == "__main__":
    main()
