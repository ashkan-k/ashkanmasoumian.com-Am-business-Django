import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright  # noqa: E402

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(BASE + "/contact/#general-contact", wait_until="networkidle")
    print("ids:", page.eval_on_selector_all(
        "#general-contact input, #general-contact select, #general-contact textarea",
        "els => els.map(e => [e.name, e.id, e.type])"))
    page.fill("#id_name", "Layla Nasser")
    page.fill("#id_email", "layla@example.com")
    page.fill("#id_message", "Partnership discussion.")
    page.check("#id_consent")
    page.click("#general-contact button[type='submit']")
    page.wait_for_load_state("networkidle")
    print("url:", page.url)
    print("errors:", page.eval_on_selector_all(
        ".am-errorlist li, .fe-toast-message", "els => els.map(e => e.textContent.trim())"))
    browser.close()
