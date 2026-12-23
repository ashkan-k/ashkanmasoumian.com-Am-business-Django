import logging
from datetime import timedelta
from urllib.parse import urlparse

from django.conf import settings
from django.core.mail import mail_admins
from django.db import DatabaseError, transaction
from django.db.models import Q
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse, FileResponse, Http404
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode
from django.views.decorators.http import require_POST
from django.core.cache import cache
from django.conf import settings as dj_settings

from .models import (
    SiteSettings, SocialLink, Navigation, HeroSection, Service,
    AboutSection, StatCounter, Feature, PricingPlan, Testimonial,
    TeamMember, ContactMessage, NewsletterSubscriber, EventCountdown,
    HomeSection, Page, Solution, WorkItem, EngagementSnapshot,
    Industry, LeadershipRole, InquirySubmission, PageSEO, LegalSection,
    CompanyDocument, ConnectShowreel,
    SUPPORTED_LANGUAGES, get_sections
)
from .forms import INQUIRY_FORMS, SERVICE_CATALOG, SCOPE_CHOICES, SCOPED_SERVICES
from .content import get_copy, localize_form, localize_form_errors

logger = logging.getLogger(__name__)

#: Rev 1.2, correction 03 — social destinations.
#: The Company Profile already approves the LinkedIn showcase page and the
#: WhatsApp business number, so those are published as-is.  The exact
#: Instagram profile is still waiting on the owner's confirmation; while this
#: flag is False the footer omits Instagram rather than linking to a profile
#: that may belong to someone else.  Set it to True once the link is signed
#: off (no other change is needed).
INSTAGRAM_CONFIRMED = True

#: The unconfirmed Instagram handle that older seeds wrote into the database.
LEGACY_INSTAGRAM_HANDLE = "ambusinessintl"

CONNECT_DIVISIONS = [
    {
        "key": "strategy", "anchor": "strategy", "image": "as02.webp",
        "name": ("AM Strategy & Advisory", "استراتژی و مشاوره ای ام", "إي إم للاستراتيجية والاستشارات"),
        "desc": (
            "Market research, business strategy, growth strategy, market entry and go-to-market advisory.",
            "تحقیق بازار، استراتژی کسب‌وکار، استراتژی رشد، ورود به بازار و مشاوره ورود به بازار.",
            "أبحاث السوق، استراتيجية الأعمال، استراتيجية النمو، دخول السوق والاستشارات.",
        ),
    },
    {
        "key": "creative", "anchor": "creative", "image": "as03.webp",
        "name": ("AM Creative Studio", "استودیو خلاقیت ای ام", "إي إم للاستوديو الإبداعي"),
        "desc": (
            "Brand identity, graphic design, photography, videography, reels, motion graphics and company profiles.",
            "هویت برند، طراحی گرافیک، عکاسی، فیلمبرداری، ریلز، موشن گرافیک و پروفایل شرکت.",
            "هوية العلامة، التصميم الجرافيكي، التصوير، الفيديو، الريلز، الموشن جرافيك وملفات الشركة.",
        ),
    },
    {
        "key": "marketing", "anchor": "marketing", "image": "as04.webp",
        "name": ("AM Marketing & Growth", "بازاریابی و رشد ای ام", "إي إم للتسويق والنمو"),
        "desc": (
            "Marketing strategy, social media, content, campaigns, paid advertising, lead generation and PR.",
            "استراتژی بازاریابی، شبکه‌های اجتماعی، محتوا، کمپین، تبلیغات پرداختی، تولید سرنخ و روابط عمومی.",
            "استراتيجية التسويق، وسائل التواصل، المحتوى، الحملات، الإعلانات المدفوعة، توليد العملاء والعلاقات العامة.",
        ),
    },
    {
        "key": "digital", "anchor": "digital", "image": "as05.webp",
        "name": ("AM Digital & AI Solutions", "راهکارهای دیجیتال و هوش مصنوعی ای ام", "إي إم للحلول الرقمية والذكاء الاصطناعي"),
        "desc": (
            "Websites, landing pages, digital platforms, CRM, automation, AI solutions, dashboards and optimization.",
            "وب‌سایت، لندینگ، پلتفرم دیجیتال، CRM، اتوماسیون، راهکارهای هوش مصنوعی، داشبورد و بهینه‌سازی.",
            "المواقع، صفحات الهبوط، المنصات الرقمية، إدارة علاقات العملاء، الأتمتة، حلول الذكاء الاصطناعي، لوحات المعلومات والتحسين.",
        ),
    },
]


def _connect_divisions():
    return [
        {"key": d["key"], "anchor": d["anchor"], "image": d["image"], "name": d["name"], "desc": d["desc"]}
        for d in CONNECT_DIVISIONS
    ]


def _solution_data(lang, db_solutions):
    """Normalised solution blocks for the Solutions page.

    Dashboard-edited :class:`~core.models.Solution` rows win; when the table
    is still empty (fresh install) the approved handoff copy is used so the
    four solutions are always present and never render as empty cards.
    """
    fallback = get_copy("solutions.solutions", lang)
    if not db_solutions:
        return fallback
    data = []
    for index, solution in enumerate(db_solutions):
        row = fallback[index] if index < len(fallback) else {}
        data.append({
            "key": solution.key,
            "num": row.get("num", f"{index + 1:02d}"),
            "name": solution.get_name(lang) or row.get("name", ""),
            "tagline": solution.get_tagline(lang) or row.get("tagline", ""),
            "intro": solution.get_intro(lang) or row.get("intro", ""),
            "signals": solution.get_signs_list(lang) or row.get("signals", []),
            "why": solution.get_why(lang) or row.get("why", ""),
            "without": solution.get_without(lang) or row.get("without", ""),
            "flow": solution.get_approach_steps(lang) or row.get("flow", []),
            "caps": solution.get_capabilities_list(lang) or row.get("caps", []),
        })
    return data


def get_lang(request):
    """Active language for this request.

    ``?lang=xx`` wins so the hreflang alternates and shared links work for
    visitors and crawlers that cannot keep a cookie; the stored preference is
    used otherwise.
    """
    requested = (request.GET.get("lang") or "").split("-")[0].lower()
    if requested in SUPPORTED_LANGUAGES:
        return requested
    lang = request.COOKIES.get("django_language", "en").split("-")[0]
    return lang if lang in SUPPORTED_LANGUAGES else "en"


