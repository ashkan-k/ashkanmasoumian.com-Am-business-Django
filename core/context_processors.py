from .models import SiteSettings, RTL_LANGUAGES, SUPPORTED_LANGUAGES, DEFAULT_LANGUAGE

#: Selectable languages: code, native label, flag emoji, right-to-left flag.
LANGUAGE_CHOICES = [
    {"code": "en", "label": "English", "native": "English", "flag": "🇬🇧", "short": "EN", "rtl": False},
    {"code": "fa", "label": "Persian", "native": "فارسی", "flag": "🇮🇷", "short": "FA", "rtl": True},
    {"code": "ar", "label": "Arabic", "native": "العربية", "flag": "🇸🇦", "short": "AR", "rtl": True},
]


def normalize_lang(value):
    """Return a supported language code, defaulting to English."""
    lang = (value or DEFAULT_LANGUAGE).split("-")[0].lower()
    return lang if lang in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE


def site_settings(request):
    """Add site settings, theme and language state to all templates."""
    try:
        settings = SiteSettings.objects.first()
    except Exception:
        settings = None

    theme = request.COOKIES.get("theme", "light")
    language = normalize_lang(request.COOKIES.get("django_language", DEFAULT_LANGUAGE))
    rtl = language in RTL_LANGUAGES

    result = {
        "site_settings": settings,
        "theme": theme,
        "lang": language,
        # Text direction for <html dir="…"> and RTL stylesheets
        "is_rtl": rtl,
        "text_direction": "rtl" if rtl else "ltr",
        "languages": LANGUAGE_CHOICES,
        "current_theme": theme,
        "current_language": language,
    }

    # Sidebar badges for the custom admin panel only — two cheap COUNT
    # queries that the public site should never have to pay for.
    if request.path.startswith("/admin-panel"):
        from .models import ContactMessage, InquirySubmission
        try:
            result["unread_messages"] = ContactMessage.objects.filter(is_read=False).count()
            result["new_inquiries"] = InquirySubmission.objects.filter(
                status__in=("unassigned", "new")
            ).count()
        except Exception:
            # Tables may not exist yet during the very first migrate run.
            result["unread_messages"] = 0
            result["new_inquiries"] = 0
    return result
