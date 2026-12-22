"""Confirm demo health after the live retest."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"

PROBE = (
    "from core.models import InquirySubmission, SiteSettings\n"
    "print('inquiries', InquirySubmission.objects.count())\n"
    "print('probe_left', InquirySubmission.objects.filter(email__startswith='live.').count())\n"
    "s = SiteSettings.objects.first()\n"
    "print('notify_email_set', bool(getattr(s, 'notify_email', '') or ''))\n"
    "print('instagram', repr(getattr(s, 'footer_instagram', '')))\n"
)

with connect() as client:
    run(client, f"cd {APP} && {PY} manage.py shell -c \"{PROBE}\"")
    run(client, "systemctl is-active am-business-demo.service")
    run(client, "journalctl -u am-business-demo.service --since '30 minutes ago' --no-pager "
                "| grep -iE 'error|traceback| 500 ' | tail -20 || echo 'no gunicorn errors'")
    run(client, f"grep -n 'DEBUG =' {APP}/am_business/settings.py | head -1")
