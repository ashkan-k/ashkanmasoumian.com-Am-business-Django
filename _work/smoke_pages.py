"""Smoke: every page, every language, through the Django test client."""
import os
import sys

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402

PAGES = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
         "/page/privacy/", "/page/terms/"]

client = Client()
fail = 0
for lang in ("en", "fa", "ar"):
    client.cookies["django_language"] = lang
    for path in PAGES:
        resp = client.get(path)
        flag = "ok " if resp.status_code == 200 else "FAIL"
        if resp.status_code != 200:
            fail += 1
        print(f"{flag} {lang} {path} {resp.status_code} {len(resp.content)}b")
print("failures:", fail)
