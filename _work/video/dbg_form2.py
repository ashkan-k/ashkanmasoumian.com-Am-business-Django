import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright  # noqa: E402

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.on("request", lambda r: print("REQ", r.method, r.url) if r.method == "POST" else None)
    page.goto(BASE + "/contact/#general-contact", wait_until="networkidle")
    page.fill("#id_name", "Layla Nasser")
    page.fill("#id_email", "layla@example.com")
    page.fill("#id_message", "Partnership discussion.")
    page.check("#id_consent")
    print("checked:", page.is_checked("#id_consent"))
    with page.expect_navigation():
        page.click("#general-contact button[type='submit']")
    print("errors on fields:", page.eval_on_selector_all(
        "#general-contact .am-field.has-error",
        "els => els.map(e => e.querySelector('label, .am-label')?.textContent.trim())"))
    print("values kept:", page.eval_on_selector_all(
        "#general-contact input[name='name'], #general-contact input[name='email']",
        "els => els.map(e => e.value)"))
    browser.close()