def say(request, en, fa, ar=""):
    """Translate a visitor-facing flash message for the active language."""
    lang = get_lang(request)
    if lang == "fa":
        return fa or en
    if lang == "ar":
        return ar or en
    return en


def grid_columns(count, max_columns=4):
    """Bootstrap column width (out of 12) so `count` cards fill the row.

    Three cards → 4 (three per row), four cards → 3, and so on; more cards
    than ``max_columns`` keep that width and simply wrap onto a new row.
    """
    if not count:
        return 12 // max_columns
    return 12 // max(1, min(count, max_columns))


def apply_limit(items, styles, section_key, fallback=None):
    """Trim a section's items to the limit set in the dashboard.

    ``item_limit`` of 0 means "show every active item"; ``fallback`` is used
    when the section has no row yet (first run before migrations).
    """
    style = (styles or {}).get(section_key)
    limit = style.item_limit if style else (fallback or 0)
    if limit and limit > 0:
        return items[:limit]
    return items


def social_profile_url(value, platform):
    """Normalise a stored handle, path, or full URL into a profile URL.

    Editors may paste a complete URL, a bare handle, or a path such as
    ``showcase/ambusinessintl``.  All three must resolve to a working link —
    the approved LinkedIn destination is a *showcase* page, not a company
    page, so the stored value carries the path.
    """
    value = (value or "").strip()
    if not value:
        return ""
    if value.lower().startswith(("http://", "https://")):
        return value
    value = value.lstrip("/")
    if platform == "linkedin":
        if "/" in value:
            return f"https://www.linkedin.com/{value}"
        return f"https://www.linkedin.com/company/{value}"
    if platform == "instagram":
        return f"https://www.instagram.com/{value}"
    if platform == "whatsapp":
        digits = "".join(ch for ch in value if ch.isdigit())
        return f"https://wa.me/{digits}" if digits else ""
    return value


def _footer_socials(site, social_links):
    """One de-duplicated row per social profile.

    The same LinkedIn / WhatsApp account can arrive from both the Site
    Settings shortcuts and the SocialLink table; the footer must show a
    single set, so profiles are collapsed by URL.
    """
    items, seen = [], set()

    def add(url, label, icon):
        key = (url or "").strip().rstrip("/").lower()
        if not url or key in seen:
            return
        seen.add(key)
        items.append({"url": url, "label": label, "icon": icon})

    def instagram_handle(value):
        """Last path segment of a handle, path or full profile URL."""
        value = (value or "").strip()
        low = value.lower()
        if "instagram.com/" in low:
            value = low.split("instagram.com/", 1)[1]
        value = value.strip("/").lstrip("@")
        return value.split("?")[0].lower()

    def instagram_allowed(value):
        """Instagram is hidden until the owner confirms the exact profile."""
        if INSTAGRAM_CONFIRMED:
            return True
        return instagram_handle(value) != LEGACY_INSTAGRAM_HANDLE

    if site is not None:
        if site.footer_linkedin:
            add(social_profile_url(site.footer_linkedin, "linkedin"), "LinkedIn", "icon-linkedin")
        if site.footer_instagram and instagram_allowed(site.footer_instagram):
            add(social_profile_url(site.footer_instagram, "instagram"), "Instagram", "icon-instagram")
        if site.footer_whatsapp:
            add(social_profile_url(site.footer_whatsapp, "whatsapp"), "WhatsApp", "icon-whatsapp")
        if getattr(site, "footer_email", ""):
            add(f"mailto:{site.footer_email}", "Email", "icon-envelope")
        if getattr(site, "official_website", ""):
            add(site.official_website, "Website", "icon-globe")

    for link in social_links or []:
        if (link.platform or "").strip().lower() == "instagram":
            if not instagram_allowed(link.url):
                continue
        add(link.url, link.platform, link.icon_class or "icon-globe")

    return items


#: Persian / Arabic menus sometimes kept the English string because a row was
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

    # Two rows can point at one destination.  Keep the most complete one:
    # the row that owns children first (a legacy "Services" row without
    # them must not hide the submenu), then the row whose label matches the
    # approved menu, then the oldest row.
    def rank(row):
        has_children = Navigation.objects.filter(parent=row).exists()
        spec = canon.get(_norm_url(row.url)) or {}
        return (not has_children, row.title_en != spec.get("en", ""), row.order, row.id)

    candidates = sorted(
        Navigation.objects.filter(is_active=True, parent=parent).order_by("order", "id"),
        key=rank,
    )

    rows, seen = [], set()
    for row in candidates:
        key = _norm_url(row.url)
        if key in seen:
            continue
        seen.add(key)
        # Read the translated column itself: ``get_title`` falls back to
        # English, which would hide an untranslated Arabic row behind
        # "Contact Us" instead of repairing it (review §03-03).
        raw = getattr(row, f"title_{lang}", "") if lang in ("fa", "ar") else row.title_en
        label = (raw or "").strip()
        if label.lower() in _PLACEHOLDER_LABELS:
            spec = canon.get(key) or {}
            label = spec.get(lang) or spec.get("en") or row.title_en
        row.menu_label = label
        # A canonical destination always takes its approved position, so a
        # leftover row with order=0 cannot push "Home" into the middle.
        row.menu_order = (canon.get(key) or {}).get("order", row.order)
        rows.append(row)
    rows.sort(key=lambda row: (row.menu_order, row.order, row.id))
    return rows


def _nav_tree(lang):
    """Top-level menu with its de-duplicated children attached."""
    tree = []
    for row in _menu_rows(lang):
        row.menu_children = _menu_rows(lang, parent=row)
        tree.append(row)
    return tree


#: Campaign parameters kept across pages so a later form submit can still
#: record where the visitor arrived from (LE-05 / LE-17).  No personal data.
ATTRIBUTION_SESSION_KEY = "lead_attribution"
UTM_KEYS = ("utm_source", "utm_medium", "utm_campaign")
DEMO_HOSTS = ("am-business-demo.ashkanmasoumian.com",)


def site_is_indexable(request=None):
    """Whether this deployment may appear in a public search index."""
    if not getattr(settings, "SITE_INDEXABLE", True):
        return False
    if request is not None:
        host = request.get_host().split(":")[0].lower()
        if host in DEMO_HOSTS or host.startswith("am-business-demo."):
            return False
    return True


