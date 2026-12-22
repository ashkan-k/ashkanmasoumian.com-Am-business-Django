"""Full-site crawl: every page, every link, every image, in three languages.

This is the "is the whole site healthy?" pass, separate from the two
item-level suites:

    python tests/site_crawl_check.py
    python tests/site_crawl_check.py --json deliverables/reports/site-crawl.json
"""

import argparse
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django  # noqa: E402

django.setup()

import lxml.html  # noqa: E402
from django.test import Client  # noqa: E402

LANGS = ("en", "fa", "ar")
PAGES = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
         "/page/privacy/", "/page/terms/"]
API = ["/api/", "/api/v1/solutions/?format=json", "/api/v1/navigation/?format=json",
       "/api/v1/work-items/?format=json"]

RESULTS = []


def check(item, title, fn):
    try:
        detail = fn() or ""
        RESULTS.append({"item": item, "title": title, "status": "PASS", "detail": detail})
        return True
    except AssertionError as exc:
        RESULTS.append({"item": item, "title": title, "status": "FAIL", "detail": str(exc)})
        return False
    except Exception as exc:  # noqa: BLE001
        RESULTS.append({"item": item, "title": title, "status": "ERROR",
                        "detail": f"{type(exc).__name__}: {exc}"})
        return False


def get(path, lang=None):
    client = Client()
    if lang:
        client.cookies["django_language"] = lang
    return client.get(path)


# ══════════════════════════════════════════════════════════════════════
#  C-01 · every page loads in every language, cleanly
# ══════════════════════════════════════════════════════════════════════

def c01_pages():
    problems = []
    for lang in LANGS:
        for path in PAGES:
            resp = get(path, lang)
            html = resp.content.decode("utf-8")
            if resp.status_code != 200:
                problems.append(f"{lang}{path}={resp.status_code}")
                continue
            for marker in ("TemplateSyntaxError", "Traceback (most recent call last)",
                           "TemplateDoesNotExist", "NoReverseMatch"):
                if marker in html:
                    problems.append(f"{lang}{path}: {marker}")
            if ">{{" in html or "{%" in html:
                problems.append(f"{lang}{path}: unrendered template tag")
    assert not problems, "; ".join(problems)
    return f"{len(PAGES) * len(LANGS)} page responses, no template errors"


# ══════════════════════════════════════════════════════════════════════
#  C-02 · document head: title, description, canonical, hreflang
# ══════════════════════════════════════════════════════════════════════

def c02_head():
    problems = []
    for lang in LANGS:
        for path in PAGES:
            tree = lxml.html.fromstring(get(path, lang).content.decode("utf-8"))
            title = tree.xpath("//title/text()")
            if not title or not title[0].strip():
                problems.append(f"{lang}{path}: no <title>")
            desc = tree.xpath("//meta[@name='description']/@content")
            if not desc or not desc[0].strip():
                problems.append(f"{lang}{path}: no meta description")
            canon = tree.xpath("//link[@rel='canonical']/@href")
            if not canon:
                problems.append(f"{lang}{path}: no canonical")
            if not tree.xpath("//link[@rel='alternate'][@hreflang='fa']"):
                problems.append(f"{lang}{path}: no hreflang")
    assert not problems, "; ".join(problems[:6])
    return "title, description, canonical and hreflang on all 24 pages"


# ══════════════════════════════════════════════════════════════════════
#  C-03 · one h1 per page and a sane heading order
# ══════════════════════════════════════════════════════════════════════

def c03_headings():
    problems = []
    for lang in LANGS:
        for path in PAGES:
            tree = lxml.html.fromstring(get(path, lang).content.decode("utf-8"))
            h1 = tree.xpath("//h1")
            if len(h1) != 1:
                problems.append(f"{lang}{path}: {len(h1)} <h1>")
    assert not problems, "; ".join(problems)
    return "exactly one <h1> on every page"


# ══════════════════════════════════════════════════════════════════════
#  C-04 · every image has alt text
# ══════════════════════════════════════════════════════════════════════

def c04_alt():
    problems = []
    for lang in LANGS:
        for path in PAGES:
            tree = lxml.html.fromstring(get(path, lang).content.decode("utf-8"))
            for img in tree.xpath("//img"):
                alt = img.get("alt")
                src = img.get("src", "")[:60]
                if alt is None or not alt.strip():
                    problems.append(f"{lang}{path}: <img> without alt ({src})")
    assert not problems, "; ".join(problems[:6])
    return "every <img> carries alt text"


# ══════════════════════════════════════════════════════════════════════
#  C-05 · no internal link is broken
# ══════════════════════════════════════════════════════════════════════

def c05_links():
    seen = {}
    broken = []
    checked = 0
    for lang in LANGS:
        for path in PAGES:
            tree = lxml.html.fromstring(get(path, lang).content.decode("utf-8"))
            for href in tree.xpath("//a/@href"):
                if not href or href.startswith(("mailto:", "tel:", "javascript:")):
                    continue
                if href.startswith("#"):
                    continue
                if href.startswith("http") and "127.0.0.1" not in href and "localhost" not in href:
                    continue
                target = urllib.parse.urlparse(href).path or "/"
                if target in seen:
                    continue
                seen[target] = True
                checked += 1
                resp = get(target, lang)
                if resp.status_code not in (200, 301, 302):
                    broken.append(f"{lang}: {target} -> {resp.status_code}")
    assert not broken, "; ".join(broken[:8])
    return f"{checked} distinct internal targets, all reachable"


