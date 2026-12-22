"""Screenshots of the new dashboard screens (for the report and the QA doc)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright, login  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "deliverables", "screens")

JOBS = [
    ("/admin-panel/seo/", "admin-seo.png"),
    ("/admin-panel/content/legal/", "admin-legal.png"),
    ("/admin-panel/settings/", "admin-settings.png"),
    ("/admin-panel/content/leadership/", "admin-leadership.png"),
    ("/admin-panel/content/work/", "admin-work.png"),
    ("/admin-panel/content/industries/", "admin-industries.png"),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 950})
    page = ctx.new_page()
    assert login(page), "login failed"
    for path, name in JOBS:
        page.goto(BASE + path, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(700)
        page.screenshot(path=os.path.join(OUT, name), full_page=True)
        print("shot", name)
    ctx.close()
    browser.close()
