"""Reconnaissance: what is actually running on the demo server?"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

COMMANDS = [
    ("os", "cat /etc/os-release | head -3; uname -r"),
    ("web server", "which nginx && nginx -v 2>&1; systemctl is-active nginx"),
    ("python", "python3 --version; which python3"),
    ("sites", "ls -la /etc/nginx/sites-enabled/ 2>/dev/null"),
    ("services", "systemctl list-units --type=service --state=running | grep -Ei 'gunicorn|uwsgi|python|am-|django' || true"),
    ("web roots", "ls -la /var/www 2>/dev/null; ls -la /opt 2>/dev/null | head -20; ls -la /root 2>/dev/null | head -20"),
    ("home dirs", "ls -la /home 2>/dev/null"),
    ("docker", "which docker && docker ps --format '{{.Names}} {{.Image}}' 2>/dev/null || echo 'no docker'"),
    ("ports", "ss -ltnp 2>/dev/null | head -20"),
    ("disk", "df -h / | tail -1"),
    ("memory", "free -m | head -2"),
]

with connect() as client:
    for label, command in COMMANDS:
        print(f"\n===== {label} =====")
        run(client, command)
