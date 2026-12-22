"""Sitemaps for the public pages."""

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
            "frontend_connect",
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