def capture_attribution(request):
    """Remember UTM parameters for the rest of the visit."""
    stored = dict(request.session.get(ATTRIBUTION_SESSION_KEY) or {})
    changed = False
    for key in UTM_KEYS:
        value = (request.GET.get(key) or "").strip()[:120]
        if value:
            stored[key] = value
            changed = True
    if changed:
        request.session[ATTRIBUTION_SESSION_KEY] = stored
    return stored


def frontend_context(request):
    """Common context for all frontend pages"""
    lang = get_lang(request)
    try:
        site = SiteSettings.objects.first()
    except Exception:
        site = None
    nav_items = _menu_rows(lang)
    social_links = SocialLink.objects.filter(is_active=True)
    page_url = request.build_absolute_uri(request.path)
    capture_attribution(request)
    return {
        "lang": lang,
        "site_settings": site,
        "nav_items": nav_items,
        "nav_tree": _nav_tree(lang),
        "social_links": social_links,
        "footer_socials": _footer_socials(site, social_links),
        "footer_location": site.get_footer_location(lang) if site else "",
        # Search-engine behaviour (Rev 1.2, QA-05).  The demo host is never
        # indexed; production keeps the default and is indexable.
        "site_indexable": site_is_indexable(request),
        "canonical_url": f"{page_url}?lang={lang}",
        "default_url": f"{page_url}?lang=en",
        "alternate_urls": [
            {"code": code, "url": f"{page_url}?lang={code}"}
            for code in ("en", "fa", "ar")
        ],
        # Backgrounds/headings edited in the "Sections & Backgrounds" page.
        # Sections switched off there are simply missing from this mapping,
        # so the templates fall back to the theme defaults.
        "sections": get_sections(active_only=True),
    }


def _seo_row(page_key):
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
    return fallback


def _site_name(ctx, lang):
    site = ctx.get("site_settings")
    return site.get_site_name(lang) if site else "AM Business"


# ════════════════════════════════════════════════════════════════════════
#  Page views
# ════════════════════════════════════════════════════════════════════════

def _record_notification(instance, sent, error=""):
    """Persist the notification outcome on the inquiry (LE-12)."""
    instance.notification_sent = sent
    instance.notification_error = (error or "")[:2000]
    instance.notification_at = timezone.now()
    try:
        instance.save(update_fields=[
            "notification_sent", "notification_error", "notification_at",
        ])
    except DatabaseError:
        logger.exception("Could not record notification outcome for %s",
                         instance.submission_id)


def public_work_items():
    """Rev 1.5 (W02): only active, management-approved, public and viewable work."""
    rows = WorkItem.objects.filter(
        is_active=True, is_public_approved=True, access_level="public",
    ).order_by("order", "id")
    return [item for item in rows if item.has_viewable_output]


def _notify_new_inquiry(instance):
    """Best-effort e-mail notification for a stored inquiry (Rev 1.5 T09)."""
    from django.core.mail import EmailMessage

    recipients = []
    site = SiteSettings.objects.first()
    if site is not None and (site.notify_email or "").strip():
        recipients.append(site.notify_email.strip())
    for _name, address in getattr(settings, "ADMINS", None) or []:
        if address:
            recipients.append(address)
    managers = getattr(settings, "INQUIRY_MANAGER_EMAILS", None) or []
    if isinstance(managers, str):
        managers = managers.split(",")
    for address in managers:
        address = (address or "").strip()
        if address:
            recipients.append(address)
    # Preserve order while removing duplicates.
    recipients = list(dict.fromkeys(recipients))
    if not recipients:
        _record_notification(
            instance, False,
            "No notification recipient configured (Site Settings → Inquiry "
            "Notification Email or settings.ADMINS).",
        )
        return

    scope_lines = []
    for item in instance.scope_items or []:
        if isinstance(item, dict) and item.get("service_label") and item.get("display"):
            scope_lines.append(f"- {item['service_label']}: {item['display']}")
    scope_block = "\n".join(scope_lines) or instance.scope or "-"
    subject = (
        f"New website inquiry {instance.submission_id} - "
        f"{instance.get_form_type_display()}"
    )
    body = (
        f"Form: {instance.get_form_type_display()}\n"
        f"Reference / Lead ID: {instance.submission_id}\n"
        f"Received: {instance.created_at:%Y-%m-%d %H:%M %Z}\n"
        f"Language: {instance.language or 'unknown'}\n"
        f"Name: {instance.name}\nEmail: {instance.email}\n"
        f"Phone: {instance.phone_display}\n"
        f"Company: {instance.company}\nRole: {instance.role or '-'}\n"
        f"Country: {instance.country}\nWebsite: {instance.website or '-'}\n\n"
        f"Request:\n"
        f"Goal / Need: {instance.goal or '-'}\n"
        f"Needs: {instance.needs or '-'}\n"
        f"Divisions: {instance.divisions or '-'}\n"
        f"Services: {instance.services or '-'}\n"
        f"Structured scope:\n{scope_block}\n"
        f"Scope notes: {instance.scope or '-'}\n"
        f"Engagement: {instance.engagement or '-'}\n"
        f"Timeline: {instance.timeline or '-'}\n"
        f"Reason: {instance.reason or '-'}\n"
        f"Message / notes: {instance.message or '-'}\n\n"
        f"Consent: {'yes' if instance.consent else 'no'} "
        f"(privacy {instance.privacy_version or '-'})\n"
        f"Source: {instance.source_page or 'unknown'} | CTA: {instance.cta_id or 'unknown'}\n"
        f"Solution: {instance.selected_solution or '-'} | Division: {instance.selected_division or '-'}\n"
        f"UTM: {instance.utm_source or '-'} / {instance.utm_medium or '-'} / {instance.utm_campaign or '-'}\n"
        f"Open the admin panel to review, assign and follow up this inquiry."
    )
    try:
        message = EmailMessage(
            subject, body,
            getattr(settings, "DEFAULT_FROM_EMAIL", None),
            recipients,
            reply_to=[instance.email] if instance.email else None,
        )
        sent = message.send(fail_silently=False)
    except Exception as exc:  # noqa: BLE001 - any mail failure is recorded
        logger.warning("Inquiry notification failed for %s: %s",
                       instance.submission_id, exc)
        _record_notification(instance, False, f"{type(exc).__name__}: {exc}")
        return

    if sent:
        _record_notification(instance, True, "")
    else:
        _record_notification(
            instance, False,
            "The mail backend reported that no message was sent.",
        )


