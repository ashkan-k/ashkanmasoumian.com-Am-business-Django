"""Exact-text patching that tolerates the file's own line endings."""

import io
import sys


def read(path):
    with io.open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def patch(path, pairs, quiet=False):
    src = read(path)
    crlf = "\r\n" in src
    for old, new in pairs:
        if crlf:
            old = old.replace("\r\n", "\n").replace("\n", "\r\n")
            new = new.replace("\r\n", "\n").replace("\n", "\r\n")
        count = src.count(old)
        if count != 1:
            print(f"FAIL {path}: pattern found {count} times -> {old.strip()[:70]!r}")
            sys.exit(1)
        src = src.replace(old, new)
    write(path, src)
    if not quiet:
        print(f"patched {path} ({len(pairs)} replacements)")
