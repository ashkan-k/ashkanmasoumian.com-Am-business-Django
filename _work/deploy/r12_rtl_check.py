"""Confirm the live FA/AR pages show translated founder copy, not English."""

import http.cookiejar
import re
import ssl
import urllib.request

BASE = "https://am-business-demo.ashkanmasoumian.com"


def page(lang, path):
    jar = http.cookiejar.CookieJar()
    jar.set_cookie(http.cookiejar.Cookie(
        0, "django_language", lang, None, False,
        "am-business-demo.ashkanmasoumian.com", False, False,
        "/", True, False, None, False, None, None, {}))
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()),
    )
    with opener.open(BASE + path, timeout=45) as resp:
        return resp.read().decode("utf-8", "replace")


for lang in ("fa", "ar"):
    html = page(lang, "/about/")
    bio = re.search(r'am-leader__bio">([^<]+)', html)
    name = re.search(r'am-leader__name">([^<]+)', html)
    rtl = 'dir="rtl"' in html
    print(lang, "rtl:", rtl, "| name:", name.group(1).strip() if name else None)
    print("   bio:", (bio.group(1).strip()[:90] if bio else "MISSING"))
    print("   english leak:", "Leads the strategic direction" in html)