def frontend_home(request):
    ctx = frontend_context(request)
    lang = ctx["lang"]
    styles = ctx["sections"]

    services = list(apply_limit(Service.objects.filter(is_active=True), styles, "services", 8))
    features = list(apply_limit(Feature.objects.filter(is_active=True), styles, "features", 3))
    solutions = list(Solution.objects.filter(is_active=True).order_by("order", "id"))
    work_items = list(apply_limit(
        public_work_items(), styles, "work", 4))

    ctx.update({
        "hero": HeroSection.objects.filter(page="home", is_active=True).first(),
        "services": services,
        "service_columns": grid_columns(len(services)),
        "about": AboutSection.objects.filter(is_active=True).first(),
        "home_about": HomeSection.objects.filter(section_type="home_about", is_active=True).first(),
        "home_why": (
            HomeSection.objects.filter(section_type="home_why", is_active=True).first()
            or HomeSection.objects.filter(section_type="home_why").first()
        ),
        "solutions": solutions,
        "work_items": work_items,
        "features": features,
        "feature_columns": grid_columns(len(features), 4),
        "countdown": EventCountdown.objects.filter(is_active=True).first(),
        "meta_title": _meta_title(lang, ctx, "Home", "خانه", "الرئيسية", page_key="home"),
        "meta_description": ctx.get("site_settings").get_meta_description(lang) if ctx.get("site_settings") else "",
    })
    ctx["meta_description"] = _meta_description(lang, "home", ctx.get("meta_description", ""))
    return render(request, "frontend/index.html", ctx)


def frontend_about(request):
    ctx = frontend_context(request)
    lang = ctx["lang"]
    services = list(apply_limit(Service.objects.filter(is_active=True), ctx["sections"], "services", 8))
    ctx.update({
        "hero": HeroSection.objects.filter(page="about", is_active=True).first(),
        "about": AboutSection.objects.filter(is_active=True).first(),
        "counters": StatCounter.objects.filter(is_active=True),
        "team_members": TeamMember.objects.filter(is_active=True),
        "services": services,
        "service_columns": grid_columns(len(services)),
        "industries": Industry.objects.filter(is_active=True),
        "leadership_roles": LeadershipRole.objects.filter(is_active=True),
        "countdown": EventCountdown.objects.filter(is_active=True).first(),
        "meta_title": _meta_title(lang, ctx, "About", "درباره ما", "من نحن", page_key="about"),
        "meta_description": say(
            request,
            "AM Business is an integrated business growth and transformation company "
            "based in the Sultanate of Oman, serving businesses, founders, organizations "
            "and institutions across the GCC.",
            "ای ام بیزینس یک شرکت یکپارچه رشد و تحول کسب‌وکار در سلطنت عمان است که به "
            "کسب‌وکارها، بنیان‌گذاران، سازمان‌ها و نهادها در سراسر کشورهای خلیج فارس خدمات ارائه می‌دهد.",
            "إي إم بيزنس شركة متكاملة لنمو الأعمال وتحويلها في سلطنة عُمان، تخدم الشركات "
            "والمؤسسين والمؤسسات في دول مجلس التعاون الخليجي.",
        ),
    })
    ctx["meta_description"] = _meta_description(lang, "about", ctx.get("meta_description", ""))
    return render(request, "frontend/about.html", ctx)


def frontend_services(request):
    ctx = frontend_context(request)
    lang = ctx["lang"]
    services = list(Service.objects.filter(is_active=True))
    ctx.update({
        "hero": HeroSection.objects.filter(page="services", is_active=True).first(),
        "services": services,
        "service_columns": grid_columns(len(services)),
        "about": AboutSection.objects.filter(is_active=True).first(),
        "meta_title": _meta_title(lang, ctx, "Services", "خدمات", "الخدمات", page_key="services"),
        "meta_description": say(
            request,
            "Integrated capabilities built around business needs — strategy, creative, "
            "marketing & growth, digital & AI.",
            "قابلیت‌های یکپارچه طراحی‌شده بر پایه نیازهای کسب‌وکار — استراتژی، خلاقیت، "
            "بازاریابی و رشد، دیجیتال و هوش مصنوعی.",
            "قدرات متكاملة مبنية على احتياجات الأعمال — الاستراتيجية والإبداع والتسويق "
            "والنمو والرقمنة والذكاء الاصطناعي.",
        ),
    })
    ctx["meta_description"] = _meta_description(lang, "services", ctx.get("meta_description", ""))
    return render(request, "frontend/services.html", ctx)


def frontend_solutions(request):
    """Business Solutions — four integrated solutions, never fixed-price packages."""
    ctx = frontend_context(request)
    lang = ctx["lang"]
    solutions = list(Solution.objects.filter(is_active=True).order_by("order", "id"))
    ctx.update({
        "hero": HeroSection.objects.filter(page="solutions", is_active=True).first(),
        "solutions": _solution_data(lang, solutions),
        "solution_by_key": {solution.key: solution for solution in solutions},
        "meta_title": _meta_title(lang, ctx, "Business Solutions", "راهکارهای کسب‌وکار", "حلول الأعمال",
                                  page_key="solutions"),
        "meta_description": say(
            request,
            "Integrated business solutions designed around specific business challenges, "
            "growth objectives and transformation needs — AM Launch, AM Boost, AM Next, AM Icon.",
            "راهکارهای یکپارچه کسب‌وکار طراحی‌شده حول چالش‌های مشخص، اهداف رشد و نیازهای "
            "تحول — AM Launch، AM Boost، AM Next، AM Icon.",
            "حلول أعمال متكاملة مصممة حول تحديات الأعمال وأهداف النمو واحتياجات التحول — "
            "AM Launch و AM Boost و AM Next و AM Icon.",
        ),
    })
    ctx["meta_description"] = _meta_description(lang, "solutions", ctx.get("meta_description", ""))
    return render(request, "frontend/solutions.html", ctx)


