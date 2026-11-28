"""Recon 3: local modifications, web server config, runtime versions."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

COMMANDS = [
    ("git diff settings", "cd /var/www/am-business-demo && git diff am_business/settings.py"),
    ("git diff views", "cd /var/www/am-business-demo && git diff core/views_frontend.py | head -60"),
    ("git remote", "cd /var/www/am-business-demo && git remote -v; git branch --show-current"),
    ("venv", "/var/www/am-business-demo/venv/bin/python --version; "
             "/var/www/am-business-demo/venv/bin/pip list 2>/dev/null | head -20"),
    ("apache vhosts", "ls /etc/apache2/sites-enabled/; grep -rn 'am-business-demo' /etc/apache2/sites-enabled/ | head -20"),
    ("apache vhost body", "cat /etc/apache2/sites-enabled/*am-business* 2>/dev/null | head -60"),
    ("ssl", "ls /etc/letsencrypt/live 2>/dev/null | head"),
    ("dns https", "curl -sS -o /dev/null -w 'https:%{http_code}\\n' https://am-business-demo.ashkanmasoumian.com/ || true"),
    ("http direct", "curl -sS -o /dev/null -w 'http:%{http_code}\\n' -H 'Host: am-business-demo.ashkanmasoumian.com' http://127.0.0.1/"),
    ("media size", "du -sh /var/www/am-business-demo/media /var/www/am-business-demo/staticfiles 2>/dev/null"),
    ("static served", "curl -sS -o /dev/null -w '%{http_code}\\n' http://127.0.0.1/static/frontend/css/theme.css"),
    ("requirements", "cat /var/www/am-business-demo/requirements.txt"),
]

with connect() as client:
    for label, command in COMMANDS:
        print(f"\n===== {label} =====")
        run(client, command)
