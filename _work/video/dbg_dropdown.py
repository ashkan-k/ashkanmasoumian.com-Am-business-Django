import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import BASE, sync_playwright  # noqa: E402

with sync_playwright() as p:
    browser = p.chromium.launch()
    for lang in ("en", "fa"):
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_cookies([{"name": "django_language", "value": lang,
                          "domain": "127.0.0.1", "path": "/"}])
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="networkidle")
        page.hover("#amMainNav a[href='/services/']")
        page.wait_for_timeout(600)
        style = page.evaluate("""() => {
            const ul = document.querySelector('#amMainNav ul.dropdown');
            const a = ul.querySelector('a');
            const cs = getComputedStyle(ul);
            const cs2 = getComputedStyle(a);
            return {bg: cs.backgroundColor, border: cs.borderColor, color: cs2.color,
                    ulClass: ul.className, matches: ul.matches('.site-menu .dropdown')};
        }""")
        print(lang, style)
        page.screenshot(path=os.path.join(HERE, f"dbg-dropdown-{lang}.png"), clip={"x": 0, "y": 0, "width": 1440, "height": 420})
        ctx.close()
    browser.close()