def frontend_work(request):
    """Selected work — quality and context, never volume or invented metrics."""
    ctx = frontend_context(request)
    lang = ctx["lang"]
    all_items = public_work_items()
    active_division = (request.GET.get("division") or "").strip().lower()
    valid_divisions = {d["key"] for d in CONNECT_DIVISIONS}
    if active_division not in valid_divisions:
        active_division = ""
    divisions = []
    for d in CONNECT_DIVISIONS:
        divisions.append({
            "key": d["key"],
            "anchor": d["anchor"],
            "image": d["image"],
            "name": say(request, *d["name"]),
            "desc": say(request, *d["desc"]),
            "count": sum(1 for item in all_items if item.division == d["key"]),
            "url_div": f"/work/?division={d['key']}",
            "url_services": f"/services/#{d['anchor']}",
        })
    work_items = [i for i in all_items if not active_division or i.division == active_division]
    snapshots = list(EngagementSnapshot.objects.filter(is_active=True).order_by("order", "id"))
    ctx.update({
        "hero": HeroSection.objects.filter(page="work", is_active=True).first(),
        "work_items": work_items,
        "all_work_count": len(all_items),
        "active_division": active_division,
        "divisions": divisions,
        "snapshots": snapshots,
        "meta_title": _meta_title(lang, ctx, "Work", "نمونه‌کارها", "أعمالنا", page_key="work"),
        "meta_description": say(
            request,
            "Selected Work. Real Business Context. Explore our expertise and portfolio across "
            "Strategy, Creative, Marketing and Digital & AI.",
            "نمونه‌کارهای منتخب. بستر واقعی کسب‌وکار. تخصص و نمونه‌کارهای ما را در استراتژی، "
            "خلاقیت، بازاریابی و دیجیتال و هوش مصنوعی ببینید.",
            "أعمال مختارة. سياق أعمال حقيقي. استكشف خبراتنا وأعمالنا في الاستراتيجية والإبداع "
            "والتسويق والرقمنة والذكاء الاصطناعي.",
        ),
    })
    ctx["meta_description"] = _meta_description(lang, "work", ctx.get("meta_description", ""))
    return render(request, "frontend/work.html", ctx)


#: One prefix per route.  All three forms live on one page, so without it
#: every input would carry the same id ("id_name" three times) and each label
#: would point at the first form's field instead of its own.
FORM_PREFIXES = {
    "project_discussion": "project",
    "build_request": "build",
    "general_contact": "general",
}


def _public_source_path(value):
    """A visitor-facing path, never a form POST endpoint (LE-05)."""
    raw = (value or "").strip()
    if not raw:
        return ""
    parsed = urlparse(raw)
    path = parsed.path if (parsed.scheme or parsed.netloc) else raw.split("?", 1)[0]
    if path.startswith("/contact/submit/"):
        return ""
    return path[:300]


def _contact_initial(request):
    """Prefill hidden lead-context fields from the CTA that opened the page."""
    referer = _public_source_path(request.META.get("HTTP_REFERER", "") or "")
    attribution = capture_attribution(request)
    initial = {
        "source_page": (_public_source_path(request.GET.get("source_page") or request.GET.get("source")) or referer or "")[:300],
        "cta_id": (request.GET.get("cta") or "")[:120],
        "selected_solution": (request.GET.get("solution") or "")[:120],
        "selected_division": (request.GET.get("division") or "").strip().lower()[:40],
    }
    for key in UTM_KEYS:
        initial[key] = (request.GET.get(key) or attribution.get(key) or "")[:120]
    return initial


def _contact_context_banner(request, lang, solution_override="", division_override=""):
    """Selected solution / division carried from Solutions, Services or Connect."""
    solution_key = (solution_override or request.GET.get("solution") or "").strip().lower()
    division_key = (division_override or request.GET.get("division") or "").strip().lower()
    solution_label = ""
    division_label = ""
    solution_url = ""
    division_url = ""
    valid_divisions = {d["key"] for d in CONNECT_DIVISIONS}
    if solution_key:
        row = Solution.objects.filter(key=solution_key).first()
        if row is not None:
            solution_label = row.get_name(lang) or solution_key
        elif solution_key in ("launch", "boost", "next", "icon"):
            solution_label = f"AM {solution_key.title()}"
        if solution_label:
            solution_url = f"/solutions/?lang={lang}#solution-{solution_key}"
    if division_key in valid_divisions:
        meta = next(d for d in CONNECT_DIVISIONS if d["key"] == division_key)
        division_label = say(request, *meta["name"])
        division_url = f"/services/?lang={lang}#{meta['anchor']}"
    return {
        "context_solution_key": solution_key if solution_label else "",
        "context_solution_label": solution_label,
        "context_division_key": division_key if division_label else "",
        "context_division_label": division_label,
        "context_solution_url": solution_url,
        "context_division_url": division_url,
        "context_has_selection": bool(solution_label or division_label),
    }


