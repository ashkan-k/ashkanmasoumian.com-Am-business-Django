"""Task 1 + 2 code fixes: menu de-duplication, solution numbering, FA meta."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from patchlib import patch  # noqa: E402

V = "core/views_frontend.py"

patch(V, [
    (
        '''def frontend_context(request):
    """Common context for all frontend pages"""
    lang = get_lang(request)
    try:
        site = SiteSettings.objects.first()
    except Exception:
        site = None
    nav_items = Navigation.objects.filter(is_active=True, parent=None)
    social_links = SocialLink.objects.filter(is_active=True)
    return {
        "lang": lang,
        "site_settings": site,
        "nav_items": nav_items,
        "social_links": social_links,
        "footer_socials": _footer_socials(site, social_links),''',
        '''#: Persian / Arabic menus sometimes kept the English string because a row was
#: saved without a translation.  Those count as "not translated yet".
_PLACEHOLDER_LABELS = {"", "ddd", "ddddddd", "بيت", "ب ت ي", "مَلَف", "ملف", "?", "tbd", "xxx"}


def _norm_url(url):
    url = (url or "").strip()
    if not url.startswith("/"):
        url = "/" + url
    return url.rstrip("/") or "/"


def _menu_rows(lang, parent=None):
    """One row per menu target, in the approved order.

    The review build showed "Work" twice, and the Persian menu showed
    "نمونه‌کارها" twice, because two seed commands had created overlapping
    rows.  De-duplicating by target here means the menu can never repeat a
    destination again, whatever the database contains (review §03-01).
    A row with an untranslated or placeholder label borrows the approved
    label for its URL instead of falling back to English (review §03-03).
    """
    from .repairs import NAV_CANON, SERVICES_NAV

    canon = {_norm_url(item["url"]): item for item in
             (SERVICES_NAV if parent is not None else NAV_CANON)}

    rows, seen = [], set()
    for row in Navigation.objects.filter(is_active=True, parent=parent).order_by("order", "id"):
        key = _norm_url(row.url)
        if key in seen:
            continue
        seen.add(key)
        label = (row.get_title(lang) or "").strip()
        if label.lower() in _PLACEHOLDER_LABELS:
            spec = canon.get(key) or {}
            label = spec.get(lang) or spec.get("en") or row.title_en
        row.menu_label = label
        rows.append(row)
    return rows


def _nav_tree(lang):
    """Top-level menu with its de-duplicated children attached."""
    tree = []
    for row in _menu_rows(lang):
        row.menu_children = _menu_rows(lang, parent=row)
        tree.append(row)
    return tree


def frontend_context(request):
    """Common context for all frontend pages"""
    lang = get_lang(request)
    try:
        site = SiteSettings.objects.first()
    except Exception:
        site = None
    nav_items = _menu_rows(lang)
    social_links = SocialLink.objects.filter(is_active=True)
    return {
        "lang": lang,
        "site_settings": site,
        "nav_items": nav_items,
        "nav_tree": _nav_tree(lang),
        "social_links": social_links,
        "footer_socials": _footer_socials(site, social_links),''',
    ),
    (
        '''            "num": row.get("num", f"{index + 3:02d}"),''',
        '''            "num": row.get("num", f"{index + 1:02d}"),''',
    ),
    (
        '''            "کسب‌وکارها، بنیان‌گذاران، سازمان‌ها و نهادها در سراسخ کشورهای خلیج فارسی خدمات ارائه می‌دهد.",''',
        '''            "کسب‌وکارها، بنیان‌گذاران، سازمان‌ها و نهادها در سراسر کشورهای خلیج فارس خدمات ارائه می‌دهد.",''',
    ),
])
