"""Show what the menu actually renders, in one language (or all)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django  # noqa: E402

django.setup()

import lxml.html  # noqa: E402
from django.test import Client  # noqa: E402

langs = sys.argv[1:] or ["en", "fa", "ar"]
for lang in langs:
    client = Client()
    client.cookies["django_language"] = lang
    html = client.get("/").content.decode("utf-8")
    tree = lxml.html.fromstring(html)
    print(f"=== {lang} ===")
    for li in tree.xpath("//ul[@id='amMainNav']/li"):
        if "am-lang-switch" in (li.get("class") or ""):
            continue
        anchors = li.xpath("./a[1]")
        if not anchors:
            continue
        kids = li.xpath("./ul/li/a")
        print(f"  {anchors[0].text_content().strip():<24} {anchors[0].get('href')}")
        for kid in kids:
            print(f"      - {kid.text_content().strip():<40} {kid.get('href')}")
