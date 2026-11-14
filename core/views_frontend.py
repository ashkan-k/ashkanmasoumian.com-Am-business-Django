from django.conf import settings
from django.core.mail import mail_admins
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import (
    SiteSettings, SocialLink, Navigation, HeroSection, Service,
    AboutSection, StatCounter, Feature, PricingPlan, Testimonial,
    TeamMember, ContactMessage, NewsletterSubscriber, EventCountdown,
    HomeSection, Page, Solution, WorkItem, EngagementSnapshot,
    Industry, LeadershipRole, InquirySubmission,
    SUPPORTED_LANGUAGES, get_sections
)
from .forms import INQUIRY_FORMS
from .content import get_copy, localize_form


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
            "num": row.get("num", f"{index + 3:02d}"),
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
        # Backgrounds/headings edited in the "Sections & Backgrounds" page.
        # Sections switched off there are simply missing from this mapping,
        # so the templates fall back to the theme defaults.
        "sections": get_sections(active_only=True),
    }


def _meta_title(lang, ctx, en, fa, ar):
    """Build a "<page> - <site name>" document title for the active language."""
    page_name = {"en": en, "fa": fa, "ar": ar}.get(lang, en)
    site = ctx.get("site_settings")
    site_name = site.get_site_name(lang) if site else "AM Business"
    return f"{page_name} - {site_name}"


def _site_name(ctx, lang):
    site = ctx.get("site_settings")
    return site.get_site_name(lang) if site else "AM Business"


# ════════════════════════════════════════════════════════════════════════
#  Page views
# ════════════════════════════════════════════════════════════════════════

def _notify_new_inquiry(instance):
    """Best-effort notification.  Deliberately silent when no verified
    company mailbox has been configured by the site owner — the handoff
    forbids inventing contact details, and the retrievable CRM record is
    the primary store in either case.
    """
    if not getattr(settings, "ADMINS", None):
        return
    try:
        mail_admins(
            f"New website inquiry {instance.submission_id} — {instance.get_form_type_display()}",
            f"Form: {instance.get_form_type_display()}\n"
            f"Name: {instance.name}\nEmail: {instance.email}\n"
            f"Phone: {instance.country_code} {instance.phone}\n"
            f"Company: {instance.company}\nCountry: {instance.country}\n\n"
            f"Request:\n{instance.goal or instance.services or instance.message}\n\n"
            f"Open the admin panel to review and assign this inquiry.",
            fail_silently=True,
        )
    except Exception:
        # Never let a mail outage break a submission that is already stored.
        pass


def frontend_home(request):
    ctx = frontend_context(request)
    lang = ctx["lang"]
    styles = ctx["sections"]

    services = list(apply_limit(Service.objects.filter(is_active=True), styles, "services", 8))
    features = list(apply_limit(Feature.objects.filter(is_active=True), styles, "features", 3))
    solutions = list(Solution.objects.filter(is_active=True).order_by("order", "id"))
    work_items = list(apply_limit(WorkItem.objects.filter(is_active=True), styles, "work", 4))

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
        "meta_title": _meta_title(lang, ctx, "Home", "خانه", "الرئيسية"),
        "meta_description": ctx.get("site_settings").get_meta_description(lang) if ctx.get("site_settings") else "",
    })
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
        "meta_title": _meta_title(lang, ctx, "About", "درباره ما", "من نحن"),
        "meta_description": say(
            request,
            "AM Business is an integrated business growth and transformation company "
            "based in the Sultanate of Oman, serving businesses, founders, organizations "
            "and institutions across the GCC.",
            "ای ام بیزینس یک شرکت یکپارچه رشد و تحول کسب‌وکار در سلطنت عمان است که به "
            "کسب‌وکارها، بنیان‌گذاران، سازمان‌ها و نهادها در سراسخ کشورهای خلیج فارسی خدمات ارائه می‌دهد.",
            "إي إم بيزنس شركة متكاملة لنمو الأعمال وتحويلها في سلطنة عُمان، تخدم الشركات "
            "والمؤسسين والمؤسسات في دول مجلس التعاون الخليجي.",
        ),
    })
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
        "meta_title": _meta_title(lang, ctx, "Services", "خدمات", "الخدمات"),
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
        "meta_title": _meta_title(lang, ctx, "Business Solutions", "راهکارهای کسب‌وکار", "حلول الأعمال"),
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
    return render(request, "frontend/solutions.html", ctx)


