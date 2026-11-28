"""Sitemap and robots.txt for the launch checklist.

The review lists SEO under "remaining work"; a launch-ready site needs a
sitemap and a robots file that keeps the dashboard out of the index.
"""

import os

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "core", "sitemaps.py")

CONTENT = '''"""Sitemaps for the public pages."""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Page


class PrimaryPagesSitemap(Sitemap):
    """The six routed pages, plus the two legal pages."""

    changefreq = "monthly"
    priority = 0.9

    def items(self):
        return [
            "frontend_home",
            "frontend_about",
            "frontend_services",
            "frontend_solutions",
            "frontend_work",
            "frontend_contact",
        ]

    def location(self, item):
        return reverse(item)


class LegalPagesSitemap(Sitemap):
    changefreq = "yearly"
    priority = 0.4

    def items(self):
        return ["privacy", "terms"]

    def location(self, slug):
        return reverse("frontend_page", args=[slug])


class CmsPagesSitemap(Sitemap):
    """Pages added under "CMS Pages" in the dashboard."""

    changefreq = "monthly"
    priority = 0.5

    def items(self):
        return Page.objects.filter(is_active=True).order_by("slug")

    def location(self, page):
        return reverse("frontend_page", args=[page.slug])

    def lastmod(self, page):
        return page.updated_at


SITEMAPS = {
    "pages": PrimaryPagesSitemap,
    "legal": LegalPagesSitemap,
    "cms": CmsPagesSitemap,
}
'''

with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(CONTENT)
print("wrote core/sitemaps.py")

# ── robots view ─────────────────────────────────────────────────────────
VIEWS = os.path.join(ROOT, "core", "views_frontend.py")
src = open(VIEWS, encoding="utf-8", newline="").read()
crlf = "\r\n" in src
if crlf:
    src = src.replace("\r\n", "\n")

if "def robots_txt(" not in src:
    src = src.rstrip("\n") + '''


def robots_txt(request):
    """A small robots file: index the site, keep the dashboard out."""
    from django.http import HttpResponse

    lines = [
        "User-agent: *",
        "Disallow: /admin-panel/",
        "Disallow: /accounts/",
        "Disallow: /api/",
        "Disallow: /set-language/",
        "",
        f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}",
        "",
    ]
    return HttpResponse("\\n".join(lines), content_type="text/plain; charset=utf-8")
'''
    if crlf:
        src = src.replace("\n", "\r\n")
    open(VIEWS, "w", encoding="utf-8", newline="").write(src)
    print("added robots_txt view")

# ── urls ────────────────────────────────────────────────────────────────
URLS = os.path.join(ROOT, "core", "urls.py")
src = open(URLS, encoding="utf-8", newline="").read()
crlf = "\r\n" in src
if crlf:
    src = src.replace("\r\n", "\n")

if "sitemap.xml" not in src:
    src = src.replace(
        "from django.urls import path, include",
        "from django.contrib.sitemaps.views import sitemap\nfrom django.urls import path, include",
    )
    src = src.replace(
        "from . import api",
        "from . import api\nfrom .sitemaps import SITEMAPS",
    )
    src = src.replace(
        '''    path("", views_frontend.frontend_home, name="frontend_home"),''',
        '''    # SEO
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS},
         name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", views_frontend.robots_txt, name="robots_txt"),

    path("", views_frontend.frontend_home, name="frontend_home"),''',
    )
    if crlf:
        src = src.replace("\n", "\r\n")
    open(URLS, "w", encoding="utf-8", newline="").write(src)
    print("urls updated")
