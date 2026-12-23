import csv

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.http import JsonResponse, HttpResponse, HttpResponseRedirect
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import translation
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from .models import (
    SiteSettings, SocialLink, Navigation, HeroSection, Service,
    AboutSection, StatCounter, Feature, PricingPlan, Testimonial,
    TeamMember, ContactMessage, NewsletterSubscriber, EventCountdown,
    Page, HomeSection, SectionStyle, SUPPORTED_LANGUAGES, RTL_LANGUAGES,
    SECTION_KEYS, ICON_LIBRARY, safe_css_color, get_sections,
    Solution, WorkItem, EngagementSnapshot, Industry, LeadershipRole,
    InquirySubmission, PageSEO, LegalSection, CompanyDocument, ConnectShowreel,
)
from django.forms import modelform_factory


#: Palette offered next to every colour input (brand colours first).
COLOR_PALETTE = [
    "#400a56", "#2c0739", "#5a1276", "#7a2395",
    "#ebcd6a", "#b4751b", "#f4e3a6", "#fdf8e7",
    "#222222", "#111827", "#475569", "#94a3b8",
    "#ffffff", "#f8f9fa", "#efefef", "#e2e8f0",
    "#0f766e", "#1d4ed8", "#b91c1c", "#15803d",
]


def get_lang(request):
    lang = request.COOKIES.get("django_language", "en").split("-")[0]
    return lang if lang in SUPPORTED_LANGUAGES else "en"


