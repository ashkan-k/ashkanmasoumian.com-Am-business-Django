"""Post-deploy live checks for the Rev 1.2 demo."""
import http.cookiejar
import json
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://am-business-demo.ashkanmasoumian.com"
CTX = ssl.create_default_context()
STAMP = str(int(time.time()))
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, detail)


def opener(lang=None):
    jar = http.cookiejar.CookieJar()
    if lang:
        jar.set_cookie(http.cookiejar.Cookie(
            0, "django_language", lang, None, False,
            "am-business-demo.ashkanmasoumian.com", False, False,
            "/", True, False, None, False, None, None, {}))
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=CTX),
    ), jar


def fetch(op, path, referer=None):
    headers = {"User-Agent": "AM-live-retest/1.2"}
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(BASE + path, headers=headers)
    with op.open(req, timeout=45) as resp:
        return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace"), dict(resp.headers)


def csrf(jar):
    for cookie in jar:
        if cookie.name == "csrftoken":
            return cookie.value
    return ""


def post(op, path, data, referer):
    payload = urllib.parse.urlencode(data, doseq=True).encode()
    req = urllib.request.Request(
        BASE + path, data=payload,
        headers={
            "User-Agent": "AM-live-retest/1.2",
            "Referer": referer,
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    try:
        with op.open(req, timeout=45) as resp:
            return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, path, exc.read().decode("utf-8", "replace")


def api(method, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path, data=data, method=method,
        headers={"User-Agent": "AM-live-retest/1.2", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=45) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")[:180]
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:180]


def html_lang(body):
    match = re.search(r'<html[^>]*lang="([^"]+)"', body)
    return match.group(1) if match else ""


en, en_jar = opener("en")
fa, _ = opener("fa")
ar, _ = opener("ar")

for lang, op in (("en", en), ("fa", fa), ("ar", ar)):
    for path in ("/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
                 "/page/privacy/", "/page/terms/"):
        status, url, body, headers = fetch(op, path)
        check(f"{lang} {path} 200", status == 200, str(status))
        if path == "/":
            check(f"{lang} home lang attr", html_lang(body) == lang, html_lang(body))

status, url, home, headers = fetch(en, "/")
status, url, robots, _ = fetch(en, "/robots.txt")
status, url, contact, _ = fetch(en, "/contact/")
status, url, services, _ = fetch(en, "/services/")
status, url, solutions, _ = fetch(en, "/solutions/")
status, url, work, _ = fetch(en, "/work/")
status, url, about, _ = fetch(en, "/about/")
status, url, ar_solutions, _ = fetch(ar, "/solutions/?lang=ar")
status, url, ar_home, _ = fetch(ar, "/?lang=ar")

check("home noindex", "noindex" in home)
check("home not index follow", "index, follow" not in home)
check("robots noindex demo", "Disallow: /" in robots or "noindex" in robots.lower(), robots.replace("\n", " | "))
check("hreflang uses ?lang=", 'hreflang="fa"' in home and "?lang=fa" in home)
check("old set-language hreflang gone", "/set-language/fa" not in home)
check("approved how we work", "Understand &amp; Diagnose" in home and "Strategize &amp; Define" in home)
check("linkedin showcase", "linkedin.com/showcase/ambusinessintl" in home)
check("whatsapp", "wa.me/96894749749" in home)
check("no instagram", "instagram.com" not in home)
check("contact no verified labels", "Verified Company Email" not in contact and "Verified Phone" not in contact)
check("contact C-13 Email label", ">Email<" in contact or "Email" in contact)
check("services AI video", "AI-Powered Video Production" in services)
check("services GTM", "Go-to-Market Execution" in services)
check("services hybrid", "hybrid model" in services.lower() or "Hybrid" in services)
check("services no marketing note", "Note for Marketing" not in services)
check("solutions launch CTA context", "solution=launch" in solutions and "cta=" in solutions)
check("work confidentiality", "confidential" in work.lower() or "cannot be published" in work.lower())
check("about founder bio", "Leads the strategic direction, growth, major client relationships" in about)
check("AR solutions no translation placeholder", "هذه الصفحة قيد الترجمة" not in ar_solutions)
check("AR solutions leftover services tagline gone", "الاستراتيجية والاستشارات" not in ar_solutions)
check("AR launch signs approved", "تبدأ عملاً جديداً" in ar_solutions or "تبدأ عملاً جديداً" in ar_home)

status, url, switched, headers = fetch(en, "/about/?lang=fa")
check("?lang=fa switches about", html_lang(switched) == "fa" and "/about/" in url, html_lang(switched) + " " + url)

# Forms
op, jar = opener("en")
fetch(op, "/solutions/?utm_source=google&utm_medium=cpc&utm_campaign=live_launch&lang=en")
status, url, landing, _ = fetch(op, "/contact/?cta=solutions-launch&solution=launch&lang=en",
                                referer=BASE + "/solutions/")
check("contact landing keeps CTA",
      'value="solutions-launch"' in landing and 'value="launch"' in landing)

email_en = f"live.en.{STAMP}@example.com"
status, url, body = post(op, "/contact/submit/project-discussion/", {
    "csrfmiddlewaretoken": csrf(jar),
    "project-name": "Live EN",
    "project-company": "Live Co",
    "project-email": email_en,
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
check("EN project submit accepted", status in (200, 302) and ("AM-" in body or "thank" in body.lower() or status == 200),
      f"{status} {url}")

status, url, body = post(op, "/contact/submit/project-discussion/", {
    "csrfmiddlewaretoken": csrf(jar),
    "project-name": "Live EN",
    "project-company": "Live Co",
    "project-email": email_en,
    "project-country_code": "+968",
    "project-phone": "94111001",
    "project-country": "Oman",
    "project-goal": "Need a launch plan.",
    "project-needs": "new_business",
    "project-consent": "on",
    "project-website_url": "",
}, referer=BASE + "/contact/")
check("EN duplicate retry accepted", status in (200, 302, 400), str(status))

op_fa, jar_fa = opener("fa")
fetch(op_fa, "/contact/?lang=fa")
email_fa = f"live.fa.{STAMP}@example.com"
status, url, body = post(op_fa, "/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(jar_fa),
    "general-name": "سناریو فارسی",
    "general-email": email_fa,
    "general-message": "نیاز به گفتگو دارم.",
    "general-consent": "on",
    "general-website_url": "",
    "general-source_page": "/contact/submit/general-contact/",
}, referer=BASE + "/contact/?lang=fa")
check("FA general submit accepted", status in (200, 302), f"{status} {url}")

op_ar, jar_ar = opener("ar")
fetch(op_ar, "/contact/?lang=ar")
email_ar = f"live.ar.{STAMP}@example.com"
status, url, body = post(op_ar, "/contact/submit/build-request/", {
    "csrfmiddlewaretoken": csrf(jar_ar),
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
check("AR build submit accepted", status in (200, 302), f"{status} {url}")

op_en2, jar_en2 = opener("en")
fetch(op_en2, "/contact/?lang=en")
status, url, body = post(op_en2, "/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(jar_en2),
    "general-name": "",
    "general-email": "bad",
    "general-message": "",
    "general-consent": "",
    "general-website_url": "",
}, referer=BASE + "/contact/?lang=en")
check("invalid general rejected", status == 400, str(status))

email_nc = f"live.noconsent.{STAMP}@example.com"
status, url, body = post(op_en2, "/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(jar_en2),
    "general-name": "No Consent",
    "general-email": email_nc,
    "general-message": "Hello",
    "general-website_url": "",
}, referer=BASE + "/contact/")
check("missing consent rejected", status == 400, str(status))

email_hp = f"live.bot.{STAMP}@example.com"
status, url, body = post(op_en2, "/contact/submit/general-contact/", {
    "csrfmiddlewaretoken": csrf(jar_en2),
    "general-name": "Bot",
    "general-email": email_hp,
    "general-message": "spam",
    "general-consent": "on",
    "general-website_url": "http://spam.example",
}, referer=BASE + "/contact/")
check("honeypot appears accepted", status in (200, 302), str(status))

# API
for path in ("/api/v1/navigation/", "/api/v1/services/", "/api/v1/solutions/",
             "/api/v1/social-links/"):
    get_status, _ = api("GET", path)
    post_status, post_body = api("POST", path, {})
    check(f"{path} GET public", get_status == 200, str(get_status))
    check(f"{path} POST rejected", post_status in (401, 403), f"{post_status} {post_body}")

inq_get, inq_body = api("GET", "/api/v1/inquiry-submissions/")
check("inquiry API closed to anonymous", inq_get in (401, 403), f"{inq_get} {inq_body}")

print("PROBE_EMAILS", email_en, email_fa, email_ar, email_nc, email_hp)
failed = [item for item in RESULTS if not item[1]]
print(f"checks: {len(RESULTS)}  failures: {len(failed)}")
for name, ok, detail in failed:
    print("FAIL", name, detail)
