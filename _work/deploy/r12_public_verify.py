"""Verify the public demo site carries every Rev 1.2 English correction."""

import http.cookiejar
import re
import ssl
import sys
import urllib.request

BASE = "https://am-business-demo.ashkanmasoumian.com"
PAGES = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
         "/page/privacy/", "/page/terms/"]
ASSETS = ["/static/frontend/css/theme.css", "/static/frontend/css/style.css"]

OLD_HEXES = ["#281333", "#c5a367", "#530e69", "#e2a83e", "#8b2fa8", "#3a0a4a"]
RESULTS = []


def opener(lang=None):
    jar = http.cookiejar.CookieJar()
    if lang:
        jar.set_cookie(http.cookiejar.Cookie(
            0, "django_language", lang, None, False,
            "am-business-demo.ashkanmasoumian.com", False, False,
            "/", True, False, None, False, None, None, {}))
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()),
    )


def fetch(open_, path):
    with open_.open(BASE + path, timeout=45) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")


def check(name, ok, detail=""):
    RESULTS.append((name, "PASS" if ok else "FAIL", detail))


en = opener("en")
fa = opener("fa")
ar = opener("ar")

pages = {}
for lang, o in (("en", en), ("fa", fa), ("ar", ar)):
    for path in PAGES:
        status, body = fetch(o, path)
        pages[(lang, path)] = body
        check(f"{lang} {path} 200", status == 200, str(status))

for path in ASSETS:
    status, body = fetch(en, path)
    check(f"asset {path} 200", status == 200, str(status))
    for hexv in OLD_HEXES:
        check(f"{path} free of {hexv}", hexv not in body.lower())

home = pages[("en", "/")]
about = pages[("en", "/about/")]
work = pages[("en", "/work/")]
contact = pages[("en", "/contact/")]

for lang in ("en", "fa", "ar"):
    for path in PAGES:
        body = pages[(lang, path)]
        check(f"{lang} {path} no instagram", "instagram.com/ambusinessintl" not in body)
        check(f"{lang} {path} no old company linkedin",
              "linkedin.com/company/ambusinessintl" not in body)
        check(f"{lang} {path} no hypothetical wording", "فرضی" not in body)

steps = re.findall(r"am-step__title\">([^<]+)", home)
check("home steps are the four approved ones", steps == [
    "Understand &amp; Diagnose", "Strategize &amp; Define",
    "Create, Build &amp; Activate", "Measure, Improve &amp; Grow",
], str(steps))
check("home no research/execution step titles",
      "Execution &amp; Management" not in home and "Research &amp; Discovery" not in home)

check("footer linkedin showcase", "linkedin.com/showcase/ambusinessintl" in home)
check("footer whatsapp", "wa.me/96894749749" in home)
check("contact linkedin showcase", "linkedin.com/showcase/ambusinessintl" in contact)
check("contact whatsapp", "wa.me/96894749749" in contact)
check("contact details", "info@ambusinessintl.com" in home and "+968 94 749 749" in home)
check("location copy", "Muscat, Sultanate of Oman" in home)

check("about shows founder", "Dr. Ashkan Masoumian" in about)
check("about founder title", "Founder &amp; CEO" in about)
check("about approved bio",
      "Leads the strategic direction, growth, major client relationships" in about)
check("about no legacy bio", "corporate growth" not in about)
check("about no legacy roles",
      "Creative Director" not in about and "Media Production Director" not in about)
check("about exactly one founder card", about.count("am-leader__name") == 1,
      str(about.count("am-leader__name")))

check("work preview hidden with no projects", 'id="work-preview"' not in home)
check("work page has no coming-soon tile", "published here" not in work)
check("work page confidentiality copy",
      "cannot be published" in home or "confidentiality" in work)

status, css = fetch(en, "/static/frontend/css/theme.css")
for hexv in ("#400a56", "#ebcd6a", "#b4751b"):
    check(f"theme.css defines {hexv}", hexv in css.lower())

status, sitemap = fetch(en, "/sitemap.xml")
check("sitemap lists about", "/about/" in sitemap)
status, robots = fetch(en, "/robots.txt")
check("robots.txt served", status == 200 and len(robots) > 0)
status, _ = fetch(en, "/admin-panel/")
check("dashboard reachable (login redirect)", status in (200, 302), str(status))

failed = [r for r in RESULTS if r[1] == "FAIL"]
print(f"checks: {len(RESULTS)}  failures: {len(failed)}")
for name, state, detail in RESULTS:
    if state == "FAIL":
        print("FAIL", name, detail)
print("ALL PASS" if not failed else "FAILURES PRESENT")
sys.exit(1 if failed else 0)
