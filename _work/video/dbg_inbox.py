import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright, login  # noqa: E402

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    print("login:", login(page))
    page.goto(BASE + "/admin-panel/inquiries/", wait_until="networkidle")
    print("url:", page.url)
    print("rows:", len(page.query_selector_all("tbody tr")))
    print("links:", page.eval_on_selector_all(
        "a", "els => els.map(e => e.getAttribute('href')).filter(h => h && h.includes('inquiries'))"))
    print(page.content()[:1200].replace("\n", " ")[:600])
    browser.close()