def safe_int(value, default=0):
    """Safely convert a value to int, returning default on failure."""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """Safely convert a value to float, returning default on failure."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def say(request, en, fa, ar=""):
    """Translate an admin flash message for the active language."""
    lang = get_lang(request)
    if lang == "fa":
        return fa or en
    if lang == "ar":
        return ar or en
    return en


def set_language_view(request, lang):
    """Set language preference via cookie (English / Persian / Arabic)."""
    supported = [code for code, _label in settings.LANGUAGES]
    if lang not in supported:
        lang = settings.LANGUAGE_CODE

    response = redirect(_safe_referer(request, "frontend_home"))
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        lang,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        path=settings.LANGUAGE_COOKIE_PATH or "/",
        samesite=settings.LANGUAGE_COOKIE_SAMESITE,
    )
    translation.activate(lang)
    return response


def _safe_referer(request, fallback_name):
    """Redirect back to the referring page, but only on this host."""
    referer = request.META.get("HTTP_REFERER", "")
    if referer:
        from urllib.parse import urlparse
        host = request.get_host()
        if urlparse(referer).netloc in ("", host):
            return referer
    return reverse(fallback_name)


def set_theme_view(request, theme):
    """Set theme preference via cookie"""
    if theme not in ("light", "dark"):
        theme = "light"
    response = redirect(_safe_referer(request, "frontend_home"))
    response.set_cookie("theme", theme, max_age=365 * 24 * 60 * 60)
    return response


# ══════════════════════════════════════════════════════════════════
#  BULK ACTIONS
#  Every admin list page posts `action=bulk` together with `bulk_action`
#  and one or more `pks`.  The catalogue below defines which actions each
#  page offers and how they behave, and it also feeds the template so the
#  dropdown in the UI can never drift from what the backend accepts.
# ══════════════════════════════════════════════════════════════════

# key → (English, Persian, Arabic) labels
BULK_LABELS = {
    "activate": ("Activate", "فعال‌سازی", "تفعيل"),
    "deactivate": ("Deactivate", "غیرفعال‌سازی", "إلغاء التفعيل"),
    "delete": ("Delete permanently", "حذف دائمی", "حذف نهائي"),
    "duplicate": ("Duplicate", "کپی/تکثیر", "نسخ/تكرار"),
    "mark_read": ("Mark as read", "علامت‌گذاری به عنوان خوانده‌شده", "وضع علامة مقروء"),
    "mark_unread": ("Mark as unread", "علامت‌گذاری به عنوان خوانده‌نشده", "وضع علامة غير مقروء"),
    "mark_replied": ("Mark as replied", "علامت‌گذاری به عنوان پاسخ داده‌شده", "وضع علامة تم الرد"),
    "mark_unreplied": ("Mark as not replied", "حذف علامت پاسخ داده‌شده", "إزالة علامة الرد"),
    "mark_popular": ("Mark as popular", "علامت‌گذاری به عنوان محبوب", "وضع علامة مميز"),
    "unmark_popular": ("Remove popular mark", "حذف علامت محبوب", "إزالة علامة التمييز"),
    "show_in_menu": ("Show in navigation", "نمایش در منوی سایت", "إظهار في القائمة"),
    "hide_from_menu": ("Hide from navigation", "پنهان کردن از منو", "إخفاء من القائمة"),
    "export_csv": ("Export to CSV", "خروجی CSV", "تصدير إلى CSV"),
    # section appearance page
    "show_pattern": ("Show decorative pattern", "نمایش الگوی تزئینی", "إظهار النقش الزخرفي"),
    "hide_pattern": ("Hide decorative pattern", "پنهان کردن الگوی تزئینی", "إخفاء النقش الزخرفي"),
    "reset_appearance": ("Reset colours and image", "بازنشانی رنگ‌ها و تصویر", "إعادة تعيين الألوان والصورة"),
    "reset_headings": ("Clear headings", "پاک کردن عنوان‌ها", "مسح العناوين"),
    "reset_all": ("Reset to theme default", "بازگشت به پیش‌فرض قالب", "إعادة إلى الوضع الافتراضي"),
}

# key → styling / behaviour metadata for the dropdown
BULK_META = {
    "activate": {"icon": "ph-check-circle", "group": "status", "confirm": False},
    "deactivate": {"icon": "ph-prohibit", "group": "status", "confirm": False},
    "mark_read": {"icon": "ph-envelope-open", "group": "status", "confirm": False},
    "mark_unread": {"icon": "ph-envelope", "group": "status", "confirm": False},
    "mark_replied": {"icon": "ph-check", "group": "status", "confirm": False},
    "mark_unreplied": {"icon": "ph-arrow-counter-clockwise", "group": "status", "confirm": False},
    "mark_popular": {"icon": "ph-star", "group": "status", "confirm": False},
    "unmark_popular": {"icon": "ph-star-half", "group": "status", "confirm": False},
    "show_in_menu": {"icon": "ph-list-plus", "group": "status", "confirm": False},
    "hide_from_menu": {"icon": "ph-list", "group": "status", "confirm": False},
    "show_pattern": {"icon": "ph-squares-four", "group": "status", "confirm": False},
    "hide_pattern": {"icon": "ph-square", "group": "status", "confirm": False},
    "duplicate": {"icon": "ph-copy", "group": "content", "confirm": False},
    "export_csv": {"icon": "ph-download-simple", "group": "content", "confirm": False},
    "reset_headings": {"icon": "ph-text-aa", "group": "content", "confirm": True},
    "reset_appearance": {"icon": "ph-paint-brush", "group": "content", "confirm": True},
    "reset_all": {"icon": "ph-arrow-counter-clockwise", "group": "content", "confirm": True},
    "delete": {"icon": "ph-trash", "group": "danger", "confirm": True},
}

BULK_GROUP_LABELS = {
    "status": ("Change status", "تغییر وضعیت", "تغيير الحالة"),
    "content": ("Content tools", "ابزارهای محتوا", "أدوات المحتوى"),
    "danger": ("Danger zone", "عملیات خطرناک", "منطقة الخطر"),
}


def _bulk_set(**fields):
    """Build a handler that applies ``queryset.update(**fields)``."""
    def handler(queryset):
        return queryset.update(**fields)
    return handler


def _bulk_duplicate(queryset):
    """Copy each selected row, leaving unique fields to regenerate."""
    created = 0
    for obj in list(queryset):
        obj.pk = None
        obj._state.adding = True
        if hasattr(obj, "slug"):
            obj.slug = ""
        if hasattr(obj, "order"):
            obj.order = (obj.order or 0) + 1
        obj.save()
        created += 1
    return created


def _bulk_export(model_fields, filename, header_en):
    """Build a CSV-export handler for the given model fields."""
    def handler(queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        response.write("\ufeff")  # BOM so Excel reads UTF-8 correctly
        writer = csv.writer(response)
        writer.writerow(header_en)
        for obj in queryset:
            row = []
            for field in model_fields:
                value = getattr(obj, field, "")
                row.append("" if value is None else str(value))
            writer.writerow(row)
        return response
    return handler


#: SectionStyle fields cleared by the bulk "reset" actions on
#: admin-panel/sections/.  Kept next to the handlers so the two reset levels
#: (appearance only vs. everything) always cover the same field lists the
#: per-row form writes.
SECTION_HEADING_FIELDS = [
    "subheading_en", "subheading_fa", "subheading_ar",
    "title_en", "title_fa", "title_ar",
    "subtitle_en", "subtitle_fa", "subtitle_ar",
]
SECTION_APPEARANCE_FIELDS = [
    "background_color", "overlay_color", "text_color",
    "heading_color", "card_background", "card_text_color",
]


def _bulk_clear(fields, **values):
    """Build a handler that blanks ``fields`` and applies extra values."""
    def handler(queryset):
        updates = {field: "" for field in fields}
        updates.update(values)
        return queryset.update(**updates)
    return handler


# key → handler(queryset) → row count, or a Response for downloads
BULK_HANDLERS = {
    "activate": _bulk_set(is_active=True),
    "deactivate": _bulk_set(is_active=False),
    "mark_read": _bulk_set(is_read=True),
    "mark_unread": _bulk_set(is_read=False),
    "mark_replied": _bulk_set(is_replied=True),
    "mark_unreplied": _bulk_set(is_replied=False),
    "mark_popular": _bulk_set(is_popular=True),
    "unmark_popular": _bulk_set(is_popular=False),
    "show_in_menu": _bulk_set(show_in_menu=True),
    "hide_from_menu": _bulk_set(show_in_menu=False),
    "show_pattern": _bulk_set(show_pattern=True),
    "hide_pattern": _bulk_set(show_pattern=False),
    "reset_appearance": _bulk_clear(
        SECTION_APPEARANCE_FIELDS, overlay_opacity=0, background_image=None),
    "reset_headings": _bulk_clear(SECTION_HEADING_FIELDS),
    "reset_all": _bulk_clear(
        SECTION_HEADING_FIELDS + SECTION_APPEARANCE_FIELDS,
        overlay_opacity=0, background_image=None),
    "duplicate": _bulk_duplicate,
    "export_csv": _bulk_export(
        ["name", "email", "subject", "message", "is_read", "is_replied", "created_at"],
        "contact-messages.csv",
        ["Name", "Email", "Subject", "Message", "Is Read", "Is Replied", "Created At"],
    ),
}


def _bulk_delete(queryset):
    count = queryset.count()
    queryset.delete()
    return count


# Page registry: which actions each admin list page exposes.
BULK_PAGES = {
    "social_links": {
        "model": SocialLink, "redirect": "admin_social_links", "noun": ("link", "لینک", "رابط"),
        "actions": ["activate", "deactivate", "duplicate", "delete"],
    },
    "navigation": {
        "model": Navigation, "redirect": "admin_navigation", "noun": ("item", "آیتم", "عنصر"),
        "actions": ["activate", "deactivate", "duplicate", "delete"],
    },
    "hero_sections": {
        "model": HeroSection, "redirect": "admin_hero_sections", "noun": ("hero section", "بنر", "بانر"),
        "actions": ["activate", "deactivate", "delete"],
    },
    "services": {
        "model": Service, "redirect": "admin_services", "noun": ("service", "خدمت", "خدمة"),
        "actions": ["activate", "deactivate", "duplicate", "delete"],
    },
    "stat_counters": {
        "model": StatCounter, "redirect": "admin_stat_counters", "noun": ("counter", "شمارنده", "عداد"),
        "actions": ["activate", "deactivate", "duplicate", "delete"],
    },
    "features": {
        "model": Feature, "redirect": "admin_features", "noun": ("feature", "ویژگی", "ميزة"),
        "actions": ["activate", "deactivate", "duplicate", "delete"],
    },
    "pricing": {
        "model": PricingPlan, "redirect": "admin_pricing", "noun": ("pricing plan", "طرح قیمت‌گذاری", "خطة سعرية"),
        "actions": ["activate", "deactivate", "mark_popular", "unmark_popular", "duplicate", "delete"],
    },
    "testimonials": {
        "model": Testimonial, "redirect": "admin_testimonials", "noun": ("testimonial", "نظر", "شهادة"),
        "actions": ["activate", "deactivate", "duplicate", "delete"],
    },
    "team": {
        "model": TeamMember, "redirect": "admin_team", "noun": ("team member", "عضو تیم", "عضو فريق"),
        "actions": ["activate", "deactivate", "duplicate", "delete"],
    },
    "home_sections": {
        "model": HomeSection, "redirect": "admin_home_sections", "noun": ("home section", "بخش", "قسم"),
        "actions": ["activate", "deactivate", "delete"],
    },
    "sections": {
        "model": SectionStyle, "redirect": "admin_sections", "noun": ("section", "بخش", "قسم"),
        # No `delete`: the nine section rows are a fixed set that
        # get_sections(create_missing=True) recreates, so "reset" is the
        # meaningful destructive action here.
        "actions": [
            "activate", "deactivate", "show_pattern", "hide_pattern",
            "reset_appearance", "reset_headings", "reset_all",
        ],
    },
    "messages": {
        "model": ContactMessage, "redirect": "admin_messages", "noun": ("message", "پیام", "رسالة"),
        "actions": ["mark_read", "mark_unread", "mark_replied", "mark_unreplied", "export_csv", "delete"],
    },
    "newsletter": {
        "model": NewsletterSubscriber, "redirect": "admin_newsletter", "noun": ("subscriber", "مشترک", "مشترك"),
        "actions": ["activate", "deactivate", "delete"],
        "replace": {"export_csv": _bulk_export(
            ["name", "email", "is_active", "created_at"],
            "newsletter-subscribers.csv",
            ["Name", "Email", "Is Active", "Subscribed At"],
        )},
    },
    "pages": {
        "model": Page, "redirect": "admin_pages", "noun": ("page", "صفحه", "صفحة"),
        "actions": ["activate", "deactivate", "show_in_menu", "hide_from_menu", "duplicate", "delete"],
    },
}


def bulk_menu(request, page_key):
    """Build the dropdown model for a list page (labels for the active language)."""
    page = BULK_PAGES[page_key]
    lang = get_lang(request)
    entries = []
    for key in page["actions"]:
        labels = BULK_LABELS[key]
        meta = BULK_META[key]
        entries.append({
            "key": key,
            "label": labels[0] if lang == "en" else (labels[1] if lang == "fa" else (labels[2] or labels[0])),
            "icon": meta["icon"],
            "group": meta["group"],
            "confirm": meta["confirm"],
        })
    groups = []
    for group_key in ("status", "content", "danger"):
        items = [e for e in entries if e["group"] == group_key]
        if not items:
            continue
        glabels = BULK_GROUP_LABELS[group_key]
        groups.append({
            "key": group_key,
            "label": glabels[0] if lang == "en" else (glabels[1] if lang == "fa" else (glabels[2] or glabels[0])),
            "actions": items,
        })
    return {"groups": groups, "actions": entries, "page_key": page_key}


def run_bulk_action(request, page_key):
    """Dispatch an ``action=bulk`` POST for the given list page."""
    page = BULK_PAGES[page_key]
    model = page["model"]
    redirect_to = redirect(page["redirect"])
    bulk_action = request.POST.get("bulk_action", "")
    noun = page["noun"]

    pks = [safe_int(raw) for raw in request.POST.getlist("pks")]
    pks = [pk for pk in pks if pk]

    if not pks:
        messages.warning(request, say(
            request,
            "No rows were selected. Tick at least one checkbox first.",
            "هیچ ردیفی انتخاب نشده است. ابتدا حداقل یک چک‌باکس را علامت بزنید.",
            "لم يتم تحديد أي صف. حدّد مربع اختيار واحدًا على الأقل أولًا.",
        ))
        return redirect_to

    if bulk_action not in page["actions"]:
        messages.error(request, say(
            request,
            "Unknown bulk action.",
            "عملیات گروهی نامعتبر است.",
            "إجراء جماعي غير معروف.",
        ))
        return redirect_to

    queryset = model.objects.filter(pk__in=pks)
    total = queryset.count()
    if not total:
        messages.warning(request, say(
            request,
            "The selected rows no longer exist.",
            "ردیف‌های انتخاب‌شده دیگر وجود ندارند.",
            "الصفوف المحددة لم تعد موجودة.",
        ))
        return redirect_to

    if bulk_action == "delete":
        handler = _bulk_delete
    else:
        handler = page.get("replace", {}).get(bulk_action) or BULK_HANDLERS[bulk_action]

    result = handler(queryset)
    if isinstance(result, HttpResponse):
        return result

    labels = BULK_LABELS[bulk_action]
    action_label = labels[0] if get_lang(request) == "en" else (labels[1] if get_lang(request) == "fa" else labels[2])
    messages.success(request, say(
        request,
        f"{action_label} applied to {total} {noun[0]}{'' if total == 1 else 's'}.",
        f"«{action_label}» برای {total} {noun[1]} انجام شد.",
        f"تم تطبيق «{action_label}» على {total} {noun[2]}.",
    ))
    return redirect_to


# ──────────────────────── AUTH ────────────────────────
def admin_login(request):
    if request.user.is_authenticated:
        return redirect("admin_dashboard")
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("admin_dashboard")
        messages.error(request, say(
            request,
            "Invalid username or password",
            "نام کاربری یا رمز عبور نادرست است",
            "اسم المستخدم أو كلمة المرور غير صحيحة",
        ))
    lang = get_lang(request)
    return render(request, "admin_panel/login.html", {"lang": lang, "theme": request.COOKIES.get("theme", "light")})


@login_required(login_url="/accounts/login/")
def admin_logout(request):
    logout(request)
    return redirect("admin_login")


# ──────────────────────── DASHBOARD ────────────────────────
@login_required(login_url="/accounts/login/")
def dashboard(request):
    lang = get_lang(request)
    ctx = {
        "lang": lang,
        "page_title": "Dashboard",
        "services_count": Service.objects.filter(is_active=True).count(),
        "team_count": TeamMember.objects.filter(is_active=True).count(),
        "testimonials_count": Testimonial.objects.filter(is_active=True).count(),
        "pricing_count": PricingPlan.objects.filter(is_active=True).count(),
        "messages_count": ContactMessage.objects.count(),
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
        "subscribers_count": NewsletterSubscriber.objects.filter(is_active=True).count(),
        "pages_count": Page.objects.filter(is_active=True).count(),
        "recent_messages": ContactMessage.objects.all()[:5],
        "solutions_count": Solution.objects.filter(is_active=True).count(),
        "work_count": WorkItem.objects.filter(is_active=True).count(),
        "inquiries_count": InquirySubmission.objects.count(),
        "new_inquiries": InquirySubmission.objects.filter(status__in=("unassigned", "new")).count(),
        "recent_inquiries": InquirySubmission.objects.all()[:5],
    }
    return render(request, "admin_panel/dashboard.html", ctx)


# ──────────────────────── SITE SETTINGS ────────────────────────
@login_required(login_url="/accounts/login/")
def site_settings_view(request):
    lang = get_lang(request)
    obj = SiteSettings.objects.first()
    if not obj:
        obj = SiteSettings.objects.create(site_name_en="AM Business")
    if request.method == "POST":
        obj.site_name_en = request.POST.get("site_name_en", obj.site_name_en)
        obj.site_name_fa = request.POST.get("site_name_fa", obj.site_name_fa)
        obj.site_name_ar = request.POST.get("site_name_ar", obj.site_name_ar)
        obj.phone = request.POST.get("phone", obj.phone)
        obj.email = request.POST.get("email", obj.email)
        obj.address_en = request.POST.get("address_en", obj.address_en)
        obj.address_fa = request.POST.get("address_fa", obj.address_fa)
        obj.address_ar = request.POST.get("address_ar", obj.address_ar)
        obj.meta_description_en = request.POST.get("meta_description_en", obj.meta_description_en)
        obj.meta_description_fa = request.POST.get("meta_description_fa", obj.meta_description_fa)
        obj.meta_description_ar = request.POST.get("meta_description_ar", obj.meta_description_ar)
        obj.copyright_text_en = request.POST.get("copyright_text_en", obj.copyright_text_en)
        obj.copyright_text_fa = request.POST.get("copyright_text_fa", obj.copyright_text_fa)
        obj.copyright_text_ar = request.POST.get("copyright_text_ar", obj.copyright_text_ar)
        obj.footer_phone = request.POST.get("footer_phone", obj.footer_phone)
        obj.footer_location = request.POST.get("footer_location", obj.footer_location)
        obj.footer_location_fa = request.POST.get("footer_location_fa", obj.footer_location_fa)
        obj.footer_location_ar = request.POST.get("footer_location_ar", obj.footer_location_ar)
        obj.footer_linkedin = request.POST.get("footer_linkedin", obj.footer_linkedin)
        obj.footer_whatsapp = request.POST.get("footer_whatsapp", obj.footer_whatsapp)
        obj.footer_instagram = request.POST.get("footer_instagram", obj.footer_instagram)
        obj.footer_email = request.POST.get("footer_email", obj.footer_email)
        obj.official_website = request.POST.get("official_website", obj.official_website)
        obj.notify_email = request.POST.get("notify_email", obj.notify_email)
        for code in ("en", "fa", "ar"):
            for field in ("form_success_title", "form_success_text"):
                name = f"{field}_{code}"
                setattr(obj, name, request.POST.get(name, getattr(obj, name)))
        obj.footer_background_color = safe_css_color(
            request.POST.get("footer_background_color")) or "#f7f4ef"
        obj.footer_show_pattern = "footer_show_pattern" in request.POST
        if request.FILES.get("logo"):
            obj.logo = request.FILES["logo"]
        if request.FILES.get("favicon"):
            obj.favicon = request.FILES["favicon"]
        obj.save()
        messages.success(request, say(
            request, "Settings saved successfully!", "تنظیمات با موفقیت ذخیره شد!", "تم حفظ الإعدادات بنجاح!"))
        return redirect("admin_site_settings")
    return render(request, "admin_panel/site_settings.html", {
        "lang": lang, "settings": obj, "page_title": "Site Settings",
        "palette": COLOR_PALETTE,
    })


# ──────────────────────── SOCIAL LINKS ────────────────────────
@login_required(login_url="/accounts/login/")
def social_links_view(request):
    lang = get_lang(request)
    items = SocialLink.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "social_links")
        if action == "add":
            sl = SocialLink(
                platform=request.POST.get("platform", "facebook"),
                url=request.POST.get("url", "#"),
                icon_class=request.POST.get("icon_class", ""),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
            )
            if request.FILES.get("icon_image"):
                sl.icon_image = request.FILES["icon_image"]
            sl.save()
            messages.success(request, say(request, "Social link added!", "لینک شبکه اجتماعی اضافه شد!", "تمت إضافة الرابط!"))
        elif action == "delete":
            pk = request.POST.get("pk")
            SocialLink.objects.filter(pk=pk).delete()
            messages.success(request, say(request, "Social link deleted!", "لینک شبکه اجتماعی حذف شد!", "تم حذف الرابط!"))
        elif action == "edit":
            pk = request.POST.get("pk")
            obj = get_object_or_404(SocialLink, pk=pk)
            obj.platform = request.POST.get("platform", obj.platform)
            obj.url = request.POST.get("url", obj.url)
            obj.icon_class = request.POST.get("icon_class", obj.icon_class)
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            if request.FILES.get("icon_image"):
                obj.icon_image = request.FILES["icon_image"]
            obj.save()
            messages.success(request, say(request, "Social link updated!", "لینک شبکه اجتماعی به‌روزرسانی شد!", "تم تحديث الرابط!"))
        return redirect("admin_social_links")
    return render(request, "admin_panel/social_links.html", {
        "lang": lang, "items": items, "page_title": "Social Links",
        "bulk": bulk_menu(request, "social_links"),
    })


# ──────────────────────── NAVIGATION ────────────────────────
@login_required(login_url="/accounts/login/")
def navigation_view(request):
    lang = get_lang(request)
    items = Navigation.objects.filter(parent=None)
    all_items = Navigation.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "navigation")
        if action == "add":
            parent_id = request.POST.get("parent")
            parent = Navigation.objects.filter(pk=parent_id).first() if parent_id else None
            Navigation.objects.create(
                title_en=request.POST.get("title_en", ""),
                title_fa=request.POST.get("title_fa", ""),
                title_ar=request.POST.get("title_ar", ""),
                url=request.POST.get("url", "#"),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
                parent=parent,
            )
            messages.success(request, say(request, "Navigation item added!", "آیتم منو اضافه شد!", "تمت إضافة عنصر القائمة!"))
        elif action == "delete":
            pk = request.POST.get("pk")
            Navigation.objects.filter(pk=pk).delete()
            messages.success(request, say(request, "Navigation item deleted!", "آیتم منو حذف شد!", "تم حذف عنصر القائمة!"))
        elif action == "edit":
            pk = request.POST.get("pk")
            obj = get_object_or_404(Navigation, pk=pk)
            obj.title_en = request.POST.get("title_en", obj.title_en)
            obj.title_fa = request.POST.get("title_fa", obj.title_fa)
            obj.title_ar = request.POST.get("title_ar", obj.title_ar)
            obj.url = request.POST.get("url", obj.url)
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            parent_id = request.POST.get("parent")
            obj.parent = Navigation.objects.filter(pk=parent_id).first() if parent_id else None
            obj.save()
            messages.success(request, say(request, "Navigation item updated!", "آیتم منو به‌روزرسانی شد!", "تم تحديث عنصر القائمة!"))
        return redirect("admin_navigation")
    return render(request, "admin_panel/navigation.html", {
        "lang": lang, "items": items, "all_items": all_items, "page_title": "Navigation",
        "bulk": bulk_menu(request, "navigation"),
    })


# ──────────────────────── HERO SECTIONS ────────────────────────
def hero_page_options():
    """Every page that can own a hero, in the order the Add form lists them.

    A hero is looked up by ``page``: the four routed pages by their fixed key,
    a CMS page by its slug, and ``custom`` as the catch-all.  Only pages that
    actually exist are offered, so the dropdown can never suggest a hero for a
    page that does not exist (which would simply never be displayed).
    """
    options = [
        {"value": value, "label": label, "kind": "route", "inactive": False}
        for value, label in HeroSection.ROUTED_PAGES
    ]
    for page in Page.objects.order_by("title_en"):
        options.append({
            "value": page.slug,
            "label": f"{page.title_en} (/page/{page.slug}/)",
            "kind": "cms",
            "inactive": not page.is_active,
        })
    value, label = HeroSection.FALLBACK_PAGE
    options.append({"value": value, "label": label, "kind": "fallback", "inactive": False})
    return options


@login_required(login_url="/accounts/login/")
def hero_sections_view(request):
    lang = get_lang(request)
    items = HeroSection.objects.all()

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "hero_sections")
        if action == "edit":
            pk = request.POST.get("pk")
            obj = get_object_or_404(HeroSection, pk=pk)
            obj.heading_en = request.POST.get("heading_en", obj.heading_en)
            obj.heading_fa = request.POST.get("heading_fa", obj.heading_fa)
            obj.heading_ar = request.POST.get("heading_ar", obj.heading_ar)
            obj.subheading_en = request.POST.get("subheading_en", obj.subheading_en)
            obj.subheading_fa = request.POST.get("subheading_fa", obj.subheading_fa)
            obj.subheading_ar = request.POST.get("subheading_ar", obj.subheading_ar)
            obj.cta_text_en = request.POST.get("cta_text_en", obj.cta_text_en)
            obj.cta_text_fa = request.POST.get("cta_text_fa", obj.cta_text_fa)
            obj.cta_text_ar = request.POST.get("cta_text_ar", obj.cta_text_ar)
            obj.cta_url = request.POST.get("cta_url", obj.cta_url)
            obj.heading_font_size = max(12, min(200, safe_int(
                request.POST.get("heading_font_size"), obj.heading_font_size or 85)))
            obj.subheading_font_size = max(12, min(160, safe_int(
                request.POST.get("subheading_font_size"), obj.subheading_font_size or 53)))
            obj.is_active = "is_active" in request.POST
            if request.FILES.get("background_image"):
                obj.background_image = request.FILES["background_image"]
            obj.save()
            messages.success(request, say(request, "Hero section updated!", "بنر به‌روزرسانی شد!", "تم تحديث البانر!"))
        elif action == "add":
            page = (request.POST.get("page") or "").strip()
            allowed = {option["value"] for option in hero_page_options()}
            if page not in allowed:
                # A hero for a page that does not exist would never be shown, so
                # refuse it instead of storing a row nobody can ever see.
                messages.error(request, say(
                    request,
                    "That page does not exist, so its hero would never be displayed. "
                    "Create the page under «Pages» first, or pick «Other / Custom Page».",
                    "این صفحه وجود ندارد، پس بنر آن هرگز نمایش داده نمی‌شود. ابتدا صفحه را در بخش «صفحات» بسازید، یا «سایر / صفحه سفارشی» را انتخاب کنید.",
                    "هذه الصفحة غير موجودة، لذا لن يظهر بانرها أبدًا. أنشئ الصفحة أولًا في «الصفحات» أو اختر «أخرى / صفحة مخصصة».",
                ))
                return redirect("admin_hero_sections")

            # `page` is unique, so a second hero for the same page used to raise
            # an IntegrityError.  Point the editor at the existing row instead.
            existing = HeroSection.objects.filter(page=page).first()
            if existing:
                label = existing.get_page_label()
                messages.error(request, say(
                    request,
                    f"A hero section for «{label}» already exists — edit that row instead "
                    f"(or pick a different page).",
                    f"برای صفحه «{label}» از قبل بنر وجود دارد — همان ردیف را ویرایش کنید "
                    f"(یا صفحه دیگری را انتخاب کنید).",
                    f"يوجد بانر لصفحة «{label}» بالفعل — حرّر ذلك الصف بدلًا من ذلك "
                    f"(أو اختر صفحة أخرى).",
                ))
                return redirect("admin_hero_sections")

            hero = HeroSection(
                page=page,
                heading_en=request.POST.get("heading_en", ""),
                heading_fa=request.POST.get("heading_fa", ""),
                heading_ar=request.POST.get("heading_ar", ""),
                subheading_en=request.POST.get("subheading_en", ""),
                subheading_fa=request.POST.get("subheading_fa", ""),
                subheading_ar=request.POST.get("subheading_ar", ""),
                cta_text_en=request.POST.get("cta_text_en", ""),
                cta_text_fa=request.POST.get("cta_text_fa", ""),
                cta_text_ar=request.POST.get("cta_text_ar", ""),
                cta_url=request.POST.get("cta_url", "#"),
                heading_font_size=max(12, min(200, safe_int(
                    request.POST.get("heading_font_size"), 85))),
                subheading_font_size=max(12, min(160, safe_int(
                    request.POST.get("subheading_font_size"), 53))),
                is_active="is_active" in request.POST,
            )
            if request.FILES.get("background_image"):
                hero.background_image = request.FILES["background_image"]
            try:
                hero.save()
            except IntegrityError:
                # Last-resort guard (race between two editors/tabs).
                messages.error(request, say(
                    request,
                    "That page already has a hero section. Edit the existing row instead.",
                    "این صفحه از قبل بنر دارد. ردیف موجود را ویرایش کنید.",
                    "هذه الصفحة لديها بانر بالفعل. حرّر الصف الموجود.",
                ))
                return redirect("admin_hero_sections")
            messages.success(request, say(request, "Hero section added!", "بنر اضافه شد!", "تمت إضافة البانر!"))
        elif action == "delete":
            pk = request.POST.get("pk")
            HeroSection.objects.filter(pk=pk).delete()
            messages.success(request, say(request, "Hero section deleted!", "بنر حذف شد!", "تم حذف البانر!"))
        return redirect("admin_hero_sections")

    # Mark the options that already have a hero (the template disables them) and
    # flag rows whose page has since been deleted, so they can be cleaned up.
    heroes = {hero.page: hero for hero in items}
    taken_pages = []
    for option in hero_page_options():
        option = dict(option)
        option["hero"] = heroes.get(option["value"])
        taken_pages.append(option)
    for item in items:
        item.ui_missing_page = not item.page_exists

    return render(request, "admin_panel/hero_sections.html", {
        "lang": lang, "items": items, "page_title": "Hero Sections",
        "taken_pages": taken_pages,
        "bulk": bulk_menu(request, "hero_sections"),
    })


# ──────────────────────── SERVICES ────────────────────────
@login_required(login_url="/accounts/login/")
def services_view(request):
    lang = get_lang(request)
    items = Service.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "services")
        if action == "add":
            svc = Service(
                title_en=request.POST.get("title_en", ""),
                title_fa=request.POST.get("title_fa", ""),
                title_ar=request.POST.get("title_ar", ""),
                description_en=request.POST.get("description_en", ""),
                description_fa=request.POST.get("description_fa", ""),
                description_ar=request.POST.get("description_ar", ""),
                icon=request.POST.get("icon", "gear"),
                custom_svg=request.POST.get("custom_svg", ""),
                url=request.POST.get("url", "").strip(),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
            )
            if request.FILES.get("image"):
                svc.image = request.FILES["image"]
            if request.FILES.get("custom_icon"):
                svc.custom_icon = request.FILES["custom_icon"]
            svc.save()
            messages.success(request, say(request, "Service added!", "خدمت اضافه شد!", "تمت إضافة الخدمة!"))
        elif action == "delete":
            pk = request.POST.get("pk")
            Service.objects.filter(pk=pk).delete()
            messages.success(request, say(request, "Service deleted!", "خدمت حذف شد!", "تم حذف الخدمة!"))
        elif action == "edit":
            pk = request.POST.get("pk")
            obj = get_object_or_404(Service, pk=pk)
            obj.title_en = request.POST.get("title_en", obj.title_en)
            obj.title_fa = request.POST.get("title_fa", obj.title_fa)
            obj.title_ar = request.POST.get("title_ar", obj.title_ar)
            obj.description_en = request.POST.get("description_en", obj.description_en)
            obj.description_fa = request.POST.get("description_fa", obj.description_fa)
            obj.description_ar = request.POST.get("description_ar", obj.description_ar)
            obj.icon = request.POST.get("icon", obj.icon)
            obj.custom_svg = request.POST.get("custom_svg", obj.custom_svg)
            obj.url = request.POST.get("url", obj.url).strip()
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            if request.FILES.get("image"):
                obj.image = request.FILES["image"]
            if request.FILES.get("custom_icon"):
                obj.custom_icon = request.FILES["custom_icon"]
            obj.save()
            messages.success(request, say(request, "Service updated!", "خدمت به‌روزرسانی شد!", "تم تحديث الخدمة!"))
        return redirect("admin_services")
    return render(request, "admin_panel/services.html", {
        "lang": lang, "items": items, "page_title": "Services",
        "bulk": bulk_menu(request, "services"),
    })


# ──────────────────────── ABOUT ────────────────────────
@login_required(login_url="/accounts/login/")
def about_view(request):
    lang = get_lang(request)
    obj = AboutSection.objects.first()
    if not obj:
        obj = AboutSection.objects.create(
            title_en="About Us", title_fa="درباره ما", title_ar="من نحن",
            content_en="About content", content_fa="محتوای درباره ما", content_ar="محتوى من نحن"
        )
    if request.method == "POST":
        obj.title_en = request.POST.get("title_en", obj.title_en)
        obj.title_fa = request.POST.get("title_fa", obj.title_fa)
        obj.title_ar = request.POST.get("title_ar", obj.title_ar)
        obj.content_en = request.POST.get("content_en", obj.content_en)
        obj.content_fa = request.POST.get("content_fa", obj.content_fa)
        obj.content_ar = request.POST.get("content_ar", obj.content_ar)
        obj.who_we_are_en = request.POST.get("who_we_are_en", obj.who_we_are_en)
        obj.who_we_are_fa = request.POST.get("who_we_are_fa", obj.who_we_are_fa)
        obj.who_we_are_ar = request.POST.get("who_we_are_ar", obj.who_we_are_ar)
        obj.we_are_expert_en = request.POST.get("we_are_expert_en", obj.we_are_expert_en)
        obj.we_are_expert_fa = request.POST.get("we_are_expert_fa", obj.we_are_expert_fa)
        obj.we_are_expert_ar = request.POST.get("we_are_expert_ar", obj.we_are_expert_ar)
        obj.why_choose_us_title_en = request.POST.get("why_choose_us_title_en", obj.why_choose_us_title_en)
        obj.why_choose_us_title_fa = request.POST.get("why_choose_us_title_fa", obj.why_choose_us_title_fa)
        obj.why_choose_us_title_ar = request.POST.get("why_choose_us_title_ar", obj.why_choose_us_title_ar)
        obj.why_choose_us_content_en = request.POST.get("why_choose_us_content_en", obj.why_choose_us_content_en)
        obj.why_choose_us_content_fa = request.POST.get("why_choose_us_content_fa", obj.why_choose_us_content_fa)
        obj.why_choose_us_content_ar = request.POST.get("why_choose_us_content_ar", obj.why_choose_us_content_ar)
        obj.cta_text_en = request.POST.get("cta_text_en", obj.cta_text_en)
        obj.cta_text_fa = request.POST.get("cta_text_fa", obj.cta_text_fa)
        obj.cta_text_ar = request.POST.get("cta_text_ar", obj.cta_text_ar)
        obj.cta_url = request.POST.get("cta_url", obj.cta_url)
        obj.is_active = "is_active" in request.POST
        if request.FILES.get("image"):
            obj.image = request.FILES["image"]
        if request.FILES.get("why_choose_us_image"):
            obj.why_choose_us_image = request.FILES["why_choose_us_image"]
        obj.save()
        messages.success(request, say(request, "About section saved!", "بخش درباره ما ذخیره شد!", "تم حفظ قسم «من نحن»!"))
        return redirect("admin_about")
    return render(request, "admin_panel/about.html", {"lang": lang, "obj": obj, "page_title": "About Section"})


# ──────────────────────── STAT COUNTERS ────────────────────────
@login_required(login_url="/accounts/login/")
def stat_counters_view(request):
    lang = get_lang(request)
    items = StatCounter.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "stat_counters")
        if action == "add":
            StatCounter.objects.create(
                label_en=request.POST.get("label_en", ""),
                label_fa=request.POST.get("label_fa", ""),
                label_ar=request.POST.get("label_ar", ""),
                value=safe_int(request.POST.get("value", 0)),
                icon_class=request.POST.get("icon_class", ""),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
            )
            messages.success(request, say(request, "Counter added!", "شمارنده اضافه شد!", "تمت إضافة العداد!"))
        elif action == "delete":
            StatCounter.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Counter deleted!", "شمارنده حذف شد!", "تم حذف العداد!"))
        elif action == "edit":
            obj = get_object_or_404(StatCounter, pk=request.POST.get("pk"))
            obj.label_en = request.POST.get("label_en", obj.label_en)
            obj.label_fa = request.POST.get("label_fa", obj.label_fa)
            obj.label_ar = request.POST.get("label_ar", obj.label_ar)
            obj.value = safe_int(request.POST.get("value", obj.value))
            obj.icon_class = request.POST.get("icon_class", obj.icon_class)
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            obj.save()
            messages.success(request, say(request, "Counter updated!", "شمارنده به‌روزرسانی شد!", "تم تحديث العداد!"))
        return redirect("admin_stat_counters")
    return render(request, "admin_panel/stat_counters.html", {
        "lang": lang, "items": items, "page_title": "Stat Counters",
        "bulk": bulk_menu(request, "stat_counters"),
    })


# ──────────────────────── FEATURES ────────────────────────
@login_required(login_url="/accounts/login/")
def features_view(request):
    lang = get_lang(request)
    items = Feature.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "features")
        if action == "add":
            obj = Feature.objects.create(
                title_en=request.POST.get("title_en", ""),
                title_fa=request.POST.get("title_fa", ""),
                title_ar=request.POST.get("title_ar", ""),
                description_en=request.POST.get("description_en", ""),
                description_fa=request.POST.get("description_fa", ""),
                description_ar=request.POST.get("description_ar", ""),
                icon=request.POST.get("icon", ""),
                custom_svg=request.POST.get("custom_svg", ""),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
            )
            if request.FILES.get("custom_icon"):
                obj.custom_icon = request.FILES["custom_icon"]
                obj.save()
            messages.success(request, say(request, "Feature added!", "ویژگی اضافه شد!", "تمت إضافة الميزة!"))
        elif action == "delete":
            Feature.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Feature deleted!", "ویژگی حذف شد!", "تم حذف الميزة!"))
        elif action == "edit":
            obj = get_object_or_404(Feature, pk=request.POST.get("pk"))
            obj.title_en = request.POST.get("title_en", obj.title_en)
            obj.title_fa = request.POST.get("title_fa", obj.title_fa)
            obj.title_ar = request.POST.get("title_ar", obj.title_ar)
            obj.description_en = request.POST.get("description_en", obj.description_en)
            obj.description_fa = request.POST.get("description_fa", obj.description_fa)
            obj.description_ar = request.POST.get("description_ar", obj.description_ar)
            obj.icon = request.POST.get("icon", obj.icon)
            obj.custom_svg = request.POST.get("custom_svg", obj.custom_svg)
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            if request.FILES.get("custom_icon"):
                obj.custom_icon = request.FILES["custom_icon"]
            elif "remove_custom_icon" in request.POST:
                obj.custom_icon = None
            obj.save()
            messages.success(request, say(request, "Feature updated!", "ویژگی به‌روزرسانی شد!", "تم تحديث الميزة!"))
        return redirect("admin_features")
    return render(request, "admin_panel/features.html", {
        "lang": lang, "items": items, "page_title": "Features",
        "icon_choices": Feature.ICON_CHOICES,
        "icon_library": ICON_LIBRARY,
        "bulk": bulk_menu(request, "features"),
    })


# ──────────────────────── PRICING ────────────────────────
@login_required(login_url="/accounts/login/")
def pricing_view(request):
    lang = get_lang(request)
    items = PricingPlan.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "pricing")
        if action == "add":
            PricingPlan.objects.create(
                name_en=request.POST.get("name_en", ""),
                name_fa=request.POST.get("name_fa", ""),
                name_ar=request.POST.get("name_ar", ""),
                description_en=request.POST.get("description_en", ""),
                description_fa=request.POST.get("description_fa", ""),
                description_ar=request.POST.get("description_ar", ""),
                price_text_en=request.POST.get("price_text_en", "").strip(),
                price_text_fa=request.POST.get("price_text_fa", "").strip(),
                price_text_ar=request.POST.get("price_text_ar", "").strip(),
                # Free-text price is the only source of truth now.
                price=None, currency="", cents="",
                is_popular="is_popular" in request.POST,
                button_text_en=request.POST.get("button_text_en", "Buy"),
                button_text_fa=request.POST.get("button_text_fa", "خرید"),
                button_text_ar=request.POST.get("button_text_ar", "اشترِ"),
                button_url=request.POST.get("button_url", "#"),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
            )
            messages.success(request, say(request, "Pricing plan added!", "طرح قیمت‌گذاری اضافه شد!", "تمت إضافة الخطة!"))
        elif action == "delete":
            PricingPlan.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Pricing plan deleted!", "طرح قیمت‌گذاری حذف شد!", "تم حذف الخطة!"))
        elif action == "edit":
            obj = get_object_or_404(PricingPlan, pk=request.POST.get("pk"))
            obj.name_en = request.POST.get("name_en", obj.name_en)
            obj.name_fa = request.POST.get("name_fa", obj.name_fa)
            obj.name_ar = request.POST.get("name_ar", obj.name_ar)
            obj.description_en = request.POST.get("description_en", obj.description_en)
            obj.description_fa = request.POST.get("description_fa", obj.description_fa)
            obj.description_ar = request.POST.get("description_ar", obj.description_ar)
            obj.price_text_en = request.POST.get("price_text_en", obj.price_text_en).strip()
            obj.price_text_fa = request.POST.get("price_text_fa", obj.price_text_fa).strip()
            obj.price_text_ar = request.POST.get("price_text_ar", obj.price_text_ar).strip()
            # Drop legacy numeric fields so an emptied text line stays empty.
            obj.price = None
            obj.currency = ""
            obj.cents = ""
            obj.is_popular = "is_popular" in request.POST
            obj.button_text_en = request.POST.get("button_text_en", obj.button_text_en)
            obj.button_text_fa = request.POST.get("button_text_fa", obj.button_text_fa)
            obj.button_text_ar = request.POST.get("button_text_ar", obj.button_text_ar)
            obj.button_url = request.POST.get("button_url", obj.button_url)
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            obj.save()
            messages.success(request, say(request, "Pricing plan updated!", "طرح قیمت‌گذاری به‌روزرسانی شد!", "تم تحديث الخطة!"))
        return redirect("admin_pricing")
    return render(request, "admin_panel/pricing.html", {
        "lang": lang, "items": items, "page_title": "Pricing Plans",
        "bulk": bulk_menu(request, "pricing"),
    })


# ──────────────────────── TESTIMONIALS ────────────────────────
@login_required(login_url="/accounts/login/")
def testimonials_view(request):
    lang = get_lang(request)
    items = Testimonial.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "testimonials")
        if action == "add":
            Testimonial.objects.create(
                quote_en=request.POST.get("quote_en", ""),
                quote_fa=request.POST.get("quote_fa", ""),
                quote_ar=request.POST.get("quote_ar", ""),
                author_name=request.POST.get("author_name", ""),
                author_role_en=request.POST.get("author_role_en", ""),
                author_role_fa=request.POST.get("author_role_fa", ""),
                author_role_ar=request.POST.get("author_role_ar", ""),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
            )
            messages.success(request, say(request, "Testimonial added!", "نظر اضافه شد!", "تمت إضافة الشهادة!"))
        elif action == "delete":
            Testimonial.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Testimonial deleted!", "نظر حذف شد!", "تم حذف الشهادة!"))
        elif action == "edit":
            obj = get_object_or_404(Testimonial, pk=request.POST.get("pk"))
            obj.quote_en = request.POST.get("quote_en", obj.quote_en)
            obj.quote_fa = request.POST.get("quote_fa", obj.quote_fa)
            obj.quote_ar = request.POST.get("quote_ar", obj.quote_ar)
            obj.author_name = request.POST.get("author_name", obj.author_name)
            obj.author_role_en = request.POST.get("author_role_en", obj.author_role_en)
            obj.author_role_fa = request.POST.get("author_role_fa", obj.author_role_fa)
            obj.author_role_ar = request.POST.get("author_role_ar", obj.author_role_ar)
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            if request.FILES.get("author_image"):
                obj.author_image = request.FILES["author_image"]
            obj.save()
            messages.success(request, say(request, "Testimonial updated!", "نظر به‌روزرسانی شد!", "تم تحديث الشهادة!"))
        return redirect("admin_testimonials")
    return render(request, "admin_panel/testimonials.html", {
        "lang": lang, "items": items, "page_title": "Testimonials",
        "bulk": bulk_menu(request, "testimonials"),
    })


# ──────────────────────── TEAM ────────────────────────
@login_required(login_url="/accounts/login/")
def team_view(request):
    lang = get_lang(request)
    items = TeamMember.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "team")
        if action == "add":
            TeamMember.objects.create(
                name=request.POST.get("name", ""),
                position_en=request.POST.get("position_en", ""),
                position_fa=request.POST.get("position_fa", ""),
                position_ar=request.POST.get("position_ar", ""),
                bio_en=request.POST.get("bio_en", ""),
                bio_fa=request.POST.get("bio_fa", ""),
                bio_ar=request.POST.get("bio_ar", ""),
                is_active="is_active" in request.POST,
                order=safe_int(request.POST.get("order", 0)),
            )
            messages.success(request, say(request, "Team member added!", "عضو تیم اضافه شد!", "تمت إضافة عضو الفريق!"))
        elif action == "delete":
            TeamMember.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Team member deleted!", "عضو تیم حذف شد!", "تم حذف عضو الفريق!"))
        elif action == "edit":
            obj = get_object_or_404(TeamMember, pk=request.POST.get("pk"))
            obj.name = request.POST.get("name", obj.name)
            obj.position_en = request.POST.get("position_en", obj.position_en)
            obj.position_fa = request.POST.get("position_fa", obj.position_fa)
            obj.position_ar = request.POST.get("position_ar", obj.position_ar)
            obj.bio_en = request.POST.get("bio_en", obj.bio_en)
            obj.bio_fa = request.POST.get("bio_fa", obj.bio_fa)
            obj.bio_ar = request.POST.get("bio_ar", obj.bio_ar)
            obj.is_active = "is_active" in request.POST
            obj.order = safe_int(request.POST.get("order", 0))
            if request.FILES.get("image"):
                obj.image = request.FILES["image"]
            if request.FILES.get("photo_square"):
                obj.photo_square = request.FILES["photo_square"]
            obj.save()
            messages.success(request, say(request, "Team member updated!", "عضو تیم به‌روزرسانی شد!", "تم تحديث عضو الفريق!"))
        return redirect("admin_team")
    return render(request, "admin_panel/team.html", {
        "lang": lang, "items": items, "page_title": "Team Members",
        "bulk": bulk_menu(request, "team"),
    })


# ──────────────────────── EVENT COUNTDOWN ────────────────────────
@login_required(login_url="/accounts/login/")
def event_countdown_view(request):
    lang = get_lang(request)
    obj = EventCountdown.objects.first()
    if request.method == "POST":
        event_date_str = request.POST.get("event_date", "").strip()
        if not event_date_str:
            messages.error(request, say(request, "Event date is required.", "تاریخ رویداد الزامی است.", "تاريخ الحدث مطلوب."))
            return redirect("admin_event_countdown")
        from django.utils.dateparse import parse_datetime
        from django.utils.timezone import make_aware, is_aware
        parsed_date = parse_datetime(event_date_str)
        if parsed_date is None:
            messages.error(request, say(
                request,
                "Invalid event date format. Use YYYY-MM-DD HH:MM.",
                "قالب تاریخ رویداد نامعتبر است. از YYYY-MM-DD HH:MM استفاده کنید.",
                "صيغة تاريخ الحدث غير صحيحة. استخدم YYYY-MM-DD HH:MM.",
            ))
            return redirect("admin_event_countdown")
        if not is_aware(parsed_date):
            parsed_date = make_aware(parsed_date)
        if not obj:
            obj = EventCountdown.objects.create(
                event_date=parsed_date,
            )
        obj.event_date = parsed_date
        obj.ended_message_en = request.POST.get("ended_message_en", obj.ended_message_en)
        obj.ended_message_fa = request.POST.get("ended_message_fa", obj.ended_message_fa)
        obj.ended_message_ar = request.POST.get("ended_message_ar", obj.ended_message_ar)
        obj.cta_text_en = request.POST.get("cta_text_en", obj.cta_text_en)
        obj.cta_text_fa = request.POST.get("cta_text_fa", obj.cta_text_fa)
        obj.cta_text_ar = request.POST.get("cta_text_ar", obj.cta_text_ar)
        obj.cta_url = request.POST.get("cta_url", obj.cta_url)
        obj.image_position = request.POST.get("image_position", obj.image_position or "right")
        obj.image_alt_en = request.POST.get("image_alt_en", obj.image_alt_en)
        obj.image_alt_fa = request.POST.get("image_alt_fa", obj.image_alt_fa)
        obj.image_alt_ar = request.POST.get("image_alt_ar", obj.image_alt_ar)
        if request.FILES.get("image"):
            obj.image = request.FILES["image"]
        elif "remove_image" in request.POST:
            obj.image = None
        obj.is_active = "is_active" in request.POST
        obj.save()
        messages.success(request, say(
            request,
            "Home intro block saved!",
            "بلاک معرفی زیر هیرو ذخیره شد!",
            "تم حفظ كتلة المقدمة أسفل البانر!",
        ))
        return redirect("admin_event_countdown")
    return render(request, "admin_panel/event_countdown.html", {
        "lang": lang, "obj": obj, "page_title": "Home Intro",
        "palette": COLOR_PALETTE,
        "section_style": get_sections(create_missing=True).get("countdown"),
    })


# ──────────────────────── HOME SECTIONS ────────────────────────
@login_required(login_url="/accounts/login/")
def home_sections_view(request):
    lang = get_lang(request)
    # Always expose both homepage picture slots so editors can upload the
    # Why-section image without hunting for a missing row.
    for section_type, defaults in (
        ("home_about", {
            "cta_text_en": "Read More", "cta_text_fa": "بیشتر بخوانید",
            "cta_text_ar": "اقرأ المزيد", "cta_url": "/about/",
        }),
        ("home_why", {}),
    ):
        HomeSection.objects.get_or_create(section_type=section_type, defaults={
            **defaults, "is_active": True,
        })
    items = HomeSection.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "home_sections")
        if action == "edit":
            pk = request.POST.get("pk")
            obj = get_object_or_404(HomeSection, pk=pk)
            # The block's headings are edited on the Sections page, so only its
            # own settings are written here.
            obj.cta_text_en = request.POST.get("cta_text_en", obj.cta_text_en)
            obj.cta_text_fa = request.POST.get("cta_text_fa", obj.cta_text_fa)
            obj.cta_text_ar = request.POST.get("cta_text_ar", obj.cta_text_ar)
            obj.cta_url = request.POST.get("cta_url", obj.cta_url)
            obj.is_active = "is_active" in request.POST
            if request.FILES.get("image"):
                obj.image = request.FILES["image"]
            elif "remove_image" in request.POST:
                obj.image = None
            obj.save()
            messages.success(request, say(request, "Home section updated!", "بخش صفحه اصلی به‌روزرسانی شد!", "تم تحديث قسم الصفحة الرئيسية!"))
        return redirect("admin_home_sections")
    for item in items:
        # Hide the inputs the homepage never renders (see HOME_SECTION_TEXT_FIELDS).
        item.ui_text_fields = HOME_SECTION_TEXT_FIELDS.get(
            item.section_type, DEFAULT_HOME_SECTION_TEXT_FIELDS)
    return render(request, "admin_panel/home_sections.html", {
        "lang": lang, "items": items, "page_title": "Home Sections",
        "bulk": bulk_menu(request, "home_sections"),
    })


# ──────────────────────── SECTION APPEARANCE ────────────────────────
#: Heading slots a section can expose, in the order they appear in the form.
SECTION_TEXT_FIELDS = ("subheading", "title", "subtitle")
ALL_SECTION_TEXT_FIELDS = SECTION_TEXT_FIELDS

#: Which controls each section offers in the dashboard, so the form never
#: shows a colour field or a heading input that the section cannot render.
#:
#: ``text_fields`` lists only the heading slots the frontend actually prints for
#: that section — verified against templates/frontend/**.  A section without a
#: slot here must not offer the input, otherwise editors type text that never
#: appears on the site.
#:
#: This page is the single place for every section's Subheading / Title /
#: Description; settings that only one section has (the countdown date, image
#: and CTA, or a home block's picture) stay on that section's own page.
SECTION_FEATURES = {
    # Only the countdown block still prints dashboard headings on the public
    # site.  The six Rev 1.2 pages render approved copy from core/content.py,
    # so their heading inputs stay hidden and cannot mislead an editor.
    "countdown": {"headings": True, "cards": False, "background": True, "icon": "ph-buildings",
                  "text_fields": SECTION_TEXT_FIELDS},
    "pricing": {"headings": False, "cards": True, "background": True, "icon": "ph-currency-dollar",
                "text_fields": ()},
    "features": {"headings": False, "cards": True, "background": True, "icon": "ph-star",
                 "text_fields": ()},
    "testimonials": {"headings": False, "cards": True, "background": True, "icon": "ph-quotes",
                     "text_fields": ()},
    "why": {"headings": False, "cards": False, "background": True, "icon": "ph-question",
            "text_fields": ()},
    "team": {"headings": False, "cards": False, "background": True, "icon": "ph-users",
             "text_fields": ()},
    "services": {"headings": False, "cards": True, "background": True, "icon": "ph-wrench",
                 "text_fields": ()},
    "about_home": {"headings": False, "cards": False, "background": True, "icon": "ph-buildings",
                   "text_fields": ()},
    "newsletter": {"headings": False, "cards": False, "background": True, "icon": "ph-megaphone",
                   "text_fields": ()},
}

#: Which text fields a home block still owns.  Every heading lives on the
#: Sections page now, so only the About block's button is left here.
HOME_SECTION_TEXT_FIELDS = {
    "home_about": ("cta_text",),
    "home_why": (),
}
DEFAULT_HOME_SECTION_TEXT_FIELDS = ("cta_text",)


@login_required(login_url="/accounts/login/")
def sections_view(request):
    """Edit the background/colours and headings of every homepage section."""
    lang = get_lang(request)
    get_sections(create_missing=True)  # make sure every section has a row

    if request.method == "POST":
        action = request.POST.get("action", "")

        # The bulk toolbar posts `action=bulk` with `pks` and no `pk`, so this
        # must be handled before the per-row lookup below.
        if action == "bulk":
            return run_bulk_action(request, "sections")

        obj = get_object_or_404(SectionStyle, pk=request.POST.get("pk"))

        if action == "edit":
            # Only write the heading slots this section actually renders; the
            # others have no input in the form, so their stored value is left
            # alone rather than being blanked on every save.
            allowed = SECTION_FEATURES.get(obj.section, {}).get(
                "text_fields", SECTION_TEXT_FIELDS)
            for prefix in SECTION_TEXT_FIELDS:
                if prefix not in allowed:
                    continue
                for lang_code in ("en", "fa", "ar"):
                    field = f"{prefix}_{lang_code}"
                    setattr(obj, field, request.POST.get(field, getattr(obj, field)))

            obj.background_color = safe_css_color(request.POST.get("background_color"))
            obj.overlay_color = safe_css_color(request.POST.get("overlay_color"))
            obj.overlay_opacity = max(0, min(100, safe_int(request.POST.get("overlay_opacity", 0))))
            obj.text_color = safe_css_color(request.POST.get("text_color"))
            obj.heading_color = safe_css_color(request.POST.get("heading_color"))
            obj.card_background = safe_css_color(request.POST.get("card_background"))
            obj.card_text_color = safe_css_color(request.POST.get("card_text_color"))
            obj.show_pattern = "show_pattern" in request.POST
            obj.item_limit = max(0, safe_int(request.POST.get("item_limit", 0)))
            obj.is_active = "is_active" in request.POST

            if request.FILES.get("background_image"):
                obj.background_image = request.FILES["background_image"]
                # A seeded 92% purple overlay used to hide newly uploaded
                # backgrounds completely — drop it to a readable tint.
                if (obj.overlay_opacity or 0) >= 70:
                    obj.overlay_opacity = 35
            elif "remove_background_image" in request.POST:
                obj.background_image = None

            obj.save()
            messages.success(request, say(
                request,
                "Section appearance saved!",
                "ظاهر بخش ذخیره شد!",
                "تم حفظ مظهر القسم!",
            ))
        elif action == "reset":
            obj.subheading_en = obj.subheading_fa = obj.subheading_ar = ""
            obj.title_en = obj.title_fa = obj.title_ar = ""
            obj.subtitle_en = obj.subtitle_fa = obj.subtitle_ar = ""
            obj.background_color = obj.overlay_color = ""
            obj.text_color = obj.heading_color = ""
            obj.card_background = obj.card_text_color = ""
            obj.overlay_opacity = 0
            obj.background_image = None
            obj.save()
            messages.success(request, say(
                request,
                "Section reset to the theme default.",
                "بخش به حالت پیش‌فرض قالب بازگشت.",
                "تمت إعادة القسم إلى الوضع الافتراضي.",
            ))
        return redirect("admin_sections")

    items = list(get_sections(create_missing=True).values())
    items.sort(key=lambda style: SECTION_KEYS.index(style.section)
               if style.section in SECTION_KEYS else len(SECTION_KEYS))
    for style in items:
        opts = SECTION_FEATURES.get(style.section, {})
        style.ui_cards = bool(opts.get("cards"))
        style.ui_headings = bool(opts.get("headings", False))
        style.ui_icon = opts.get("icon", "ph-square")
        # Only these heading slots reach the website; the form hides the rest.
        style.ui_text_fields = opts.get("text_fields", ())

    return render(request, "admin_panel/sections.html", {
        "lang": lang,
        "items": items,
        "page_title": "Sections & Backgrounds",
        "palette": COLOR_PALETTE,
        "section_features": SECTION_FEATURES,
        "bulk": bulk_menu(request, "sections"),
    })


# ──────────────────────── MESSAGES ────────────────────────
@login_required(login_url="/accounts/login/")
def messages_view(request):
    lang = get_lang(request)
    items = ContactMessage.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "messages")
        if action == "delete":
            ContactMessage.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Message deleted!", "پیام حذف شد!", "تم حذف الرسالة!"))
        elif action == "mark_read":
            obj = get_object_or_404(ContactMessage, pk=request.POST.get("pk"))
            obj.is_read = True
            obj.save()
            messages.success(request, say(request, "Message marked as read!", "پیام به عنوان خوانده‌شده علامت خورد!", "تم وضع علامة مقروء على الرسالة!"))
        elif action == "mark_replied":
            obj = get_object_or_404(ContactMessage, pk=request.POST.get("pk"))
            obj.is_replied = True
            obj.save()
            messages.success(request, say(request, "Message marked as replied!", "پیام به عنوان پاسخ داده‌شده علامت خورد!", "تم وضع علامة تم الرد على الرسالة!"))
        return redirect("admin_messages")
    return render(request, "admin_panel/messages.html", {
        "lang": lang, "items": items, "page_title": "Contact Messages",
        "bulk": bulk_menu(request, "messages"),
    })


# ──────────────────────── NEWSLETTER ────────────────────────
@login_required(login_url="/accounts/login/")
def newsletter_view(request):
    lang = get_lang(request)
    items = NewsletterSubscriber.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "newsletter")
        if action == "delete":
            NewsletterSubscriber.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Subscriber deleted!", "مشترک حذف شد!", "تم حذف المشترك!"))
        elif action == "toggle":
            obj = get_object_or_404(NewsletterSubscriber, pk=request.POST.get("pk"))
            obj.is_active = not obj.is_active
            obj.save()
            messages.success(request, say(request, "Subscriber status toggled!", "وضعیت مشترک تغییر کرد!", "تم تغيير حالة المشترك!"))
        return redirect("admin_newsletter")
    return render(request, "admin_panel/newsletter.html", {
        "lang": lang, "items": items, "page_title": "Newsletter Subscribers",
        "bulk": bulk_menu(request, "newsletter"),
    })


# ──────────────────────── PAGES (CMS) ────────────────────────
@login_required(login_url="/accounts/login/")
def pages_view(request):
    lang = get_lang(request)
    items = Page.objects.all()
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "bulk":
            return run_bulk_action(request, "pages")
        if action == "add":
            from django.utils.text import slugify
            base_slug = slugify(request.POST.get("title_en", "page")) or "page"
            slug = base_slug
            counter = 1
            while Page.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            Page.objects.create(
                title_en=request.POST.get("title_en", ""),
                title_fa=request.POST.get("title_fa", ""),
                title_ar=request.POST.get("title_ar", ""),
                slug=slug,
                content_en=request.POST.get("content_en", ""),
                content_fa=request.POST.get("content_fa", ""),
                content_ar=request.POST.get("content_ar", ""),
                meta_title_en=request.POST.get("meta_title_en", ""),
                meta_title_fa=request.POST.get("meta_title_fa", ""),
                meta_title_ar=request.POST.get("meta_title_ar", ""),
                meta_description_en=request.POST.get("meta_description_en", ""),
                meta_description_fa=request.POST.get("meta_description_fa", ""),
                meta_description_ar=request.POST.get("meta_description_ar", ""),
                is_active="is_active" in request.POST,
                show_in_menu="show_in_menu" in request.POST,
            )
            messages.success(request, say(request, "Page added!", "صفحه اضافه شد!", "تمت إضافة الصفحة!"))
        elif action == "delete":
            Page.objects.filter(pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Page deleted!", "صفحه حذف شد!", "تم حذف الصفحة!"))
        elif action == "edit":
            obj = get_object_or_404(Page, pk=request.POST.get("pk"))
            obj.title_en = request.POST.get("title_en", obj.title_en)
            obj.title_fa = request.POST.get("title_fa", obj.title_fa)
            obj.title_ar = request.POST.get("title_ar", obj.title_ar)
            obj.content_en = request.POST.get("content_en", obj.content_en)
            obj.content_fa = request.POST.get("content_fa", obj.content_fa)
            obj.content_ar = request.POST.get("content_ar", obj.content_ar)
            obj.meta_title_en = request.POST.get("meta_title_en", obj.meta_title_en)
            obj.meta_title_fa = request.POST.get("meta_title_fa", obj.meta_title_fa)
            obj.meta_title_ar = request.POST.get("meta_title_ar", obj.meta_title_ar)
            obj.meta_description_en = request.POST.get("meta_description_en", obj.meta_description_en)
            obj.meta_description_fa = request.POST.get("meta_description_fa", obj.meta_description_fa)
            obj.meta_description_ar = request.POST.get("meta_description_ar", obj.meta_description_ar)
            obj.is_active = "is_active" in request.POST
            obj.show_in_menu = "show_in_menu" in request.POST
            obj.save()
            messages.success(request, say(request, "Page updated!", "صفحه به‌روزرسانی شد!", "تم تحديث الصفحة!"))
        return redirect("admin_pages")
    return render(request, "admin_panel/pages.html", {
        "lang": lang, "items": items, "page_title": "CMS Pages",
        "bulk": bulk_menu(request, "pages"),
    })


@login_required(login_url="/accounts/login/")
def message_detail_view(request, pk):
    lang = get_lang(request)
    obj = get_object_or_404(ContactMessage, pk=pk)
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "mark_replied":
            obj.is_replied = True
            obj.is_read = True
            obj.save()
            messages.success(request, say(request, "Message marked as replied!", "پیام به عنوان پاسخ داده‌شده علامت خورد!", "تم وضع علامة تم الرد على الرسالة!"))
        elif action == "mark_read":
            obj.is_read = True
            obj.save()
            messages.success(request, say(request, "Message marked as read!", "پیام به عنوان خوانده‌شده علامت خورد!", "تم وضع علامة مقروء على الرسالة!"))
        elif action == "delete":
            obj.delete()
            messages.success(request, say(request, "Message deleted!", "پیام حذف شد!", "تم حذف الرسالة!"))
            return redirect("admin_messages")
        return redirect("admin_message_detail", pk=pk)
    return render(request, "admin_panel/message_detail.html", {
        "lang": lang, "obj": obj, "page_title": "Message Detail"
    })


# ════════════════════════════════════════════════════════════════════════
#  Inquiry inbox (CRM-lite) — added for the v1.0 handoff
# ════════════════════════════════════════════════════════════════════════

INQUIRY_STATUSES = tuple(value for value, _label in InquirySubmission.STATUS_CHOICES)


@login_required(login_url="/accounts/login/")
def inquiries_view(request):
    """Retrievable inbox for the three website forms."""
    lang = get_lang(request)
    status_filter = request.GET.get("status", "")
    form_filter = request.GET.get("form", "")
    owner_filter = request.GET.get("owner", "").strip()
    search_query = request.GET.get("q", "").strip()
    date_from = request.GET.get("from", "").strip()
    date_to = request.GET.get("to", "").strip()
    items = InquirySubmission.objects.all()
    if search_query:
        from django.db.models import Q
        items = items.filter(
            Q(submission_id__icontains=search_query)
            | Q(name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(company__icontains=search_query)
            | Q(phone__icontains=search_query)
            | Q(message__icontains=search_query)
            | Q(cta_id__icontains=search_query)
            | Q(selected_division__icontains=search_query)
            | Q(scope__icontains=search_query)
        )
    if status_filter in INQUIRY_STATUSES:
        items = items.filter(status=status_filter)
    if form_filter in ("project_discussion", "build_request", "general_contact"):
        items = items.filter(form_type=form_filter)
    if owner_filter:
        items = items.filter(owner__icontains=owner_filter)
    if date_from:
        items = items.filter(created_at__date__gte=date_from)
    if date_to:
        items = items.filter(created_at__date__lte=date_to)

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="inquiries.csv"'
        writer = csv.writer(response)
        writer.writerow([
            "Submission ID", "Received", "Route", "Language", "Status", "Owner",
            "Support Owner", "Name", "Email", "Phone", "Company", "Country",
            "Reason", "Needs", "Divisions", "Services", "Structured Scope",
            "Scope", "Timeline", "Message", "Consent", "Privacy Version", "Source",
            "CTA", "Solution", "Selected Division", "UTM Source", "UTM Medium",
            "UTM Campaign", "Notification Sent", "Notification Error",
        ])
        for row in items:
            scope_items = " | ".join(
                f"{item.get('service_label', item.get('service', ''))}: {item.get('display', item.get('value', ''))}"
                for item in (row.scope_items or []) if isinstance(item, dict)
            )
            writer.writerow([
                row.submission_id, row.created_at.isoformat(), row.form_type,
                row.language, row.status, row.owner, row.support_owner,
                row.name, row.email,
                f"{row.phone_display}", row.company, row.country,
                row.reason, row.needs, row.divisions, row.services, scope_items,
                row.scope, row.timeline, row.message, "yes" if row.consent else "no",
                row.privacy_version, row.source_page, row.cta_id,
                row.selected_solution, row.selected_division,
                row.utm_source, row.utm_medium, row.utm_campaign,
                "yes" if row.notification_sent else "no", row.notification_error,
            ])
        return response

    if request.method == "POST":
        action = request.POST.get("action", "")
        obj = None
        if request.POST.get("pk"):
            obj = get_object_or_404(InquirySubmission, pk=request.POST.get("pk"))
        if action == "delete" and obj:
            obj.delete()
            messages.success(request, say(request, "Inquiry deleted!", "درخواست حذف شد!", "تم حذف الطلب!"))
        elif action == "status" and obj:
            status = request.POST.get("status", "")
            if status in INQUIRY_STATUSES:
                obj.status = status
                obj.save(update_fields=["status", "updated_at"])
                messages.success(request, say(request, "Status updated!", "وضعیت بهروزرسانی شد!", "تم تحديث الحالة!"))
        elif action == "mark_read" and obj:
            obj.is_read = True
            obj.save(update_fields=["is_read", "updated_at"])
        elif action == "mark_replied" and obj:
            obj.is_replied = True
            obj.is_read = True
            obj.save(update_fields=["is_read", "is_replied", "updated_at"])
        elif action == "owner" and obj:
            obj.owner = request.POST.get("owner", "")[:200]
            obj.save(update_fields=["owner", "updated_at"])
            messages.success(request, say(request, "Owner updated!", "مالک بهروزرسانی شد!", "تم تحديث المالك!"))
        return redirect("admin_inquiries")

    return render(request, "admin_panel/inquiries.html", {
        "lang": lang, "items": items, "page_title": "Inquiry Inbox",
        "status_filter": status_filter, "form_filter": form_filter,
        "owner_filter": owner_filter, "search_query": search_query,
        "date_from": date_from, "date_to": date_to,
        "status_choices": InquirySubmission.STATUS_CHOICES,
        "form_choices": InquirySubmission.FORM_TYPES,
        "total_count": InquirySubmission.objects.count(),
        "new_count": InquirySubmission.objects.filter(status__in=("unassigned", "new")).count(),
        "status_counts": [
            (value, label, InquirySubmission.objects.filter(status=value).count())
            for value, label in InquirySubmission.STATUS_CHOICES
        ],
    })


@login_required(login_url="/accounts/login/")
def inquiry_detail_view(request, pk):
    lang = get_lang(request)
    obj = get_object_or_404(InquirySubmission, pk=pk)
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "delete":
            obj.delete()
            messages.success(request, say(request, "Inquiry deleted!", "درخواست حذف شد!", "تم حذف الطلب!"))
            return redirect("admin_inquiries")
        if action == "resend_notification":
            from .views_frontend import _notify_new_inquiry
            _notify_new_inquiry(obj)
            obj.refresh_from_db()
            if obj.notification_sent:
                messages.success(request, say(
                    request,
                    "Notification sent successfully.",
                    "اعلان با موفقیت ارسال شد.",
                    "تم إرسال الإشعار بنجاح.",
                ))
            else:
                messages.warning(request, say(
                    request,
                    "Notification could not be sent; the error is recorded on this inquiry.",
                    "اعلان ارسال نشد؛ خطا روی این درخواست ثبت شد.",
                    "تعذّر إرسال الإشعار؛ الخطأ مسجّل على هذا الطلب.",
                ))
            return redirect("admin_inquiry_detail", pk=pk)
        status = request.POST.get("status", "")
        if status in INQUIRY_STATUSES:
            obj.status = status
        obj.owner = request.POST.get("owner", obj.owner)[:200]
        obj.support_owner = request.POST.get("support_owner", obj.support_owner)[:200]
        obj.notes = request.POST.get("notes", obj.notes)
        obj.is_read = "is_read" in request.POST
        obj.is_replied = "is_replied" in request.POST
        obj.save()
        messages.success(request, say(request, "Inquiry updated!", "درخواست بهروزرسانی شد!", "تم تحديث الطلب!"))
        return redirect("admin_inquiry_detail", pk=pk)
    # Opening a record marks it as read.
    if not obj.is_read:
        obj.is_read = True
        obj.save(update_fields=["is_read", "updated_at"])
    return render(request, "admin_panel/inquiry_detail.html", {
        "lang": lang, "obj": obj, "page_title": "Inquiry Inbox",
        "status_choices": InquirySubmission.STATUS_CHOICES,
        "lang_label": ({"en": "English", "fa": "فارسی", "ar": "العربية"}).get(obj.language, obj.language or "—"),
    })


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
        "seo_languages": SEO_LANGS,
    })


# ════════════════════════════════════════════════════════════════════════
#  Content hub — CRUD for the five new content models
# ════════════════════════════════════════════════════════════════════════

CONTENT_HUB = {
    "solutions": (Solution, "Business Solutions"),
    "work": (WorkItem, "Selected Work"),
    "snapshots": (EngagementSnapshot, "Engagement Snapshots"),
    "industries": (Industry, "Selected Industries"),
    "leadership": (LeadershipRole, "Leadership Roles"),
    "legal": (LegalSection, "Legal Pages"),
    "connect_documents": (CompanyDocument, "Connect Documents"),
    "connect_showreel": (ConnectShowreel, "Connect Showreel"),
}


@login_required(login_url="/accounts/login/")
def content_hub_view(request, key):
    """Generic add / edit / delete for the new trilingual content tables."""
    if key not in CONTENT_HUB:
        from django.http import Http404
        raise Http404("Unknown content type")
    model, title = CONTENT_HUB[key]
    Form = modelform_factory(model, exclude=())
    lang = get_lang(request)

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "delete":
            get_object_or_404(model, pk=request.POST.get("pk")).delete()
            messages.success(request, say(request, "Item deleted!", "مورد حذف شد!", "تم حذف العنصر!"))
        else:
            instance = None
            if action == "edit" and request.POST.get("pk"):
                instance = get_object_or_404(model, pk=request.POST.get("pk"))
            form = Form(request.POST, request.FILES, instance=instance)
            if form.is_valid():
                form.save()
                messages.success(request, say(request, "Saved!", "ذخیره شد!", "تم الحفظ!"))
            else:
                messages.error(request, " | ".join(
                    f"{k}: {', '.join(v)}" for k, v in form.errors.items()
                ))
        return redirect("admin_content_hub", key=key)

    items = list(model.objects.all())
    return render(request, "admin_panel/content_hub.html", {
        "lang": lang, "key": key, "hub_title": title, "page_title": title,
        "items": items,
        "add_form": Form(),
        "edit_forms": [(item, Form(instance=item)) for item in items],
        "hub_menu": [(k, v[1]) for k, v in CONTENT_HUB.items()],
    })
