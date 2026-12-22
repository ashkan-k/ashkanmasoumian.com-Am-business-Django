"""Exercise real contact-form states against the local server."""
import http.cookiejar
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
import django
django.setup()
from core.models import InquirySubmission

BASE = "http://127.0.0.1:8000"
stamp = str(int(time.time()))
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def get(path, referer=None, lang_cookie=None):
    headers = {"User-Agent": "AM-scenario-forms/1.2"}
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(BASE + path, headers=headers)
    with opener.open(req, timeout=20) as resp:
        return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")


def csrf():
    for cookie in cj:
        if cookie.name == "csrftoken":
            return cookie.value
    return ""


def post(path, data, referer):
    payload = urllib.parse.urlencode(data, doseq=True).encode()
    req = urllib.request.Request(
        BASE + path, data=payload,
        headers={
            "User-Agent": "AM-scenario-forms/1.2",
            "Referer": referer,
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    try:
        with opener.open(req, timeout=20) as resp:
            return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, path, exc.read().decode("utf-8", "replace")


def ref_from(html):
    match = re.search(r"AM-[A-Z0-9]+", html)
    return match.group(0) if match else ""


results = []

# 1. English project discussion from Solutions, with UTM + CTA.
get("/solutions/?utm_source=google&utm_medium=cpc&utm_campaign=scenario_launch&lang=en")
status, url, html = get(
    "/contact/?cta=solutions-launch&solution=launch&lang=en",
    referer=BASE + "/solutions/",
)
results.append(("landing EN hidden fields",
                status == 200
                and 'value="solutions-launch"' in html
                and 'value="launch"' in html
                and 'value="/solutions/"' in html))
email1 = f"scenario.en.{stamp}@example.com"
status, url, html = post("/contact/submit/project-discussion/", {
    "csrfmiddlewaretoken": csrf(),
    "project-name": "Scenario EN",
    "project-company": "Scenario Co",
    "project-email": email1,
    "project-country_code": "+968",
    "project-phone": "94111001",
    "project-country": "Oman",
    "project-goal": "Need a launch plan.",
    "project-needs": "new_business",
    "project-consent": "on",
    "project-website_url": "",
    "project-cta_id": "solutions-launch",
    "project-selected_solution": "launch",
    "project-source_page": "/solutions/",
}, referer=BASE + "/contact/?cta=solutions-launch&solution=launch")
row = InquirySubmission.objects.filter(email=email1).first()
results.append(("EN project stored", bool(row) and row.source_page == "/solutions/"
                and row.cta_id == "solutions-launch" and row.selected_solution == "launch"
                and row.language == "en" and row.utm_source == "google"
                and row.utm_campaign == "scenario_launch"))
results.append(("EN project success ref", "AM-" in html or (row and row.submission_id in html)))

# 2. Duplicate retry of the same English project.
before = InquirySubmission.objects.filter(email=email1).count()
status, url, html = post("/contact/submit/project-discussion/", {
    "csrfmiddlewaretoken": csrf(),
    "project-name": "Scenario EN",
    "project-company": "Scenario Co",
    "project-email": email1,
    "project-country_code": "+968",
    "project-phone": "94111001",
    "project-country": "Oman",
    "project-goal": "Need a launch plan.",
    "project-needs": "new_business",
    "project-consent": "on",
    "project-website_url": "",
}, referer=BASE + "/contact/")
after = InquirySubmission.objects.filter(email=email1).count()
results.append(("duplicate EN project reused", before == 1 and after == 1))

# 3. Persian general contact.
get("/contact/?lang=fa")
email_fa = f"scenario.fa.{stamp}@example.com"
status, url, html = post("/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(),
    "general-name": "سناریو فارسی",
    "general-email": email_fa,
    "general-message": "نیاز به گفتگو دارم.",
    "general-consent": "on",
    "general-website_url": "",
    "general-source_page": "/contact/submit/general-contact/",
}, referer=BASE + "/contact/?lang=fa")
row = InquirySubmission.objects.filter(email=email_fa).first()
results.append(("FA general stored", bool(row) and row.language == "fa"
                and row.source_page != "/contact/submit/general-contact/"
                and row.form_type == "general_contact"))
results.append(("FA success page", status in (200, 302) or "AM-" in html))

# 4. Arabic build request with AI video.
get("/contact/?lang=ar")
email_ar = f"scenario.ar.{stamp}@example.com"
status, url, html = post("/contact/submit/build-request/", {
    "csrfmiddlewaretoken": csrf(),
    "build-engagement": "one_time",
    "build-divisions": ["creative"],
    "build-services": ["ai_video"],
    "build-scope": "فيديو واحد",
    "build-name": "سيناريو عربي",
    "build-company": "شركة",
    "build-email": email_ar,
    "build-country_code": "+968",
    "build-phone": "94222002",
    "build-country": "Oman",
    "build-consent": "on",
    "build-website_url": "",
}, referer=BASE + "/contact/?lang=ar")
row = InquirySubmission.objects.filter(email=email_ar).first()
results.append(("AR build stored", bool(row) and row.language == "ar"
                and "ai_video" in (row.services or "")
                and row.form_type == "build_request"))

# 5. Invalid general contact.
status, url, html = post("/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(),
    "general-name": "",
    "general-email": "bad",
    "general-message": "",
    "general-consent": "",
    "general-website_url": "",
}, referer=BASE + "/contact/?lang=en")
results.append(("invalid general rejected", status == 400 and InquirySubmission.objects.filter(email="bad").count() == 0))

# 6. Missing consent.
email_nc = f"scenario.noconsent.{stamp}@example.com"
status, url, html = post("/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(),
    "general-name": "No Consent",
    "general-email": email_nc,
    "general-message": "Hello",
    "general-website_url": "",
}, referer=BASE + "/contact/")
results.append(("missing consent rejected", InquirySubmission.objects.filter(email=email_nc).count() == 0))

# 7. Honeypot.
email_hp = f"scenario.bot.{stamp}@example.com"
status, url, html = post("/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(),
    "general-name": "Bot",
    "general-email": email_hp,
    "general-message": "spam",
    "general-consent": "on",
    "general-website_url": "http://spam.example",
}, referer=BASE + "/contact/")
results.append(("honeypot ignored", InquirySubmission.objects.filter(email=email_hp).count() == 0))

# 8. Direct contact landing without referer still stores a public source.
get("/contact/?lang=en")
email_direct = f"scenario.direct.{stamp}@example.com"
status, url, html = post("/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(),
    "general-name": "Direct",
    "general-email": email_direct,
    "general-message": "Direct visit",
    "general-consent": "on",
    "general-website_url": "",
    "general-source_page": "",
}, referer=BASE + "/contact/?lang=en")
row = InquirySubmission.objects.filter(email=email_direct).first()
results.append(("direct source is public path", bool(row) and row.source_page in ("/contact/", "/")))

print("SCENARIO FORM RESULTS")
failed = 0
for name, ok in results:
    print(("PASS" if ok else "FAIL"), name)
    failed += 0 if ok else 1
print("failed", failed)
for email in (email1, email_fa, email_ar, email_direct):
    row = InquirySubmission.objects.filter(email=email).first()
    if row:
        print(row.submission_id, row.form_type, row.language, row.source_page, row.cta_id,
              row.selected_solution, row.utm_source, row.utm_campaign, row.services)
if failed:
    sys.exit(1)
