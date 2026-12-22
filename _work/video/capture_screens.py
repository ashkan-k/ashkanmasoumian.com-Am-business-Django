"""Capture the screenshots the reports link to, and measure the mobile gap."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from harness import BASE, sync_playwright  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
SHOTS = os.path.join(ROOT, "deliverables", "screens")
os.makedirs(SHOTS, exist_ok=True)

PAGES = [
    ("home", "/"),
    ("about", "/about/"),
    ("services", "/services/"),
    ("solutions", "/solutions/"),
    ("work", "/work/"),
    ("contact", "/contact/"),
    ("privacy", "/page/privacy/"),
    ("terms", "/page/terms/"),
]
LANGS = ("en", "fa", "ar")

GAP_JS = """
() => {
  const hero = document.querySelector('.am-hero');
  const next = hero && hero.nextElementSibling;
  const hb = hero.getBoundingClientRect();
  const nb = next ? next.getBoundingClientRect() : null;
  const lastChild = hero.querySelector('.am-hero__inner');
  const lb = lastChild ? lastChild.getBoundingClientRect() : null;
  return {
    viewport: window.innerHeight,
    heroHeight: Math.round(hb.height),
    contentHeight: lb ? Math.round(lb.height) : null,
    emptyBelowContent: lb ? Math.round(hb.bottom - lb.bottom) : null,
    heroMinHeight: getComputedStyle(hero).minHeight,
  };
}
"""


def main():
    report = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()

        for lang in LANGS:
            ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
            ctx.add_cookies([{"name": "django_language", "value": lang,
                              "domain": "127.0.0.1", "path": "/"}])
            page = ctx.new_page()
            for slug, path in PAGES:
                page.goto(BASE + path, wait_until="networkidle", timeout=60000)
                page.wait_for_timeout(700)
                page.screenshot(path=os.path.join(SHOTS, f"{lang}-{slug}.png"), full_page=True)
            ctx.close()

        for lang in LANGS:
            ctx = browser.new_context(
                viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
                device_scale_factor=1,
            )
            ctx.add_cookies([{"name": "django_language", "value": lang,
                              "domain": "127.0.0.1", "path": "/"}])
            page = ctx.new_page()
            for slug, path in PAGES[:6]:
                page.goto(BASE + path, wait_until="networkidle", timeout=60000)
                page.wait_for_timeout(700)
                page.screenshot(path=os.path.join(SHOTS, f"m-{lang}-{slug}.png"), full_page=True)
            page.goto(BASE + "/", wait_until="networkidle")
            page.wait_for_timeout(600)
            report[lang] = page.evaluate(GAP_JS)
            ctx.close()

        browser.close()

    print(json.dumps(report, indent=1))
    with open(os.path.join(SHOTS, "mobile-gap.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