def frontend_work(request):
    """Selected work — quality and context, never volume or invented metrics."""
    ctx = frontend_context(request)
    lang = ctx["lang"]
    work_items = list(WorkItem.objects.filter(is_active=True).order_by("order", "id"))
    snapshots = list(EngagementSnapshot.objects.filter(is_active=True).order_by("order", "id"))
    ctx.update({
        "hero": HeroSection.objects.filter(page="work", is_active=True).first(),
        "work_items": work_items,
        "snapshots": snapshots,
        "meta_title": _meta_title(lang, ctx, "Work", "نمونه‌کارها", "أعمالنا"),
        "meta_description": say(
            request,
            "A curated view of selected creative work and business engagements across "
            "AM Business. Some projects are presented anonymously to protect client "
            "confidentiality.",
            "نمایی گزیده از آثار خلاقانه و همکاری‌های تجاری ای ام بیزینس. برخی پروژه‌ها "
            "برای حفظ محرمانگی مشتریان به‌صورت ناشناس ارائه می‌شوند.",
            "عرضة منتقاة لأعمال إبداعية وشراكات تجارية عبر إي إم بيزنس. تُعرض بعض المشاريع "
            "بشكل مجهول للحفاظ على سرية العملاء.",
        ),
    })
    return render(request, "frontend/work.html", ctx)


def frontend_contact(request):
    """Contact page — three routes, three forms, one CRM inbox."""
    ctx = frontend_context(request)
    lang = ctx["lang"]

    project_form = localize_form(INQUIRY_FORMS["project_discussion"](), lang)
    build_form = localize_form(INQUIRY_FORMS["build_request"](), lang)
    general_form = localize_form(INQUIRY_FORMS["general_contact"](), lang)

    ctx.update({
        "hero": HeroSection.objects.filter(page="contact", is_active=True).first(),
        "testimonials": Testimonial.objects.filter(is_active=True),
        "project_form": project_form,
        "build_form": build_form,
        "general_form": general_form,
        "contact_success": request.GET.get("sent") == "1",
        "contact_form_type": request.GET.get("form", ""),
        "meta_title": _meta_title(lang, ctx, "Contact", "تماس با ما", "اتصل بنا"),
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
    return render(request, "frontend/contact.html", ctx)


LEGAL_SLUGS = ("privacy", "terms")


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
        "legal_draft_notice": get_copy("legal.draft_notice", lang) if is_legal else "",
        "meta_title": f"{meta_title} - {_site_name(ctx, lang)}" if ctx.get("site_settings") else meta_title,
        "meta_description": meta_description,
    })
    return render(request, "frontend/page.html", ctx)


# ════════════════════════════════════════════════════════════════════════
#  Inquiry submissions
# ════════════════════════════════════════════════════════════════════════

@require_POST
def frontend_submit_inquiry(request, form_type):
    """Handle one of the three contact routes.

    On success the submission is stored in the CRM inbox (an
    :class:`InquirySubmission`) and the visitor is redirected back to the
    contact page with a success flag.  On failure the visitor stays on the
    page, every value they typed is preserved, and the first invalid
    field is flagged.
    """
    form_class = INQUIRY_FORMS.get(form_type)
    if form_class is None:
        return redirect(reverse("frontend_contact"))

    form = form_class(request.POST)

    if form.is_valid():
        success_url = f"{reverse('frontend_contact')}?sent=1&form={form_type}"
        # A bot filled the honeypot: pretend it worked and store NOTHING.
        if form.honeypot_triggered:
            return redirect(success_url)
        instance = form.save(commit=False)
        instance.status = "new"
        instance.save()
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
        return redirect(success_url)

    # Invalid — re-render the contact page with the bound form so the
    # visitor keeps everything they typed.
    ctx = frontend_context(request)
    lang = ctx["lang"]
    forms = {name: localize_form(INQUIRY_FORMS[name](), lang) for name in INQUIRY_FORMS}
    forms[form_type] = localize_form(form, lang)
    ctx.update({
        "hero": HeroSection.objects.filter(page="contact", is_active=True).first(),
        "testimonials": Testimonial.objects.filter(is_active=True),
        "project_form": forms["project_discussion"],
        "build_form": forms["build_request"],
        "general_form": forms["general_contact"],
        "contact_success": False,
        "contact_form_type": form_type,
        "meta_title": _meta_title(lang, ctx, "Contact", "تماس با ما", "اتصل بنا"),
        "meta_description": "",
    })
    messages.error(request, say(
        request,
        "Please review the highlighted fields and submit again.",
        "لطفاً فیلدهای مشخص‌شده را بررسی و دوباره ارسال کنید.",
        "يرجى مراجعة الحقول المميزة وإعادة الإرسال.",
    ))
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
