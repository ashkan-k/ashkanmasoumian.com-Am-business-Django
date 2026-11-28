import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright  # noqa: E402

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    resp = page.goto(BASE + "/accounts/login/", wait_until="networkidle")
    print("status", resp.status, "url", page.url)
    print("title", page.title())
    print("inputs", page.eval_on_selector_all("input", "els => els.map(e => e.name)"))
    print("html head:", page.content()[:300].replace("\n", " "))
    browser.close()
