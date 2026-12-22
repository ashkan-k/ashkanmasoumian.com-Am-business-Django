"""Find large visually-empty blocks on the home page (mobile + desktop)."""
import json
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8011"

JS = r"""
() => {
  const out = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    const abs = r.height;
    if (abs < 220) return;
    if (r.width < 200) return;
    const own = (el.innerText || '').trim();
    const style = getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden') return;
    if (own.length > 0) return;
    // count media children
    const imgs = el.querySelectorAll('img, video, svg').length;
    out.push({tag: el.tagName, cls: el.className && el.className.toString().slice(0, 90),
              h: Math.round(abs), w: Math.round(r.width), top: Math.round(r.top + window.scrollY),
              imgs, bg: style.backgroundImage.slice(0, 60), color: style.backgroundColor});
  });
  return out.slice(0, 40);
}
"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for label, vp, mobile in (("mobile", {"width": 390, "height": 844}, True),
                              ("desktop", {"width": 1440, "height": 1000}, False)):
        ctx = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile)
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="networkidle")
        page.wait_for_timeout(1200)
        print("==", label)
        for row in page.evaluate(JS):
            print(json.dumps(row, ensure_ascii=False))
        ctx.close()
    b.close()
