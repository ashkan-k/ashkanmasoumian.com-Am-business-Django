"""Targeted evidence shots for the reports."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "deliverables", "screens")

JOBS = [
    ("en", "/contact/", "#general-contact", "ev-general-form.png"),
    ("en", "/contact/", "#build-request", "ev-build-form.png"),
    ("en", "/solutions/", "#solution-launch", "ev-solution-numbering.png"),
    ("en", "/", "#work-preview", "ev-work-preview.png"),
    ("en", "/", None, "ev-menu.png", "hover"),
    ("ar", "/", "#why", "ev-arabic-why.png"),
    ("fa", "/", "#who-we-work-with", "ev-persian-cards.png"),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    for lang in ("en", "fa", "ar"):
        ctx = browser.new_context(viewport={"width": 1440, "height": 950})
        ctx.add_cookies([{"name": "django_language", "value": lang,
                          "domain": "127.0.0.1", "path": "/"}])
        page = ctx.new_page()
        for job in JOBS:
            if job[0] != lang:
                continue
            _, path, anchor, name = job[:4]
            page.goto(BASE + path, wait_until="networkidle")
            page.wait_for_timeout(500)
            if anchor:
                page.evaluate("(s) => document.querySelector(s).scrollIntoView({block:'start'})", anchor)
                page.wait_for_timeout(900)
            else:
                page.evaluate("window.scrollTo(0,0)")
                page.hover("#amMainNav a[href='/services/']")
                page.wait_for_timeout(700)
            page.screenshot(path=os.path.join(OUT, name))
            print("shot", name)
        ctx.close()
    browser.close()
