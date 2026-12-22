"""Mobile screenshots: a 390px viewport without is_mobile (keeps layout exact)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from harness import BASE, sync_playwright  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
SHOTS = os.path.join(ROOT, "deliverables", "screens")

PAGES = [("home", "/"), ("about", "/about/"), ("services", "/services/"),
         ("solutions", "/solutions/"), ("work", "/work/"), ("contact", "/contact/")]
UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")

with sync_playwright() as p:
    browser = p.chromium.launch()
    for lang in ("en", "fa", "ar"):
        ctx = browser.new_context(viewport={"width": 390, "height": 844},
                                  user_agent=UA, has_touch=True, device_scale_factor=1)
        ctx.add_cookies([{"name": "django_language", "value": lang,
                          "domain": "127.0.0.1", "path": "/"}])
        page = ctx.new_page()
        for slug, path in PAGES:
            page.goto(BASE + path, wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(700)
            target = os.path.join(SHOTS, f"m-{lang}-{slug}.png")
            page.screenshot(path=target, full_page=True)
            from PIL import Image
            print(lang, slug, Image.open(target).size)
        ctx.close()
    browser.close()
