"""Deeper recon: service unit, ports, app directory, TLS termination."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

COMMANDS = [
    ("unit", "systemctl cat am-business-demo.service"),
    ("status", "systemctl status am-business-demo.service --no-pager -l | head -20"),
    ("ports", "ss -ltnp | grep -E ':80|:443|:8010' || true"),
    ("tls front", "which caddy apache2 2>/dev/null; systemctl is-active caddy apache2 2>/dev/null; "
                  "ls -la /etc/caddy 2>/dev/null | head"),
    ("app dir", "ls -la /var/www/am-business-demo | head -30"),
    ("app git", "cd /var/www/am-business-demo && git log --oneline -3 2>/dev/null; "
                "git status --short 2>/dev/null | head -10"),
    ("venv", "ls -la /var/www/am-business-demo/.venv/bin/python* 2>/dev/null; "
             "/var/www/am-business-demo/.venv/bin/python --version 2>/dev/null"),
    ("settings", "sed -n '1,40p' /var/www/am-business-demo/am_business/settings.py"),
    ("db", "ls -la /var/www/am-business-demo/db.sqlite3 2>/dev/null; "
           "grep -A6 DATABASES /var/www/am-business-demo/am_business/settings.py | head -12"),
    ("media/static", "ls -la /var/www/am-business-demo/staticfiles 2>/dev/null | head -5; "
                     "du -sh /var/www/am-business-demo/media 2>/dev/null"),
    ("env", "ls -la /var/www/am-business-demo/.env* 2>/dev/null; "
            "grep -rn 'env' /etc/systemd/system/am-business-demo.service | head -5"),
    ("backups", "ls -la /var/www/backups | tail -10"),
    ("curl local", "curl -sS -o /dev/null -w '%{http_code}\\n' http://127.0.0.1:8010/ ; "
                   "curl -sS -o /dev/null -w '%{http_code}\\n' -H 'Host: am-business-demo.ashkanmasoumian.com' http://127.0.0.1:8010/"),
]

with connect() as client:
    for label, command in COMMANDS:
        print(f"\n===== {label} =====")
        run(client, command)