def frontend_contact(request):
    """Contact page — three routes, three forms, one CRM inbox."""
    ctx = frontend_context(request)
    lang = ctx["lang"]
    initial = _contact_initial(request)
    division_key = (request.GET.get("division") or "").strip().lower()
    build_initial = dict(initial)
    if division_key in {d["key"] for d in CONNECT_DIVISIONS}:
        build_initial["divisions"] = [division_key]

    project_form = localize_form(
        INQUIRY_FORMS["project_discussion"](
            prefix=FORM_PREFIXES["project_discussion"], initial=initial, lang=lang), lang)
    build_form = localize_form(
        INQUIRY_FORMS["build_request"](
            prefix=FORM_PREFIXES["build_request"], initial=build_initial, lang=lang), lang)
    general_form = localize_form(
        INQUIRY_FORMS["general_contact"](
            prefix=FORM_PREFIXES["general_contact"], initial=initial, lang=lang), lang)

    contact_reference = (request.GET.get("ref") or "").strip()
    contact_lead = None
    if request.GET.get("sent") == "1" and contact_reference:
        contact_lead = InquirySubmission.objects.filter(
            submission_id=contact_reference,
        ).only(
            "submission_id", "form_type", "email", "notification_sent",
            "notification_at", "created_at",
        ).first()

    ctx.update({
        "hero": HeroSection.objects.filter(page="contact", is_active=True).first(),
        "testimonials": Testimonial.objects.filter(is_active=True),
        "project_form": project_form,
        "build_form": build_form,
        "general_form": general_form,
        "contact_success": request.GET.get("sent") == "1",
        "contact_form_type": (contact_lead.form_type if contact_lead else request.GET.get("form", "")),
        "contact_reference": contact_reference,
        "contact_lead": contact_lead,
        "contact_lead_email_masked": (
            _mask_email(contact_lead.email) if contact_lead else ""
        ),
        "meta_title": _meta_title(lang, ctx, "Contact", "تماس با ما", "اتصل بنا", page_key="contact"),
        "meta_description": say(
            request,
            "Choose the most relevant path — discuss your project, build your request, "
            "or make a general inquiry. Our team will review your request and recommend "
            "the appropriate next step.",
            "مسیر مرتبط را انتخاب کنید — گفتگوی پروژه، درخواست خدمات، یا تماس عمومی. "
            "تیم ما درخواست شما را بررسی و قدم بعدی مناسب را پیشنهاد می‌دهد.",
            "اختر المسار الأنسب — ناقش مشروعك، أو أنشئ طلبك، أو قدّم استفساراً عاماً. "
            "سيراجع فريقنا طلبك ويوصي بالخطوة التالية.",
        ),
    })
    ctx.update(_contact_context_banner(request, lang))
    ctx["meta_description"] = _meta_description(lang, "contact", ctx.get("meta_description", ""))
    return render(request, "frontend/contact.html", ctx)


def _mask_email(value):
    value = (value or "").strip()
    if "@" not in value:
        return ""
    local, domain = value.split("@", 1)
    shown = local[:1] if local else ""
    return f"{shown}***@{domain}"


LEGAL_SLUGS = ("privacy", "terms")


# ════════════════════════════════════════════════════════════════════════
#  AM Business Connect (standalone page + controlled document delivery)
# ════════════════════════════════════════════════════════════════════════

DOC_LANGUAGE_LABELS = {
    "en": ("English", "انگلیسی", "الإنجليزية"),
    "ar": ("Arabic", "عربی", "العربية"),
    "fa": ("Persian", "فارسی", "الفارسية"),
}
DOC_LANGUAGE_CODES = {"en": "EN", "ar": "AR", "fa": "FA"}


def _connect_docs(lang):
    docs = []
    try:
        rows = list(CompanyDocument.objects.filter(is_active=True).order_by("order", "id"))
    except Exception:
        rows = []
    for row in rows:
        has_file = bool(row.file and row.file.name)
        lang_tuple = DOC_LANGUAGE_LABELS.get(row.language, (row.language, row.language, row.language))
        lang_label = lang_tuple[{"fa": 1, "ar": 2}.get(lang, 0)]
        docs.append({
            "id": row.pk,
            "slug": row.slug,
            "doc_type": row.doc_type,
            "doc_type_label": row.get_doc_type_display(),
            "language": row.language,
            "language_code": DOC_LANGUAGE_CODES.get(row.language, row.language.upper()),
            "language_label": lang_label,
            "title": row.get_title(lang),
            "description": row.get_description(lang),
            "cover_url": row.cover.url if row.cover else "",
            "has_file": has_file,
            "view_url": reverse("frontend_connect_document_view", args=[row.slug]) if has_file else "",
            "download_url": reverse("frontend_connect_document_download", args=[row.slug]) if has_file else "",
            "filename": row.public_filename,
        })
    return docs


def _connect_portfolio():
    items = public_work_items()
    groups = {}
    for d in CONNECT_DIVISIONS:
        groups[d["key"]] = [item for item in items if item.division == d["key"]]
    return items, groups


def frontend_connect(request):
    """AM Business Connect — stable shareable document + portfolio page."""
    ctx = frontend_context(request)
    lang = ctx["lang"]
    items, groups = _connect_portfolio()
    divisions = []
    for d in CONNECT_DIVISIONS:
        divisions.append({
            "key": d["key"],
            "anchor": d["anchor"],
            "name": say(request, *d["name"]),
            "desc": say(request, *d["desc"]),
            "image": d["image"],
            "services_url": f"/services/#{d['anchor']}",
            "work_url": f"/work/?division={d['key']}",
            "items": groups.get(d["key"], []),
            "count": len(groups.get(d["key"], [])),
        })
    try:
        showreel = ConnectShowreel.objects.filter(is_active=True).first()
    except Exception:
        showreel = None
    if showreel is not None and not showreel.source_url:
        showreel = None
    ctx.update({
        "connect_docs": _connect_docs(lang),
        "connect_divisions": divisions,
        "connect_total_items": len(items),
        "connect_showreel": showreel,
        "connect_showreel_title": showreel.get_title(lang) if showreel else "",
        "connect_langs": [
            {"code": code, "label": get_copy(f"connect_lang.{code}", lang, code)}
            for code in ("EN", "AR", "FA")
        ],
        "connect_cta_url": "/contact/?cta=connect-project&source_page=connect#project-discussion",
        "connect_socials": list(ctx.get("footer_socials", [])),
        "meta_title": get_copy("connect.meta_title", lang, "AM Business Connect") + f" - {_site_name(ctx, lang)}",
        "meta_description": _meta_description(
            lang, "connect", get_copy("connect.meta_description", lang, ""),
        ),
    })
    return render(request, "frontend/connect.html", ctx)


def _serve_connect_document(request, slug, as_attachment):
    doc = CompanyDocument.objects.filter(slug=slug, is_active=True).first()
    if doc is None or not doc.file or not doc.file.name:
        raise Http404("Document not found")
    try:
        handle = doc.file.open("rb")
        storage_path = doc.file.path
    except Exception:
        raise Http404("Document not found")
    import os
    if not os.path.exists(storage_path):
        raise Http404("Document not found")
    filename = doc.public_filename or os.path.basename(storage_path)
    response = FileResponse(handle, content_type="application/pdf")
    disposition = "attachment" if as_attachment else "inline"
    from urllib.parse import quote
    ascii_name = filename.encode("ascii", "ignore").decode() or "document.pdf"
    response["Content-Disposition"] = (
        f'{disposition}; filename="{ascii_name}"; filename*=UTF-8\'\'{quote(filename)}'
    )
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response


