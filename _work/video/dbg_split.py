import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright  # noqa: E402

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    page = ctx.new_page()
    page.goto(BASE + "/", wait_until="networkidle")
    print(page.evaluate("""() => {
        const els = [...document.querySelectorAll('.am-split__media')];
        return els.map(el => ({
            cls: el.className,
            display: getComputedStyle(el).display,
            h: Math.round(el.getBoundingClientRect().height),
            section: el.closest('section')?.id
        }));
    }"""))
    print("empty count:", page.evaluate("document.querySelectorAll('.am-split__media--empty').length"))
    browser.close()
