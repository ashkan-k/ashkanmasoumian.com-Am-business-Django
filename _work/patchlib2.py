"""Regex patching with function replacement (no backslash escaping problems)."""

import io
import re
import sys


def read(path):
    with io.open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def sub(path, pattern, repl, expect=1, flags=re.S, allow_missing=False):
    src = read(path)
    crlf = "\r\n" in src
    if crlf:
        repl = repl.replace("\r\n", "\n").replace("\n", "\r\n")
    new, count = re.subn(pattern, lambda _m: repl, src, count=expect, flags=flags)
    if count != expect:
        if allow_missing and count == 0:
            print(f"  skip {path}: already applied")
            return
        print(f"FAIL {path}: {count} match(es) for {pattern[:80]!r}")
        sys.exit(1)
    write(path, new)
    print(f"  ok {path}: {pattern[:60]!r}")
