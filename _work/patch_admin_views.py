"""Admin: Page SEO screen, Legal Pages in the content hub, settings fields."""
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


# ════════════════════════════════════════════════════════════════════════
#  views.py
# ════════════════════════════════════════════════════════════════════════
patch("core/views.py", [
    ("""    Solution, WorkItem, EngagementSnapshot, Industry, LeadershipRole,
    InquirySubmission,
)""",
     """    Solution, WorkItem, EngagementSnapshot, Industry, LeadershipRole,
    InquirySubmission, PageSEO, LegalSection,
)"""),

    # settings: persist the new fields
    ('''        obj.footer_email = request.POST.get("footer_email", obj.footer_email)''',
     '''        obj.footer_email = request.POST.get("footer_email", obj.footer_email)
        obj.notify_email = request.POST.get("notify_email", obj.notify_email)
        for code in ("en", "fa", "ar"):
            for field in ("form_success_title", "form_success_text"):
                name = f"{field}_{code}"
                setattr(obj, name, request.POST.get(name, getattr(obj, name)))'''),

    # content hub: legal blocks
    ('''    "leadership": (LeadershipRole, "Leadership Roles"),
}''',
     '''    "leadership": (LeadershipRole, "Leadership Roles"),
    "legal": (LegalSection, "Legal Pages"),
}'''),
])

# ── new SEO view, inserted before the content hub section ───────────────
full = os.path.join(ROOT, "core", "views.py")
src = io.open(full, encoding="utf-8", newline="").read()
crlf = "\r\n" in src
if crlf:
    src = src.replace("\r\n", "\n")

SEO_VIEW = '''
# ════════════════════════════════════════════════════════════════════════
#  Page SEO — title and description of every page, editable in the dashboard
# ════════════════════════════════════════════════════════════════════════

SEO_FIELDS = ("title", "description")
SEO_LANGS = ("en", "fa", "ar")


@login_required(login_url="/accounts/login/")
def seo_view(request):
    """Edit the meta title and description of each page.

    One row per page; each row carries title and description in the three
    languages, so the owner can answer the "SEO for every page" item of the
    pre-launch checklist without touching code.
    """
    lang = get_lang(request)
    for spec in PageSEO.PAGE_CHOICES:
        PageSEO.objects.get_or_create(page=spec[0])

    if request.method == "POST":
        slug = request.POST.get("page", "")
        if not slug:
            messages.error(request, say(request, "Unknown page.", "صفحه نامشخص است.", "صفحة غير معروفة."))
            return redirect("admin_seo")
        row, _created = PageSEO.objects.get_or_create(page=slug)
        updated = []
        for field in SEO_FIELDS:
            for code in SEO_LANGS:
                name = f"{field}_{code}"
                value = request.POST.get(name, None)
                if value is not None:
                    setattr(row, name, value.strip())
                    updated.append(name)
        if updated:
            row.save(update_fields=updated)
        messages.success(request, say(
            request,
            "SEO saved.",
            "تنظیمات سئو ذخیره شد.",
            "تم حفظ إعدادات SEO.",
        ))
        return redirect("admin_seo")

    rows = list(PageSEO.objects.all())
    missing = [
        {"label": row.get_page_display(), "page": row.page}
        for row in rows
        if not (row.title_en.strip() and row.title_fa.strip() and row.title_ar.strip()
                and row.description_en.strip() and row.description_fa.strip()
                and row.description_ar.strip())
    ]
    return render(request, "admin_panel/seo.html", {
        "lang": lang,
        "rows": rows,
        "missing": missing,
        "page_title": "Page SEO",
        "languages": SEO_LANGS,
    })


'''
anchor = """# ════════════════════════════════════════════════════════════════════════
#  Content hub — CRUD for the five new content models
# ════════════════════════════════════════════════════════════════════════"""
assert anchor in src
src = src.replace(anchor, SEO_VIEW.lstrip("\n") + anchor)

if crlf:
    src = src.replace("\n", "\r\n")
io.open(full, "w", encoding="utf-8", newline="").write(src)
print("patched core/views.py (seo view)")

# ════════════════════════════════════════════════════════════════════════
#  urls.py
# ════════════════════════════════════════════════════════════════════════
patch("core/urls.py", [
    ('''    path("admin-panel/pages/", views.pages_view, name="admin_pages"),''',
     '''    path("admin-panel/pages/", views.pages_view, name="admin_pages"),
    path("admin-panel/seo/", views.seo_view, name="admin_seo"),'''),
])

# ════════════════════════════════════════════════════════════════════════
#  Sidebar
# ════════════════════════════════════════════════════════════════════════
patch("templates/admin_panel/base.html", [
    ('''                <a href="{% url 'admin_content_hub' 'leadership' %}"''',
     '''                <a href="{% url 'admin_content_hub' 'legal' %}" class="nav-item {% if page_title == 'Legal Pages' %}active{% endif %}">
                    <i class="ph ph-scales"></i> <span>{% tr "Legal Pages" "صفحات حقوقی" "الصفحات القانونية" %}</span>
                </a>
                <a href="{% url 'admin_content_hub' 'leadership' %}"'''),
    ('''                <a href="{% url 'admin_pages' %}" class="nav-item {% if page_title == 'CMS Pages' %}active{% endif %}">''',
     '''                <a href="{% url 'admin_seo' %}" class="nav-item {% if page_title == 'Page SEO' %}active{% endif %}">
                    <i class="ph ph-magnifying-glass"></i> <span>{% tr "Page SEO" "سئوی صفحات" "SEO الصفحات" %}</span>
                </a>
                <a href="{% url 'admin_pages' %}" class="nav-item {% if page_title == 'CMS Pages' %}active{% endif %}">'''),
])
