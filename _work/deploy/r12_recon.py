"""Recon: what is currently on the demo server."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"

COMMANDS = [
    ("who", "hostname; uname -a; date -u"),
    ("disk", "df -h /var/www | tail -2"),
    ("app tree", f"ls -la {APP} | head -25"),
    ("service", "systemctl is-active am-business-demo.service; systemctl status am-business-demo.service --no-pager | head -12"),
    ("migrations", f"cd {APP} && {PY} manage.py showmigrations core | tail -10"),
    ("local health", "curl -sS -o /dev/null -w 'root:%{http_code}\\n' http://127.0.0.1:8010/"),
    ("public", "curl -sS -o /dev/null -w 'https:%{http_code}\\n' -m 20 https://am-business-demo.ashkanmasoumian.com/"),
    ("backups", "ls -lh /var/www/backups 2>/dev/null | tail -6"),
    ("git rev", f"cd {APP} && git rev-parse --short HEAD 2>/dev/null || echo 'no git on server'"),
    ("settings", f"grep -n 'DEBUG\\|ALLOWED_HOSTS\\|CSRF_TRUSTED' -A2 {APP}/am_business/settings.py | head -24"),
    ("reqs", f"cd {APP} && cat requirements.txt 2>/dev/null | head -20"),
    ("pip freeze", f"cd {APP} && venv/bin/pip freeze 2>/dev/null | head -20"),
]

with connect() as client:
    for label, command in COMMANDS:
        print(f"\n===== {label} =====")
        run(client, command)
