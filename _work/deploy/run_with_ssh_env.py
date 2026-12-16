"""Run a deploy command after loading SSH credentials from the local export.

The password is never printed.  Usage:
    python _work/deploy/run_with_ssh_env.py python _work/deploy/r12_recon.py
"""

import os
import re
import subprocess
import sys

EXPORT = r"C:\Users\ashkan\Desktop\1.json"
PATTERN = re.compile(r"\$env:AM_SSH_PASSWORD='([^']+)'")


def load_password():
    existing = os.environ.get("AM_SSH_PASSWORD")
    if existing:
        return existing
    text = open(EXPORT, encoding="utf-8", errors="replace").read()
    match = PATTERN.search(text)
    if not match:
        raise SystemExit("SSH password not found in the local export")
    return match.group(1)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: run_with_ssh_env.py <command> [args...]")
    env = os.environ.copy()
    env["AM_SSH_PASSWORD"] = load_password()
    env["PYTHONIOENCODING"] = "utf-8"
    raise SystemExit(subprocess.call(sys.argv[1:], env=env))


if __name__ == "__main__":
    main()
