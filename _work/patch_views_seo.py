"""Views: SEO overrides (title + description) without rewriting the say() calls."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, pairs):
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8", newline="").read()
    crlf = "\r\n" in src
    if crlf:
        src = src.replace("\r\n", "\n")
    for old, new in pairs:
        assert src.count(old) == 1, (path, src.count(old), old[:70])
        src = src.replace(old, new)
    if crlf:
        src = src.replace("\n", "\r\n")
    io.open(full, "w", encoding="utf-8", newline="").write(src)
    print("patched", path)


V = "core/views_frontend.py"

patch(V, [
    ("""    HomeSection, Page, Solution, WorkItem, EngagementSnapshot,
    Industry, LeadershipRole, InquirySubmission,
    SUPPORTED_LANGUAGES, get_sections
)""",
     """    HomeSection, Page, Solution, WorkItem, EngagementSnapshot,
    Industry, LeadershipRole, InquirySubmission, PageSEO, LegalSection,
    SUPPORTED_LANGUAGES, get_sections
)"""),

    ('''def _meta_title(lang, ctx, en, fa, ar):
    """Build a "<page> - <site name>" document title for the active language."""
    page_name = {"en": en, "fa": fa, "ar": ar}.get(lang, en)
    site = ctx.get("site_settings")
    site_name = site.get_site_name(lang) if site else "AM Business"
    return f"{page_name} - {site_name}"''',
     '''def _seo_row(page_key):
    """The dashboard row for one page, if the owner has saved one."""
    if not page_key:
        return None
    try:
        return PageSEO.objects.filter(page=page_key).first()
    except Exception:
        return None


def _meta_title(lang, ctx, en, fa, ar, page_key=None):
    """Document title for the active language.

    A title saved under "Page SEO" in the dashboard wins and is used verbatim,
    so the owner controls the whole string; otherwise the built-in
    "<page> - <site name>" is used.
    """
    row = _seo_row(page_key)
    if row:
        custom = (row.get_title(lang) or "").strip()
        if custom:
            return custom
    page_name = {"en": en, "fa": fa, "ar": ar}.get(lang, en)
    site = ctx.get("site_settings")
    site_name = site.get_site_name(lang) if site else "AM Business"
    return f"{page_name} - {site_name}"


def _meta_description(lang, page_key, fallback=""):
    """Description saved under "Page SEO", or the built-in copy."""
    row = _seo_row(page_key)
    if row:
        custom = (row.get_description(lang) or "").strip()
        if custom:
            return custom
    return fallback'''),
])

# 1) titles: add page_key to each call
titles = [
    ('"meta_title": _meta_title(lang, ctx, "Home", "خانه", "الرئيسية"),',
     '"meta_title": _meta_title(lang, ctx, "Home", "خانه", "الرئيسية", page_key="home"),'),
    ('"meta_title": _meta_title(lang, ctx, "About", "درباره ما", "من نحن"),',
     '"meta_title": _meta_title(lang, ctx, "About", "درباره ما", "من نحن", page_key="about"),'),
    ('"meta_title": _meta_title(lang, ctx, "Services", "خدمات", "الخدمات"),',
     '"meta_title": _meta_title(lang, ctx, "Services", "خدمات", "الخدمات", page_key="services"),'),
    ('"meta_title": _meta_title(lang, ctx, "Business Solutions", "راهکارهای کسب‌وکار", "حلول الأعمال"),',
     '"meta_title": _meta_title(lang, ctx, "Business Solutions", "راهکارهای کسب‌وکار", "حلول الأعمال",\n                                  page_key="solutions"),'),
    ('"meta_title": _meta_title(lang, ctx, "Work", "نمونه‌کارها", "أعمالنا"),',
     '"meta_title": _meta_title(lang, ctx, "Work", "نمونه‌کارها", "أعمالنا", page_key="work"),'),
]
patch(V, titles)

# contact appears twice (GET + invalid re-render)
full = os.path.join(ROOT, V)
src = io.open(full, encoding="utf-8", newline="").read()
old_title = '"meta_title": _meta_title(lang, ctx, "Contact", "تماس با ما", "اتصل بنا"),'
new_title = '"meta_title": _meta_title(lang, ctx, "Contact", "تماس با ما", "اتصل بنا", page_key="contact"),'
assert src.count(old_title) == 2, src.count(old_title)
src = src.replace(old_title, new_title)
io.open(full, "w", encoding="utf-8", newline="").write(src)
print("patched contact titles (2)")

# 2) descriptions: override right before each render
overrides = [
    ('    return render(request, "frontend/index.html", ctx)',
     '    ctx["meta_description"] = _meta_description(lang, "home", ctx.get("meta_description", ""))\n'
     '    return render(request, "frontend/index.html", ctx)'),
    ('    return render(request, "frontend/about.html", ctx)',
     '    ctx["meta_description"] = _meta_description(lang, "about", ctx.get("meta_description", ""))\n'
     '    return render(request, "frontend/about.html", ctx)'),
    ('    return render(request, "frontend/services.html", ctx)',
     '    ctx["meta_description"] = _meta_description(lang, "services", ctx.get("meta_description", ""))\n'
     '    return render(request, "frontend/services.html", ctx)'),
    ('    return render(request, "frontend/solutions.html", ctx)',
     '    ctx["meta_description"] = _meta_description(lang, "solutions", ctx.get("meta_description", ""))\n'
     '    return render(request, "frontend/solutions.html", ctx)'),
    ('    return render(request, "frontend/work.html", ctx)',
     '    ctx["meta_description"] = _meta_description(lang, "work", ctx.get("meta_description", ""))\n'
     '    return render(request, "frontend/work.html", ctx)'),
    ('    return render(request, "frontend/contact.html", ctx)',
     '    ctx["meta_description"] = _meta_description(lang, "contact", ctx.get("meta_description", ""))\n'
     '    return render(request, "frontend/contact.html", ctx)'),
]
patch(V, overrides)
