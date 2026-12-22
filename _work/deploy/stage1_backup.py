"""Stage 1 — back up the live app before touching anything."""

import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

STAMP = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
APP = "/var/www/am-business-demo"
BACKUPS = "/var/www/backups"

COMMANDS = [
    f"mkdir -p {BACKUPS}",
    # code (everything that matters, without the venv or uploaded media)
    (f"tar czf {BACKUPS}/am-code-{STAMP}.tar.gz -C /var/www "
     f"--exclude='am-business-demo/venv' --exclude='am-business-demo/media' "
     f"--exclude='am-business-demo/staticfiles' --exclude='am-business-demo/__pycache__' "
     f"--exclude='am-business-demo/*/__pycache__' am-business-demo"),
    # database
    f"cp -a {APP}/db.sqlite3 {APP}/db.sqlite3.bak-{STAMP}",
    # server-specific settings
    f"cp -a {APP}/am_business/settings.py {BACKUPS}/settings.py.bak-{STAMP}",
    f"ls -lh {BACKUPS} | tail -5",
    f"ls -lh {APP}/db.sqlite3* | tail -3",
]

with connect() as client:
    for command in COMMANDS:
        code, out, err = run(client, command)
        if code != 0:
            print("FAILED:", command, code, err)
            sys.exit(1)

print("\nbackup stamp:", STAMP)
