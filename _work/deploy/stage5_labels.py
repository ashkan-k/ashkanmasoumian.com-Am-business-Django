"""Stage 5 — push the label-enforcing repair and normalise the live menu."""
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
REMOTE_TAR = f"/tmp/am-labels-{STAMP}.tar.gz"
FILES = [
    "core/repairs.py",
    "core/management/commands/repair_review_findings.py",
]

PROBE = (
    "from core.models import Navigation\n"
    "for n in Navigation.objects.filter(parent=None).order_by('order'):\n"
    "    print(n.order, repr(n.title_en), repr(n.title_fa), repr(n.title_ar), n.url)\n"
)


def pack():
    target = os.path.join(HERE, "labels.tar.gz")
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
        f"cd {APP} && tar xzf {REMOTE_TAR} && echo extracted",
        f"cd {APP} && venv/bin/python manage.py repair_review_findings --dry-run",
        f"cd {APP} && venv/bin/python manage.py repair_review_findings",
        f"cd {APP} && venv/bin/python manage.py repair_review_findings --dry-run",
        f"cd {APP} && venv/bin/python manage.py shell -c \"{PROBE}\"",
        "systemctl restart am-business-demo.service && sleep 4 && systemctl is-active am-business-demo.service",
    ]
    for command in commands:
        print()
        code, out, err = run(client, command)
        if code != 0:
            print("!! failed:", code)
    client.close()


if __name__ == "__main__":
    main()
