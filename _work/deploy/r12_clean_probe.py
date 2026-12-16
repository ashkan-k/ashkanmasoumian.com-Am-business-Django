"""Inspect and clean the deploy probe inquiry."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"

PROBE = (
    "from core.models import InquirySubmission\n"
    "qs = InquirySubmission.objects.filter(goal__contains='Rev1.2 deploy probe')\n"
    "print('probe rows', qs.count())\n"
    "for r in qs:\n"
    "    print(r.id, r.form_type, '|', r.name, '|', r.email, '|', r.phone, '|', r.company, '|', r.country)\n"
    "    print('   consent fields:', [f.name for f in r._meta.fields if 'consent' in f.name])\n"
    "print('last created', InquirySubmission.objects.order_by('-id').values('id','form_type','created_at').first())\n"
    "print('deleted', qs.delete()[0])\n"
    "print('remaining total', InquirySubmission.objects.count())\n"
)

with connect() as client:
    run(client, f"cd {APP} && {PY} manage.py shell -c \"{PROBE}\"")
