#!/usr/bin/env python3
"""Smoke Detector Restaurant Review entry.

Writes a one-line restaurant review, told by a kitchen smoke detector
reviewing a burnt dinner in the voice of a food critic, to
/output/entry.txt as UTF-8.
"""

import os
import stat
import sys

LINE = (
    "Five stars for drama: the chicken arrived carbonized, the sauce "
    "smoked like a tire fire, and I screamed before anyone said medium-rare."
)

OUTPUT_PATH = "/output/entry.txt"


def validate(line: str) -> None:
    """Raise ValueError unless line satisfies the entry gate."""
    if not isinstance(line, str):
        raise ValueError("entry must be a string")
    if not 1 <= len(line) <= 180:
        raise ValueError(f"entry must be 1-180 characters, got {len(line)}")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    for char in line:
        code = ord(char)
        if code < 32 or code == 127:
            raise ValueError(
                f"entry must not contain control characters, found U+{code:04X}"
            )
    # The gate counts characters; also confirm the line encodes cleanly
    # as UTF-8 so the written file can never be malformed.
    line.encode("utf-8")


def main() -> int:
    validate(LINE)

    output_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(output_dir, exist_ok=True)

    payload = (LINE + "\n").encode("utf-8")
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(payload)
    os.chmod(OUTPUT_PATH, 0o644)

    with open(OUTPUT_PATH, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise RuntimeError("read-back verification failed: content mismatch")

    decoded = written.decode("utf-8")
    if not decoded.endswith("\n") or decoded.count("\n") != 1:
        raise RuntimeError("read-back verification failed: expected one line")
    read_back_line = decoded[:-1]
    validate(read_back_line)
    if read_back_line != LINE:
        raise RuntimeError("read-back verification failed: line mismatch")

    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        raise RuntimeError(
            f"read-back verification failed: mode is {oct(mode)}, expected 0o644"
        )

    print(LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
