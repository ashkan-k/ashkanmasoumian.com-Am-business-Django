"""Footer social links: one de-duplicated list for the whole site."""
import sys

PATH = "core/views_frontend.py"
SRC = open(PATH, encoding="utf-8", newline="").read().replace("\r\n", "\n")

OLD = '''def frontend_context(request):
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
        "social_links": social_links,'''

NEW = '''def _footer_socials(site, social_links):
    """One de-duplicated row per social profile.

    The same LinkedIn / Instagram / WhatsApp account can arrive from both the
    Site Settings shortcuts and the SocialLink table; the footer must show a
    single set, so profiles are collapsed by URL.
    """
    items, seen = [], set()

    def add(url, label, icon):
        key = (url or "").strip().rstrip("/").lower()
        if not url or key in seen:
            return
        seen.add(key)
        items.append({"url": url, "label": label, "icon": icon})

    if site is not None:
        if site.footer_linkedin:
            add(f"https://linkedin.com/company/{site.footer_linkedin}", "LinkedIn", "icon-linkedin")
        if site.footer_instagram:
            add(f"https://instagram.com/{site.footer_instagram}", "Instagram", "icon-instagram")
        if site.footer_whatsapp:
            digits = site.footer_whatsapp.replace(" ", "").replace("+", "").replace("-", "")
            add(f"https://wa.me/{digits}", "WhatsApp", "icon-whatsapp")
        if getattr(site, "footer_email", ""):
            add(f"mailto:{site.footer_email}", "Email", "icon-envelope")

    for link in social_links or []:
        add(link.url, link.platform, link.icon_class or "icon-globe")

    return items


def frontend_context(request):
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
        "footer_socials": _footer_socials(site, social_links),'''

if SRC.count(OLD) != 1:
    print("FAIL: frontend_context block not found")
    sys.exit(1)
SRC = SRC.replace(OLD, NEW)
open(PATH, "w", encoding="utf-8", newline="\r\n").write(SRC)
print("OK views_frontend.py")
