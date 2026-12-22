"""Check production logs and the contact form end-to-end."""

import http.cookiejar
import os
import re
import secrets
import ssl
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

BASE = "https://am-business-demo.ashkanmasoumian.com"
APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"


def opener():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()),
    )


o = opener()
page = o.open(BASE + "/contact/", timeout=45).read().decode("utf-8")
match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page)
token = match.group(1)
marker = "Rev1.2 deploy probe " + secrets.token_hex(4)

form = {
    "csrfmiddlewaretoken": token,
    "project-name": "Deploy Probe",
    "project-email": "probe@example.com",
    "project-phone": "90000000",
    "project-country_code": "+968",
    "project-company": "Probe Co",
    "project-country": "Oman",
    "project-website_url": "",
    "project-goal": marker,
    "project-consent": "on",
}
req = urllib.request.Request(
    BASE + "/contact/submit/project-discussion/",
    data=urllib.parse.urlencode(form).encode(),
    headers={"Referer": BASE + "/contact/"},
)
try:
    resp = o.open(req, timeout=45)
    print("post status", resp.status, "final url", resp.geturl())
except urllib.error.HTTPError as exc:
    print("post HTTPError", exc.code)

with connect() as client:
    probe = (
        "from core.models import InquirySubmission\n"
        f"q = InquirySubmission.objects.filter(goal__contains='{marker}')\n"
        "print('created', q.count())\n"
        "if q.exists():\n"
        "    r = q.first(); print('type', r.form_type, '| email', r.email, '| consent', r.consent_given)\n"
        "    print('deleting probe rows', q.delete()[0])\n"
    )
    print("\n== form round trip ==")
    run(client, f"cd {APP} && {PY} manage.py shell -c \"{probe}\"")
    print("\n== gunicorn errors (10 min) ==")
    run(client, "journalctl -u am-business-demo.service --since '10 minutes ago' --no-pager "
                "| grep -iE 'error|traceback| 500 ' | tail -10 || echo 'none'")
    print("\n== admin page ==")
    run(client, "curl -sS -o /dev/null -w 'admin:%{http_code}\\n' http://127.0.0.1:8010/admin-panel/")
