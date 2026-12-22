"""Stage 3 — migrate, repair the reviewed data, refresh static files, restart."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"

COMMANDS = [
    ("django check", f"cd {APP} && {PY} manage.py check"),
    ("migrations applied", f"cd {APP} && {PY} manage.py showmigrations core | tail -8"),
    ("migrate", f"cd {APP} && {PY} manage.py migrate --noinput"),
    ("repair reviewed data", f"cd {APP} && {PY} manage.py repair_review_findings"),
    ("collectstatic", f"cd {APP} && {PY} manage.py collectstatic --noinput | tail -3"),
    ("restart", "systemctl restart am-business-demo.service && sleep 4 && systemctl is-active am-business-demo.service"),
    ("local health", "curl -sS -o /dev/null -w 'root:%{http_code}\\n' http://127.0.0.1:8010/"),
    ("local pages", "for p in about services solutions work contact page/privacy page/terms sitemap.xml robots.txt; "
                    "do printf '%-18s ' $p; curl -sS -o /dev/null -w '%{http_code}\\n' http://127.0.0.1:8010/$p; done"),
    ("log tail", "journalctl -u am-business-demo.service -n 12 --no-pager | tail -12"),
]

with connect() as client:
    for label, command in COMMANDS:
        print(f"\n===== {label} =====")
        code, out, err = run(client, command)
        if code != 0 and label not in ("log tail",):
            print("!! command failed", code)
