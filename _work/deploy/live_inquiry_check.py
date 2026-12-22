"""Inspect and then delete live probe inquiries created by live_retest_rev12."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"
EMAILS = sys.argv[1:]
if not EMAILS:
    raise SystemExit("usage: live_inquiry_check.py email [email...]")

quoted = ",".join(repr(email) for email in EMAILS)
probe = (
    "from core.models import InquirySubmission, Solution\n"
    f"emails = [{quoted}]\n"
    "rows = InquirySubmission.objects.filter(email__in=emails)\n"
    "print('probe_count', rows.count())\n"
    "for r in rows:\n"
    "    print(r.submission_id, r.form_type, r.language, r.email, r.source_page, "
    "r.cta_id, r.selected_solution, r.utm_source, r.utm_campaign, r.services, r.status)\n"
    "print('bad_emails_stored', InquirySubmission.objects.filter(email='bad').count())\n"
    "for sol in Solution.objects.all():\n"
    "    print('solution', sol.key, '| tagline_ar', (sol.tagline_ar or '')[:80], "
    "'| leftover', 'هذه الصفحة قيد الترجمة' in (sol.tagline_ar or '') or "
    "(sol.tagline_ar or '') == 'الاستراتيجية والاستشارات')\n"
    "print('deleting', rows.delete()[0])\n"
)

with connect() as client:
    run(client, f"cd {APP} && {PY} manage.py shell -c \"{probe}\"")
    run(client, "systemctl is-active am-business-demo.service")
    run(client, "journalctl -u am-business-demo.service --since '15 minutes ago' --no-pager "
                "| grep -iE 'error|traceback| 500 ' | tail -20 || echo 'no gunicorn errors'")
    run(client, f"grep -n 'DEBUG =' {APP}/am_business/settings.py | head -2")
    run(client, f"cd {APP} && {PY} manage.py showmigrations core | tail -4")
    run(client, "curl -sS -o /dev/null -w 'about:%{http_code}\\n' -H 'Host: am-business-demo.ashkanmasoumian.com' "
                "http://127.0.0.1:8010/about/")
    run(client, "curl -sS http://127.0.0.1:8010/robots.txt -H 'Host: am-business-demo.ashkanmasoumian.com'")