# ══════════════════════════════════════════════════════════════════════
#  C-06 · sitemap and robots
# ══════════════════════════════════════════════════════════════════════

def c06_seo_files():
    robots = get("/robots.txt")
    assert robots.status_code == 200, robots.status_code
    body = robots.content.decode("utf-8")
    assert "Disallow: /admin-panel/" in body, body[:120]
    assert "Sitemap:" in body, "sitemap not advertised"

    sm = get("/sitemap.xml")
    assert sm.status_code == 200, sm.status_code
    xml = sm.content.decode("utf-8")
    for path in ("/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
                 "/page/privacy/", "/page/terms/"):
        assert path in xml.replace("http://testserver", ""), f"{path} missing from the sitemap"
    return f"robots.txt + sitemap.xml ({xml.count('<url>')} urls)"


# ══════════════════════════════════════════════════════════════════════
#  C-07 · API surface
# ══════════════════════════════════════════════════════════════════════

def c07_api():
    problems = []
    for path in API:
        resp = get(path)
        if resp.status_code != 200:
            problems.append(f"{path}={resp.status_code}")
            continue
        if "json" in path:
            try:
                resp.json()
            except Exception:
                problems.append(f"{path}: invalid JSON")
    assert not problems, "; ".join(problems)
    return f"{len(API)} API endpoints respond"


# ══════════════════════════════════════════════════════════════════════
#  C-08 · unknown page and staff-only areas
# ══════════════════════════════════════════════════════════════════════

def c08_404_and_guard():
    assert get("/no-such-page/").status_code == 404, "unknown page is not a 404"
    for path in ("/admin-panel/", "/admin-panel/inquiries/", "/api/v1/messages/"):
        code = get(path).status_code
        assert code in (302, 403), f"{path} is open without login ({code})"
    return "unknown pages 404 · dashboard and inbox are closed"


# ══════════════════════════════════════════════════════════════════════
#  C-09 · no leftover placeholders anywhere
# ══════════════════════════════════════════════════════════════════════

PLACEHOLDERS = ["ddddddd", "Lorem ipsum", "TODO", "FIXME", "بيت", "مَلَف", "سراسخ",
                ">Not Sure<", "Role titles", "Murtafaat",
                "هذه الصفحة قيد الترجمة", "قيد الترجمة"]


def c09_placeholders():
    found = []
    for lang in LANGS:
        for path in PAGES:
            html = get(path, lang).content.decode("utf-8")
            for needle in PLACEHOLDERS:
                if needle in html:
                    found.append(f"{lang}{path}: {needle!r}")
    assert not found, "; ".join(found[:8])
    return f"none of {len(PLACEHOLDERS)} placeholder patterns remain"


# ══════════════════════════════════════════════════════════════════════
#  C-10 · static assets referenced by the pages exist
# ══════════════════════════════════════════════════════════════════════

def c10_static():
    """The test client does not serve /static/, so check the files on disk."""
    from django.contrib.staticfiles import finders

    tree = lxml.html.fromstring(get("/").content.decode("utf-8"))
    assets = tree.xpath("//link[@rel='stylesheet']/@href") + tree.xpath("//script/@src")
    local = [a for a in assets if a.startswith("/static/")]
    assert local, "no local assets on the page"
    missing = [
        src for src in local
        if finders.find(src.split("?")[0].replace("/static/", "")) is None
    ]
    assert not missing, "; ".join(missing)
    return f"{len(local)} local assets found on disk"


CHECKS = [
    ("C-01", "Every page loads in three languages", c01_pages),
    ("C-02", "Title, description, canonical, hreflang", c02_head),
    ("C-03", "One h1 per page", c03_headings),
    ("C-04", "Every image has alt text", c04_alt),
    ("C-05", "No broken internal link", c05_links),
    ("C-06", "robots.txt and sitemap.xml", c06_seo_files),
    ("C-07", "API endpoints respond", c07_api),
    ("C-08", "404 and access control", c08_404_and_guard),
    ("C-09", "No leftover placeholders", c09_placeholders),
    ("C-10", "Static assets reachable", c10_static),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", default="")
    args = parser.parse_args()

    print("=" * 78)
    print("  AM Business — full-site crawl")
    print("=" * 78)
    for item, title, fn in CHECKS:
        ok = check(item, title, fn)
        print(f"[{'PASS' if ok else RESULTS[-1]['status']}] {item}  {title}")
        if RESULTS[-1]["detail"]:
            print(f"         {RESULTS[-1]['detail']}")

    passed = sum(1 for r in RESULTS if r["status"] == "PASS")
    total = len(RESULTS)
    print("-" * 78)
    print(f"  {passed}/{total} checks passed")
    if args.json:
        folder = os.path.dirname(args.json)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"passed": passed, "total": total, "results": RESULTS}, fh,
                      ensure_ascii=False, indent=1)
        print(f"  report: {args.json}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
