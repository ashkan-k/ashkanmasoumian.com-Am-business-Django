"""Audit the running site against the client review list.

Captures full-page screenshots (desktop + mobile) for every page in every
language and dumps the structure we need for a line-by-line comparison:
navigation labels, section eyebrows/headings, footer links, tel: hrefs and
every form control's required flag.

Usage:  python _work/audit/capture.py [base_url] [out_dir]
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8011"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join("_work", "audit", "shots")
LANGS = ["en", "fa", "ar"]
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

os.makedirs(OUT, exist_ok=True)
report = {}

JS = r"""
() => {
  const txt = (el) => (el ? el.innerText.replace(/\s+/g, ' ').trim() : null);
  const navList = Array.from(document.querySelectorAll('#amMainNav > li'));
  const nav = navList.map(li => {
    const a = li.querySelector(':scope > a');
    const kids = Array.from(li.querySelectorAll(':scope > ul > li > a'))
      .map(x => ({text: txt(x), href: x.getAttribute('href')}));
    return {text: txt(a), href: a ? a.getAttribute('href') : null, children: kids};
  });
  const secs = Array.from(document.querySelectorAll('section')).map(s => ({
    id: s.id || null,
    eyebrow: txt(s.querySelector('.am-eyebrow, .am-hero__eyebrow')),
    h1: txt(s.querySelector('h1')),
    h2: txt(s.querySelector('h2')),
    h3: txt(s.querySelector('h3')),
  }));
  const footLinks = Array.from(document.querySelectorAll('.am-footer-links a'))
    .map(a => ({text: txt(a), href: a.getAttribute('href')}));
  const social = Array.from(document.querySelectorAll('.am-footer-social a'))
    .map(a => ({href: a.getAttribute('href'), label: a.getAttribute('aria-label')}));
  const tels = Array.from(document.querySelectorAll('a[href^="tel:"]'))
    .map(a => a.getAttribute('href'));
  const inputs = Array.from(document.querySelectorAll('form input, form select, form textarea'))
    .filter(el => el.type !== 'hidden')
    .map(el => ({
      name: el.name, type: el.type, required: el.required,
      label: txt(el.closest('.am-field')?.querySelector('label, .am-label')),
      options: el.tagName === 'SELECT' ? Array.from(el.options).map(o => o.text.trim()).slice(0, 6) : null,
    }));
  const copy = txt(document.querySelector('.am-footer-copy'));
  return {title: document.title, nav, secs, footLinks, social, tels, inputs, copyright: copy,
          dir: document.documentElement.dir, lang: document.documentElement.lang};
}
"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for lang in LANGS:
            ctx = browser.new_context(
                viewport={"width": 1440, "height": 1000},
                locale="en-US",
                device_scale_factor=1,
            )
            ctx.add_cookies([{
                "name": "django_language", "value": lang,
                "domain": "127.0.0.1", "path": "/",
            }])
            page = ctx.new_page()
            for slug, path in PAGES:
                url = BASE + path
                page.goto(url, wait_until="networkidle", timeout=60000)
                page.wait_for_timeout(800)
                page.screenshot(path=os.path.join(OUT, f"{lang}-{slug}.png"), full_page=True)
                data = page.evaluate(JS)
                data["url"] = url
                report[f"{lang}:{slug}"] = data
            ctx.close()

        # One mobile pass (iPhone-ish) to check the mobile-only issues.
        for lang in LANGS:
            ctx = browser.new_context(
                viewport={"width": 390, "height": 844}, is_mobile=True,
                has_touch=True, device_scale_factor=1, locale="en-US",
            )
            ctx.add_cookies([{
                "name": "django_language", "value": lang,
                "domain": "127.0.0.1", "path": "/",
            }])
            page = ctx.new_page()
            for slug, path in PAGES[:6]:
                page.goto(BASE + path, wait_until="networkidle", timeout=60000)
                page.wait_for_timeout(900)
                page.screenshot(path=os.path.join(OUT, f"m-{lang}-{slug}.png"), full_page=True)
            ctx.close()
        browser.close()

    with open(os.path.join(OUT, "structure.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print("captured", len(report), "pages")


if __name__ == "__main__":
    main()
