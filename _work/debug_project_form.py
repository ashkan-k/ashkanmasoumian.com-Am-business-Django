import http.cookiejar
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
import django
django.setup()
from core.forms import ProjectDiscussionForm
from core.models import InquirySubmission

print("needs choices", ProjectDiscussionForm.base_fields["needs"].choices)
print("existing en", list(InquirySubmission.objects.filter(email__startswith="scenario.en").values_list("email", "submission_id")))

BASE = "http://127.0.0.1:8000"
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-debug"})
    with opener.open(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "replace")

html = get("/contact/?lang=en")
needs = re.findall(r'name="project-needs"[^>]*value="([^"]+)"', html)
print("rendered needs", needs)
token = ""
for c in cj:
    if c.name == "csrftoken":
        token = c.value
print("csrf", bool(token))

payload = {
    "csrfmiddlewaretoken": token,
    "project-name": "Scenario EN Debug",
    "project-company": "Scenario Co",
    "project-email": "scenario.en.debug@example.com",
    "project-country_code": "+968",
    "project-phone": "94111001",
    "project-country": "Oman",
    "project-goal": "Need a launch plan.",
    "project-needs": needs[0] if needs else "growth_sales",
    "project-consent": "on",
    "project-website_url": "",
    "project-cta_id": "solutions-launch",
    "project-selected_solution": "launch",
    "project-source_page": "/solutions/",
}
req = urllib.request.Request(
    BASE + "/contact/submit/project-discussion/",
    data=urllib.parse.urlencode(payload).encode(),
    headers={
        "User-Agent": "AM-debug",
        "Referer": BASE + "/contact/?lang=en",
        "Content-Type": "application/x-www-form-urlencoded",
    },
)
try:
    with opener.open(req, timeout=20) as resp:
        body = resp.read().decode("utf-8", "replace")
        print("status", resp.status, "url", resp.geturl())
except urllib.error.HTTPError as exc:
    body = exc.read().decode("utf-8", "replace")
    print("status", exc.code)
errors = re.findall(r'am-field-error[^>]*>(.*?)<', body)
print("errors", errors[:20])
print("has AM", "AM-" in body)
print("stored", InquirySubmission.objects.filter(email="scenario.en.debug@example.com").exists())
# print a snippet around first error
idx = body.find("error")
print(body[max(0, idx-100):idx+200] if idx >= 0 else body[body.find("project-goal")-50:body.find("project-goal")+200])
