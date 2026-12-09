#!/usr/bin/env python3
"""robot-proof: one sentence proving its writer is human, not a robot.

Writes the entry sentence to $MAKEFUN_OUTPUT_DIR/entry.txt (default
/output/entry.txt) with no trailing newline, then re-reads the file and
verifies it byte for byte. Standard library only.

Usage:
    python main.py                # write to $MAKEFUN_OUTPUT_DIR/entry.txt
    python main.py --out <path>   # write to a specific path
    python main.py --check        # validate only, write nothing
"""

import argparse
import hashlib
import os
import sys

ENTRY = "I failed the CAPTCHA twice, apologized to the traffic lights, and got locked out for proving I am human too aggressively."

MAX_CHARS = 200
MAX_WORDS = 25


def validate(text):
    """Check the sentence against the bounty caps. Raises ValueError."""
    if not text or text != text.strip():
        raise ValueError("entry must not be empty or have leading/trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line with no newline")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError("entry must be 1-%d characters, got %d" % (MAX_CHARS, len(text)))
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence ending in a single period")
    if "?" in text or "!" in text:
        raise ValueError("entry must be exactly one sentence (no ? or !)")
    words = text.split()
    if len(words) > MAX_WORDS:
        raise ValueError("entry must be at most %d words, got %d" % (MAX_WORDS, len(words)))
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the robot-proof entry sentence.")
    parser.add_argument("--out", default=None, help="Write entry.txt to this path")
    parser.add_argument("--check", action="store_true", help="Validate only, write nothing")
    args = parser.parse_args(argv)

    text = validate(ENTRY)
    data = text.encode("utf-8")

    if args.check:
        print("check ok: %d chars, %d words, %d bytes" % (len(text), len(text.split()), len(data)))
        print("sha256: %s" % hashlib.sha256(data).hexdigest())
        return 0

    if args.out:
        out_path = args.out
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
        out_path = out_dir if out_dir.endswith("entry.txt") else os.path.join(out_dir, "entry.txt")

    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)

    with open(out_path, "rb") as f:
        back = f.read()
    if back != data:
        print("ERROR: re-read bytes differ from entry", file=sys.stderr)
        return 1

    print(text)
    print("wrote %s: %d bytes, sha256 %s" % (out_path, len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
