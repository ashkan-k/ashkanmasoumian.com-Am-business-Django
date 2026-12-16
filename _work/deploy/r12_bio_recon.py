import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"

PROBE = (
    "from core.models import LeadershipRole\n"
    "for r in LeadershipRole.objects.all():\n"
    "    print(r.id, repr(r.title_en), '|', repr(r.name_en))\n"
    "    print('  bio_en', repr(r.bio_en))\n"
    "    print('  bio_fa', repr(r.bio_fa))\n"
    "    print('  bio_ar', repr(r.bio_ar))\n"
    "    print('  resp_en', repr(r.responsibilities_en))\n"
)

with connect() as client:
    run(client, f"cd {APP} && {PY} manage.py shell -c \"{PROBE}\"")
