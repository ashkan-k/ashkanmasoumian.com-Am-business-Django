"""Stage 3b — upload the fixed migrations and finish the deploy."""

import io
import os
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

STAMP = "20261128-111624"
APP = "/var/www/am-business-demo"
REMOTE_TAR = f"/tmp/am-migrations-{STAMP}.tar.gz"
FILES = [
    "core/migrations/0018_repair_review_findings.py",
    "core/migrations/0019_admin_coverage.py",
    "core/migrations/0020_seed_admin_content.py",
    "core/migrations/0021_repair_after_schema.py",
]


def pack():
    target = os.path.join(HERE, "migrations.tar.gz")
    with tarfile.open(target, "w:gz") as tar:
        for rel in FILES:
            tar.add(os.path.join(ROOT, rel), arcname=rel)
    print("packed", os.path.getsize(target), "bytes")
    return target


def upload(client, local):
    channel = client.get_transport().open_session()
    channel.exec_command(f"cat > {REMOTE_TAR}")
    with io.open(local, "rb") as fh:
        channel.sendall(fh.read())
    channel.shutdown_write()
    print("upload exit", channel.recv_exit_status())


def main():
    client = connect()
    upload(client, pack())

    commands = [
        f"cd {APP} && tar xzf {REMOTE_TAR} && ls -la core/migrations | tail -6",
        f"cd {APP} && venv/bin/python manage.py migrate --noinput",
        f"cd {APP} && venv/bin/python manage.py repair_review_findings",
        f"cd {APP} && venv/bin/python manage.py showmigrations core | tail -5",
        "systemctl restart am-business-demo.service && sleep 4 && systemctl is-active am-business-demo.service",
        "curl -sS -o /dev/null -w 'root:%{http_code}\\n' http://127.0.0.1:8010/",
        "for p in about/ services/ solutions/ work/ contact/ page/privacy/ page/terms/ sitemap.xml robots.txt; "
        "do printf '%-16s ' $p; curl -sS -o /dev/null -w '%{http_code}\\n' http://127.0.0.1:8010/$p; done",
    ]
    for command in commands:
        print()
        code, out, err = run(client, command)
        if code != 0:
            print("!! failed:", code)
    client.close()


if __name__ == "__main__":
    main()