def frontend_connect_document_view(request, slug):
    return _serve_connect_document(request, slug, as_attachment=False)


def frontend_connect_document_download(request, slug):
    return _serve_connect_document(request, slug, as_attachment=True)


def frontend_page(request, slug):
    """Render a CMS page, or the built-in Privacy / Terms page.

    The handoff requires Privacy Policy and Terms to be real, linked pages.
    They therefore always render even before an editor has created a CMS
    row: the approved-structure draft in :mod:`core.content` is shown, and a
    CMS row overrides it as soon as the site owner publishes verified text.
    """
    ctx = frontend_context(request)
    lang = ctx["lang"]
    is_legal = slug in LEGAL_SLUGS
    page = Page.objects.filter(slug=slug, is_active=True).first()
    if page is None:
        # An inactive CMS page may still be previewed by staff.
        page = Page.objects.filter(slug=slug).first()
        if page is None or (page and not page.is_active and not request.user.is_staff):
            if not is_legal:
                from django.http import Http404
                raise Http404("Page not found")
            page = None

    hero = HeroSection.objects.filter(page=slug).first()
    if hero is None:
        hero = HeroSection.objects.filter(page="custom", is_active=True).first()

    legal = get_copy(f"legal.{slug}", lang) if is_legal else None
    if legal:
        # Blocks edited under "Legal Pages" in the dashboard win over the
        # approved draft that ships in code (review page 7: final wording is
        # approved by AM Business).
        rows = list(LegalSection.objects.filter(page=slug, is_active=True).order_by("order", "id"))
        if rows:
            legal = dict(legal)
            legal["sections"] = [
                {"heading": row.get_heading(lang), "body": row.get_body(lang)}
                for row in rows
            ]
    page_body = ""
    if page:
        page_body = page.get_content(lang)
        meta_title = page.get_meta_title(lang) or page.get_title(lang)
        meta_description = page.get_meta_description(lang)
    elif legal:
        meta_title = legal.get("title", "")
        meta_description = legal.get("meta_description", "")
    else:
        meta_title, meta_description = "", ""

    ctx.update({
        "page": page,
        "hero": hero,
        "services": Service.objects.filter(is_active=True)[:4],
        "about": AboutSection.objects.filter(is_active=True).first(),
        "page_body": page_body,
        "legal": legal,
        "legal_notice": get_copy("legal.notice", lang) if is_legal else "",
        "meta_title": f"{meta_title} - {_site_name(ctx, lang)}" if ctx.get("site_settings") else meta_title,
        "meta_description": meta_description,
    })
    return render(request, "frontend/page.html", ctx)


# ════════════════════════════════════════════════════════════════════════
#  Inquiry submissions
# ════════════════════════════════════════════════════════════════════════

#: How long a resubmitted, identical request is treated as the same lead
#: (LE-08 / LE-11: a double click or a retry must not create a duplicate).
DUPLICATE_WINDOW_MINUTES = 10

STORAGE_ERROR_TEXT = (
    "We couldn't submit your request. Please try again, or contact us directly.",
    "درخواست شما ثبت نشد. لطفاً دوباره تلاش کنید یا مستقیماً با ما تماس بگیرید.",
    "تعذّر إرسال طلبك. يرجى المحاولة مرة أخرى أو التواصل معنا مباشرة.",
)


def _contact_form_context(request, form, form_type, error_message=None):
    """Render the contact page with one bound form and everything preserved."""
    ctx = frontend_context(request)
    lang = ctx["lang"]
    initial = _contact_initial(request)
    forms = {
        name: localize_form(INQUIRY_FORMS[name](
            prefix=FORM_PREFIXES.get(name), initial=initial, lang=lang), lang)
        for name in INQUIRY_FORMS
    }
    forms[form_type] = localize_form_errors(localize_form(form, lang), lang)
    ctx.update({
        "hero": HeroSection.objects.filter(page="contact", is_active=True).first(),
        "testimonials": Testimonial.objects.filter(is_active=True),
        "project_form": forms["project_discussion"],
        "build_form": forms["build_request"],
        "general_form": forms["general_contact"],
        "contact_success": False,
        "contact_form_type": form_type,
        "meta_title": _meta_title(lang, ctx, "Contact", "تماس با ما", "اتصل بنا", page_key="contact"),
        "meta_description": "",
    })
    # Keep the selected context visible even when the bound form came from
    # a POST whose hidden context fields are preserved.
    selected = ""
    selected_division = ""
    if hasattr(form, "cleaned_data"):
        selected = str(form.cleaned_data.get("selected_solution") or "")
        selected_division = str(form.cleaned_data.get("selected_division") or "")
    ctx.update(_contact_context_banner(
        request, lang, solution_override=selected, division_override=selected_division))
    if error_message:
        messages.error(request, say(request, *error_message))
    return ctx


def _rate_limit_key(request, form_type):
    ip = (request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
          or request.META.get("REMOTE_ADDR", "") or "unknown")
    return f"inquiry-rl:{ip}:{form_type}"


def _rate_limited(request, form_type):
    limit = int(getattr(dj_settings, "INQUIRY_RATE_LIMIT", 25))
    window = int(getattr(dj_settings, "INQUIRY_RATE_WINDOW", 600))
    key = _rate_limit_key(request, form_type)
    try:
        count = (cache.get(key) or 0) + 1
        cache.set(key, count, window)
    except Exception:  # cache outage must never block a lead
        return False
    return count > limit


def _recent_duplicate(form_type, form):
    """The same request submitted twice inside the retry window, if any."""
    email = (form.cleaned_data.get("email") or "").strip().lower()
    if not email:
        return None
    raw = (form.cleaned_data.get("goal")
           or form.cleaned_data.get("message")
           or form.cleaned_data.get("services")
           or "")
    if isinstance(raw, (list, tuple)):
        text = ", ".join(str(item) for item in raw).strip()
    else:
        text = str(raw).strip()
    cutoff = timezone.now() - timedelta(minutes=DUPLICATE_WINDOW_MINUTES)
    rows = InquirySubmission.objects.filter(
        form_type=form_type, email=email, created_at__gte=cutoff,
    )
    if text:
        rows = rows.filter(Q(goal=text) | Q(message=text) | Q(services=text))
    return rows.order_by("-created_at").first()


