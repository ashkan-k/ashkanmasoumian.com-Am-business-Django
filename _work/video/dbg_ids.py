import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright  # noqa: E402

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(BASE + "/contact/", wait_until="networkidle")
    for section in ("#project-discussion", "#build-request", "#general-contact"):
        print(section, page.eval_on_selector_all(
            section + " input, " + section + " select, " + section + " textarea",
            "els => els.map(e => e.name + ' -> ' + e.id)"))
    browser.close()
