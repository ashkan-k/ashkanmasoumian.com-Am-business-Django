"""Stage 2 — package the working tree, upload it, extract, keep server settings."""

import io
import os
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from ssh import connect, run, sftp  # noqa: E402

STAMP = "20261128-111624"
APP = "/var/www/am-business-demo"
REMOTE_TAR = f"/tmp/am-upload-{STAMP}.tar.gz"

EXCLUDE_DIRS = {".git", ".venv", "venv", "_work", "deliverables", "__pycache__",
                "media", "staticfiles", ".freebuff", "node_modules"}
EXCLUDE_FILES = {"db.sqlite3", "get_pip.py", "_probe2.txt"}
EXCLUDE_SUFFIX = (".pyc", ".log", ".mp4", ".bak")


def pack():
    target = os.path.join(ROOT, "_work", "deploy", "upload.tar.gz")
    with tarfile.open(target, "w:gz") as tar:
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            rel_base = os.path.relpath(base, ROOT)
            if rel_base.startswith("tests" + os.sep + "screenshots"):
                dirs[:] = []
                continue
            for name in files:
                if name in EXCLUDE_FILES or name.endswith(EXCLUDE_SUFFIX):
                    continue
                full = os.path.join(base, name)
                rel = os.path.relpath(full, ROOT)
                tar.add(full, arcname=rel)
    size = os.path.getsize(target)
    print(f"packed {size / 1024 / 1024:.1f} MB -> {target}")
    return target


def upload(local):
    client = connect()
    transport = client.get_transport()
    channel = transport.open_session()
    channel.exec_command(f"cat > {REMOTE_TAR}")
    sent = 0
    total = os.path.getsize(local)
    with io.open(local, "rb") as fh:
        while True:
            chunk = fh.read(256 * 1024)
            if not chunk:
                break
            channel.sendall(chunk)
            sent += len(chunk)
            if sent % (4 * 1024 * 1024) < 256 * 1024:
                print(f"  uploaded {sent / 1024 / 1024:.1f}/{total / 1024 / 1024:.1f} MB")
    channel.shutdown_write()
    code = channel.recv_exit_status()
    print("upload exit", code)
    return client


def main():
    local = pack()
    client = upload(local)

    commands = [
        f"ls -lh {REMOTE_TAR}",
        f"cd {APP} && tar xzf {REMOTE_TAR} && echo extracted",
        # the server keeps its own hosts/TLS settings
        f"cp -a /var/www/backups/settings.py.bak-{STAMP} {APP}/am_business/settings.py",
        (f"grep -q 'django.contrib.sitemaps' {APP}/am_business/settings.py || "
         f"sed -i 's|    \"django.contrib.staticfiles\",|    \"django.contrib.staticfiles\",\\n"
         f"    \"django.contrib.sitemaps\",|' {APP}/am_business/settings.py"),
        f"grep -n 'sitemaps\\|ALLOWED_HOSTS' -A3 {APP}/am_business/settings.py | head -14",
        f"cd {APP} && venv/bin/python -c 'import django; print(django.get_version())'",
    ]
    for command in commands:
        code, out, err = run(client, command)
        if code != 0:
            print("FAILED:", command)
            print(err)
            sys.exit(1)
    client.close()
    print("\nstage 2 complete")


if __name__ == "__main__":
    main()
