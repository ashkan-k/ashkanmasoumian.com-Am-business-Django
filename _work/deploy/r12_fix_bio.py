"""Upload the founder-bio fix + migration 0024 and apply it."""

import io
import os
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"
STAMP = io.open(os.path.join(HERE, "r12_stamp.txt"), encoding="utf-8").read().strip()
REMOTE = f"/tmp/am-r12-fix-{STAMP}.tar.gz"
FILES = [
    "core/repairs.py",
    "core/migrations/0024_rev12_founder_bio.py",
    "core/tests.py",
]


def pack():
    target = os.path.join(HERE, "r12_fix.tar.gz")
    with tarfile.open(target, "w:gz") as tar:
        for rel in FILES:
            tar.add(os.path.join(ROOT, rel), arcname=rel)
    print("packed", os.path.getsize(target), "bytes")
    return target


client = connect()
channel = client.get_transport().open_session()
channel.exec_command(f"cat > {REMOTE}")
with io.open(pack(), "rb") as fh:
    channel.sendall(fh.read())
channel.shutdown_write()
print("upload exit", channel.recv_exit_status())

PROBE = (
    "from core.models import LeadershipRole\n"
    "r = LeadershipRole.objects.first()\n"
    "print('bio_en', r.bio_en[:90])\n"
)

commands = [
    f"cd {APP} && tar xzf {REMOTE} && echo extracted",
    f"cd {APP} && {PY} manage.py showmigrations core | tail -3",
    f"cd {APP} && {PY} manage.py migrate --noinput",
    f"cd {APP} && {PY} manage.py repair_review_findings",
    f"cd {APP} && {PY} manage.py shell -c \"{PROBE}\"",
    "systemctl restart am-business-demo.service && sleep 5 && systemctl is-active am-business-demo.service",
    "curl -sS http://127.0.0.1:8010/about/ | grep -o 'Leads the strategic[^<]*' | head -2",
    "curl -sS http://127.0.0.1:8010/about/ | grep -c 'corporate growth' || true",
]
for command in commands:
    print()
    code, out, err = run(client, command)
    if code != 0:
        print("!! failed", code, err[:300])
client.close()
