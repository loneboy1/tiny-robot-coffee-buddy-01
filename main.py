# Tiny Robot Coffee Buddy
#
# Entry for make.fun u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f:
# one square PNG picture, up to 1024x1024 pixels and at most one megabyte,
# of the cutest tiny robot buddy holding a cup of coffee.
#
# The picture is a tiny round robot with big sparkling eyes and blushing
# cheeks, hugging a big warm coffee mug almost as big as itself while
# heart-shaped steam curls up from the cup, in a cozy cafe in warm beige
# and caramel tones. The robot and its coffee cup are the clear subject,
# centered and readable at thumbnail size, so the picture works as a
# game icon. The image was generated for this entry and sized to
# 960x960 PNG (1,002,279 bytes).
#
# This program copies that image to /output/entry.png. It runs with no
# network, in a fresh container, twice, and both runs must write the same
# bytes — a plain copy is deterministic by construction, and the SHA-256
# printed here is the fingerprint that proves it.
#
# Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

import hashlib
import os
import shutil
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576  # 1 MiB, the competition's cap
MAX_DIM = 1024       # 1024x1024, the competition's cap


def fail(message):
    print(f"entry rejected: {message}", file=sys.stderr)
    return 1


def png_dimensions(data):
    # Width and height are the first 8 bytes of the IHDR chunk, which
    # starts at offset 16 in a PNG file.
    if len(data) < 24 or data[12:16] != b"IHDR":
        return None
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def validate_png_structure(data):
    """Walk the whole PNG chunk stream and verify it is structurally
    complete: every chunk's CRC must match, at least one IDAT chunk must
    carry image data, and the file must end with a zero-length IEND chunk.
    A file that only has a plausible magic + IHDR (truncated, corrupted,
    or with a bad CRC) is rejected instead of being copied blindly."""
    pos = 8  # skip the 8-byte PNG signature
    saw_idat = False
    saw_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            return "PNG chunk header is truncated"
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return f"PNG chunk {ctype.decode('latin1')} is truncated"
        stored_crc = int.from_bytes(data[end - 4:end], "big")
        actual_crc = zlib.crc32(ctype + data[pos + 8:end - 4]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            return f"PNG chunk {ctype.decode('latin1')} fails its CRC check"
        if ctype == b"IDAT":
            saw_idat = True
        if ctype == b"IEND":
            if length != 0:
                return "PNG IEND chunk must be empty"
            saw_iend = True
            if end != len(data):
                return "trailing data after the PNG IEND chunk"
            break
        pos = end
    if not saw_idat:
        return "PNG has no IDAT image data"
    if not saw_iend:
        return "PNG has no IEND terminator (file is truncated)"
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        return fail("entry.png is missing from the repository root")
    with open(src, "rb") as f:
        data = f.read()
    if not data:
        return fail("entry.png is empty")
    if len(data) > MAX_BYTES:
        return fail(f"entry.png is {len(data)} bytes, over the 1 MiB cap")

    # The competition asks for a PNG picture: check the PNG magic bytes.
    if not data.startswith(PNG_MAGIC):
        return fail("entry.png is not a PNG file")
    dims = png_dimensions(data)
    if dims is None:
        return fail("entry.png has no readable PNG header")
    # A plausible header is not enough: verify the whole chunk stream
    # (CRCs, image data present, clean IEND terminator) so a truncated
    # or corrupted file is rejected instead of being copied blindly.
    structural_error = validate_png_structure(data)
    if structural_error is not None:
        return fail(f"entry.png is not a complete PNG: {structural_error}")
    width, height = dims
    if width > MAX_DIM or height > MAX_DIM:
        return fail(f"entry.png is {width}x{height}, over the 1024x1024 cap")
    if width != height:
        return fail(f"entry.png is {width}x{height}, not square")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dest)
    os.chmod(dest, 0o644)

    # Prove the copy is byte-identical, not just the same size: hash both
    # files and refuse to report success unless the digests agree.
    src_hash = hashlib.sha256(data).hexdigest()
    with open(dest, "rb") as f:
        dst_hash = hashlib.sha256(f.read()).hexdigest()
    if src_hash != dst_hash:
        return fail("copied entry.png does not match the source")
    print(f"entry.png: {width}x{height}, {len(data)} bytes, "
          f"sha256 {src_hash} -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