def _lead_context(request, form):
    """Best-effort source/CTA/solution context (LE-05, SOL-10).

    Client hints win; otherwise the referrer path, the query string and the
    active language are used.  Nothing here can block a submission.
    """
    referer_path = _public_source_path(request.META.get("HTTP_REFERER", "") or "")
    source = _public_source_path(form.cleaned_data.get("source_page")) \
        or referer_path \
        or "/contact/"
    cta = (form.cleaned_data.get("cta_id") or "").strip() or request.GET.get("cta", "")
    solution = (form.cleaned_data.get("selected_solution") or "").strip() \
        or request.GET.get("solution", "")
    division = (form.cleaned_data.get("selected_division") or "").strip().lower() \
        or (request.GET.get("division") or "").strip().lower()
    attribution = capture_attribution(request)
    context = {
        "source_page": source[:300],
        "cta_id": cta[:120],
        "selected_solution": solution[:120],
        "selected_division": division[:40],
        "language": get_lang(request),
    }
    for key in UTM_KEYS:
        value = (form.cleaned_data.get(key) or "").strip() \
            or request.GET.get(key, "") \
            or attribution.get(key, "")
        context[key] = value[:120]
    return context


def _success_url(instance):
    query = urlencode({
        "sent": "1",
        "form": instance.form_type,
        "ref": instance.submission_id,
    })
    return f"{reverse('frontend_contact')}?{query}"


@require_POST
def frontend_submit_inquiry(request, form_type):
    """Handle one of the three contact routes.

    On success the submission is stored in the CRM inbox (an
    :class:`InquirySubmission`) and the visitor is redirected back to the
    contact page with a success flag and the reference id.  On failure the
    visitor stays on the page, every value they typed is preserved, and the
    first invalid field is flagged.
    """
    form_class = INQUIRY_FORMS.get(form_type)
    if form_class is None:
        return redirect(reverse("frontend_contact"))

    form = form_class(request.POST, prefix=FORM_PREFIXES.get(form_type),
                      lang=get_lang(request))

    if _rate_limited(request, form_type):
        ctx = _contact_form_context(
            request, form, form_type,
            error_message=STORAGE_ERROR_TEXT,
        )
        return render(request, "frontend/contact.html", ctx, status=429)

    if form.is_valid():
        # A bot filled the honeypot: pretend it worked and store NOTHING.
        if form.honeypot_triggered:
            return redirect(f"{reverse('frontend_contact')}?sent=1&form={form_type}")

        duplicate = _recent_duplicate(form_type, form)
        if duplicate is not None:
            # Retry / double click: never create a second row, but still show
            # the confirmation the visitor expects.
            messages.info(request, say(
                request,
                f"This request was already received (reference {duplicate.submission_id}). "
                "Our team will review it and contact you.",
                f"این درخواست قبلاً دریافت شده است (شناسه {duplicate.submission_id}). "
                "تیم ما آن را بررسی کرده و با شما تماس می‌گیرد.",
                f"تم استلام هذا الطلب سابقاً (المرجع {duplicate.submission_id}). "
                "سيراجعه فريقنا ويتواصل معك.",
            ))
            return redirect(_success_url(duplicate))

        instance = form.save(commit=False)
        instance.status = "new"
        for field, value in _lead_context(request, form).items():
            setattr(instance, field, value)
        try:
            with transaction.atomic():
                instance.save()
        except DatabaseError:
            # LE-11: no fake success, the typed data stays on screen.
            logger.exception("Inquiry could not be stored (form=%s)", form_type)
            ctx = _contact_form_context(
                request, form, form_type,
                error_message=STORAGE_ERROR_TEXT,
            )
            return render(request, "frontend/contact.html", ctx, status=503)

        _notify_new_inquiry(instance)
        messages.success(request, say(
                request,
                "Thank you. Your request has been received. Our team will review the "
                "information and contact you regarding the appropriate next step.",
                "متشکریم. درخواست شما دریافت شد. تیم ما اطلاعات را بررسی کرده و درباره "
                "قدم بعدی مناسب با شما تماس می‌گیرد.",
                "شكراً لك. تم استلام طلبك. سيراجع فريقنا المعلومات ويتواصل معك بشأن الخطوة "
                "التالية المناسبة.",
            ))
        return redirect(_success_url(instance))

    # Invalid — re-render the contact page with the bound form so the
    # visitor keeps everything they typed.
    ctx = _contact_form_context(
        request, form, form_type,
        error_message=(
            "Please review the highlighted fields and submit again.",
            "لطفاً فیلدهای مشخص‌شده را بررسی و دوباره ارسال کنید.",
            "يرجى مراجعة الحقول المميزة وإعادة الإرسال.",
        ),
    )
    return render(request, "frontend/contact.html", ctx, status=400)


def frontend_newsletter_subscribe(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        if email:
            obj, created = NewsletterSubscriber.objects.get_or_create(
                email=email, defaults={"name": name or "Subscriber"}
            )
            if created:
                messages.success(request, say(
                    request,
                    "You have successfully subscribed to our newsletter!",
                    "شما با موفقیت در خبرنامه ما عضو شدید!",
                    "لقد اشتركت بنجاح في نشرتنا الإخبارية!",
                ))
            else:
                messages.info(request, say(
                    request,
                    "You are already subscribed with this email address.",
                    "شما قبلاً با این ایمیل عضو خبرنامه شده‌اید.",
                    "أنت مشترك بالفعل بهذا البريد الإلكتروني.",
                ))
        else:
            messages.error(request, say(
                request,
                "Please provide a valid email address.",
                "لطفاً یک آدرس ایمیل معتبر وارد کنید.",
                "يرجى إدخال بريد إلكتروني صحيح.",
            ))
    # Redirect back
    referer = request.META.get("HTTP_REFERER", "/")
    return redirect(referer)


def robots_txt(request):
    """Robots file.

    Indexable (production): index the site, keep the dashboard out.
    Not indexable (the demo/staging deployment): exclude everything, so the
    review build never competes with the real domain in search results
    (Rev 1.2, QA-05).
    """
    from django.http import HttpResponse

    if not site_is_indexable(request):
        lines = [
            "# Review / staging deployment: not for public indexing.",
            "User-agent: *",
            "Disallow: /",
            "",
        ]
        return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")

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
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
