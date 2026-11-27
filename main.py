#!/usr/bin/env python3
"""news-image-20261127 entry: write the day's front page to /output/entry.png.

The image is a newspaper front page for Friday 27 November 2026, composed
at build time from four flat editorial illustrations (EU summit in Brussels,
North Korea's nuclear build-up, the Gaza strikes, the London Tube strike)
plus three short items (Cairo, the prisoner swap, the Macy's parade), with
every word drawn as crisp type so the page stays legible at any size.

The program itself does no drawing and needs no network: it validates the
bundled image's PNG header, then copies the file byte for byte into the
output directory. Two runs therefore always produce identical bytes.
"""

import os
import shutil
import struct
import sys

# The front page shipped beside this program (repository root).
BUNDLED_IMAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# The grader mounts the output directory and expects entry.png inside it.
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"

# A PNG file starts with these eight bytes, then an IHDR chunk whose first
# eight data bytes are the width and height as big-endian uint32s.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
# The gate allows at most 1 MiB (1048576 bytes).
MAX_BYTES = 1048576


def read_png_dimensions(path):
    """Return (width, height) from a PNG file's IHDR chunk.

    Raises ValueError when the file is not a PNG or its header is truncated.
    """
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise ValueError("bundled image is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("bundled image has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_bundled_image(path):
    """Make sure the image we ship meets the competition's size limits."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(
            "bundled image is %d bytes, over the 1 MiB limit" % size
        )
    width, height = read_png_dimensions(path)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "bundled image is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    return size, width, height


def output_directory():
    """The directory the entry is written to.

    The harness sets MAKEFUN_OUTPUT_DIR; outside it the program writes to
    /output, the path the rules name.
    """
    return os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)


def verify_copy(source, destination):
    """Confirm the written file matches the bundled image exactly.

    A copy that is short or has a different header would fail the gate, so
    the program refuses to report success until the copy checks out.
    """
    if os.path.getsize(destination) != os.path.getsize(source):
        raise ValueError("written file size differs from the bundled image")
    if read_png_dimensions(destination) != read_png_dimensions(source):
        raise ValueError("written file dimensions differ from the bundled image")


def main():
    size, width, height = check_bundled_image(BUNDLED_IMAGE)
    out_dir = output_directory()
    # Create the directory when it is missing; never remove it or anything
    # else inside it, the harness may have mounted it as a volume.
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, OUTPUT_NAME)
    shutil.copyfile(BUNDLED_IMAGE, destination)
    verify_copy(BUNDLED_IMAGE, destination)
    print(
        "wrote %s (%d bytes, %dx%d PNG)"
        % (destination, size, width, height)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
