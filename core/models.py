from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils.text import slugify
import os
import re

#: Company documents (Connect) are served only through the two controlled
#: view/download endpoints, never straight from the public media folder.
private_document_storage = FileSystemStorage(
    location=str(settings.BASE_DIR / "private_documents"),
    base_url=None,
)


# ──────────────────────── Language helpers ────────────────────────
SUPPORTED_LANGUAGES = ("en", "fa", "ar")
DEFAULT_LANGUAGE = "en"

# Languages that are written right-to-left
RTL_LANGUAGES = ("fa", "ar")


def is_rtl(lang):
    """True when the given language code is right-to-left."""
    return (lang or DEFAULT_LANGUAGE) in RTL_LANGUAGES


def pick_lang(obj, field, lang):
    """Return the value of ``field_<lang>`` on ``obj``.

    Falls back to the English value when the requested translation is empty,
    so a partially translated record never renders as a blank field.
    """
    if obj is None:
        return ""
    lang = (lang or DEFAULT_LANGUAGE).split("-")[0]
    if lang not in SUPPORTED_LANGUAGES:
        lang = DEFAULT_LANGUAGE

    value = getattr(obj, f"{field}_{lang}", "")
    if (value is None or value == "") and lang != DEFAULT_LANGUAGE:
        value = getattr(obj, f"{field}_{DEFAULT_LANGUAGE}", "")
    return "" if value is None else value


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated At")

    class Meta:
        abstract = True


# ──────────────────────── Colour helpers ────────────────────────
# Dashboard colour fields accept either a palette entry or a hand-typed
# value, so everything is normalised before it reaches a template.
_HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_RGB_RE = re.compile(r"^rgba?\(\s*[0-9]{1,3}\s*,\s*[0-9]{1,3}\s*,\s*[0-9]{1,3}\s*(?:,\s*(?:0|1|0?\.[0-9]{1,3})\s*)?\)$")
_NAME_RE = re.compile(r"^[a-zA-Z]{3,20}$")


def safe_css_color(value):
    """Return a CSS-safe colour string, or ``""`` when the value is unusable.

    Accepts ``#rgb``/``#rrggbb``/``#rrggbbaa`` hex codes, ``rgb()``/``rgba()``
    functions and plain colour names.  Anything else (including attempts to
    inject extra CSS declarations) is rejected.
    """
    value = (value or "").strip()
    if not value:
        return ""
    if _HEX_RE.match(value) or _RGB_RE.match(value) or _NAME_RE.match(value):
        return value
    return ""


#: Keys of the editable sections (used by :class:`SectionStyle`).
SECTION_KEYS = (
    "countdown",
    "pricing",
    "features",
    "testimonials",
    "why",
    "team",
    "services",
    "about_home",
    "newsletter",
    # ── Sections added for the six-page redesign ──
    "divisions",
    "solutions",
    "scope",
    "how_we_work",
    "who_we_work_with",
    "gcc",
    "work",
    "snapshots",
    "engagements",
    "contact_paths",
    "next_steps",
    "industries",
    "leadership",
    "standards",
    "vision_mission",
    "organization",
    "delivery",
    "service_vs_solution",
    "discovery",
    "solution_guide",
)


# ──────────────────────── Icon library ────────────────────────
#: Icons offered to services and features: value → (English label, CSS class).
#: The classes come from the bundled icomoon icon font, which inherits
#: `currentColor`, so hover/colour changes work without extra markup.
ICON_LIBRARY = {
    "gear": ("Settings/Gear", "icon-cog"),
    "star": ("Star / Quality", "icon-star"),
    "chart": ("Growth chart", "icon-line-chart"),
    "bullseye": ("Branding / Target", "icon-bullseye"),
    "rocket": ("Launch / Startup", "icon-rocket"),
    "shield": ("Trust / Security", "icon-shield"),
    "idea": ("Idea / Strategy", "icon-lightbulb-o"),
    "handshake": ("Partnership", "icon-handshake-o"),
    "users": ("Team / People", "icon-users"),
    "globe": ("Global / Web", "icon-globe"),
    "briefcase": ("Business", "icon-briefcase"),
    "camera": ("Camera / Media", "icon-camera"),
    "image": ("Image / Design", "icon-image"),
    "layers": ("Layers / Stack", "icon-layers"),
    "window": ("Website / Window", "icon-window-maximize"),
    "bag-check": ("eCommerce", "icon-shopping-bag"),
    "phone": ("Mobile / App", "icon-mobile"),
    "check": ("Check / Approval", "icon-check-circle"),
    "clock": ("Speed / Delivery", "icon-clock-o"),
    "trophy": ("Award / Result", "icon-trophy"),
    "megaphone": ("Marketing", "icon-bullhorn"),
    "code": ("Development", "icon-code"),
    "paint": ("Creative / Brand", "icon-paint-brush"),
    "search": ("Research / Analysis", "icon-search"),
}


def icon_choices(values):
    """``[(value, label), …]`` for the given :data:`ICON_LIBRARY` keys."""
    return [(value, ICON_LIBRARY[value][0]) for value in values if value in ICON_LIBRARY]


def icon_css_class(value):
    """CSS class for an icon value (``""`` when the value is unknown)."""
    entry = ICON_LIBRARY.get((value or "").strip())
    return entry[1] if entry else ""


class SiteSettings(TimestampedModel):
    """Global site settings"""
    site_name_en = models.CharField(max_length=200, default="AM Business", verbose_name="Site Name (EN)")
    site_name_fa = models.CharField(max_length=200, default="ای ام بیزینس", verbose_name="Site Name (FA)")
    site_name_ar = models.CharField(max_length=200, default="إي إم بيزنس", verbose_name="Site Name (AR)")
    logo = models.ImageField(upload_to="site/", blank=True, null=True, verbose_name="Logo")
    favicon = models.ImageField(upload_to="site/", blank=True, null=True, verbose_name="Favicon")
    meta_description_en = models.TextField(blank=True, default="", verbose_name="Meta Description (EN)")
    meta_description_fa = models.TextField(blank=True, default="", verbose_name="Meta Description (FA)")
    meta_description_ar = models.TextField(blank=True, default="", verbose_name="Meta Description (AR)")
    phone = models.CharField(max_length=50, blank=True, default="", verbose_name="Phone")
    email = models.EmailField(blank=True, default="", verbose_name="Email")
    address_en = models.TextField(blank=True, default="Muscat, Sultanate of Oman", verbose_name="Address (EN)")
    address_fa = models.TextField(blank=True, default="مسقط، سلطنت عمان", verbose_name="Address (FA)")
    address_ar = models.TextField(blank=True, default="مسقط، سلطنة عُمان", verbose_name="Address (AR)")
    copyright_text_en = models.CharField(max_length=500, blank=True, default="All rights reserved.", verbose_name="Copyright (EN)")
    copyright_text_fa = models.CharField(max_length=500, blank=True, default="همه حقوق محفوظ است.", verbose_name="Copyright (FA)")
    copyright_text_ar = models.CharField(max_length=500, blank=True, default="جميع الحقوق محفوظة.", verbose_name="Copyright (AR)")
    footer_phone = models.CharField(max_length=50, blank=True, default="+968 94 749 749", verbose_name="Footer Phone")
    footer_location = models.CharField(max_length=500, blank=True, default="Muscat, Sultanate of Oman", verbose_name="Footer Location")
    footer_location_fa = models.CharField(max_length=500, blank=True, default="مسقط، سلطنت عمان", verbose_name="Footer Location (FA)")
    footer_location_ar = models.CharField(max_length=500, blank=True, default="مسقط، سلطنة عُمان", verbose_name="Footer Location (AR)")
    footer_linkedin = models.CharField(max_length=200, blank=True, default="showcase/ambusinessintl", verbose_name="LinkedIn Username or Path",
                                       help_text="A handle, a path such as showcase/ambusinessintl, or a full URL")
    footer_whatsapp = models.CharField(max_length=50, blank=True, default="+968 94 749 749", verbose_name="WhatsApp Number")
    footer_instagram = models.CharField(max_length=200, blank=True, default="ambusinessintl", verbose_name="Instagram Username")
    footer_email = models.EmailField(blank=True, default="info@ambusinessintl.com", verbose_name="Footer Email")
    official_website = models.URLField(
        blank=True, default="https://ambusinessintl.com",
        verbose_name="Official Website",
        help_text="Public company website shown on Connect and Contact.",
    )
    notify_email = models.EmailField(
        blank=True, default="", verbose_name="Inquiry Notification Email",
        help_text="Where new inquiry notifications are sent. Leave empty to keep them in the dashboard only.",
    )
    form_success_title_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Form Success Title (EN)")
    form_success_title_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Form Success Title (FA)")
    form_success_title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Form Success Title (AR)")
    form_success_text_en = models.TextField(blank=True, default="", verbose_name="Form Success Message (EN)")
    form_success_text_fa = models.TextField(blank=True, default="", verbose_name="Form Success Message (FA)")
    form_success_text_ar = models.TextField(blank=True, default="", verbose_name="Form Success Message (AR)")
    footer_background_color = models.CharField(
        max_length=50, blank=True, default="#f7f4ef",
        verbose_name="Footer Background Colour",
        help_text="Background colour of the site footer",
    )
    footer_show_pattern = models.BooleanField(
        default=True, verbose_name="Show Footer Pattern",
        help_text="Decorative geometric texture on the footer",
    )

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name_en

    def save(self, *args, **kwargs):
        if not self.pk and SiteSettings.objects.exists():
            raise ValueError("Only one SiteSettings instance is allowed.")
        super().save(*args, **kwargs)

    def get_site_name(self, lang='en'):
        return pick_lang(self, "site_name", lang)

    def get_meta_description(self, lang='en'):
        return pick_lang(self, "meta_description", lang)

    def get_address(self, lang='en'):
        return pick_lang(self, "address", lang)

    def get_copyright_text(self, lang='en'):
        return pick_lang(self, "copyright_text", lang)

    def get_form_success_title(self, lang="en"):
        return pick_lang(self, "form_success_title", lang)

    def get_form_success_text(self, lang="en"):
        return pick_lang(self, "form_success_text", lang)

    def get_footer_location(self, lang='en'):
        """City-level location for the footer, localized when available.

        The English column is ``footer_location`` (no suffix), so it cannot go
        through :func:`pick_lang`, which would look for ``footer_location_en``
        and return an empty string — the reason the footer showed no location
        at all after the review.
        """
        lang = (lang or "en").split("-")[0]
        if lang == "en":
            return self.footer_location or ""
        return (
            getattr(self, f"footer_location_{lang}", "")
            or self.footer_location
            or ""
        )

    @property
    def footer_bg_color(self):
        return safe_css_color(self.footer_background_color) or "#f7f4ef"


class SocialLink(TimestampedModel):
    PLATFORM_CHOICES = [
        ("facebook", "Facebook"),
        ("twitter", "Twitter/X"),
        ("linkedin", "LinkedIn"),
        ("instagram", "Instagram"),
        ("dribbble", "Dribbble"),
        ("youtube", "YouTube"),
        ("telegram", "Telegram"),
        ("whatsapp", "WhatsApp"),
        ("github", "GitHub"),
        ("phone", "Phone"),
        ("location", "Location"),
        ("email", "Email"),
        ("other", "Other"),
    ]
    platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES, verbose_name="Platform")
    url = models.URLField(verbose_name="URL", blank=True, default="#")
    icon_class = models.CharField(max_length=100, blank=True, default="", verbose_name="Icon Class",
                                  help_text="Custom icon class (e.g., icon-facebook)")
    icon_image = models.ImageField(upload_to="social-icons/", blank=True, null=True, verbose_name="Custom Icon Image",
                                   help_text="Upload a custom icon image (overrides icon class)")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Social Link"
        verbose_name_plural = "Social Links"
        ordering = ["order"]

    #: Icon font class per platform, used by the footer when the editor has not
    #: supplied a custom `icon_class` or an uploaded `icon_image`.
    PLATFORM_ICON_CLASSES = {
        "facebook": "icon-facebook",
        "twitter": "icon-x-twitter",
        "linkedin": "icon-linkedin",
        "instagram": "icon-instagram",
        "dribbble": "icon-dribbble",
        "youtube": "icon-youtube",
        "telegram": "icon-telegram",
        "whatsapp": "icon-whatsapp",
        "github": "icon-github",
        "phone": "icon-phone",
        "location": "icon-pin_drop",
        "email": "icon-envelope",
        "other": "icon-link",
    }

    #: Platforms that should stay in the same tab (no target="_blank").
    SAME_TAB_PLATFORMS = ("phone", "email")

    def __str__(self):
        return f"{self.platform}: {self.url}"

    @property
    def icon_css_class(self):
        """The class the footer puts on the icon span."""
        return self.icon_class or self.PLATFORM_ICON_CLASSES.get(self.platform, "icon-link")

    @property
    def opens_new_tab(self):
        """False for tel:/mailto: style links."""
        return self.platform not in self.SAME_TAB_PLATFORMS


class Navigation(TimestampedModel):
    """Main navigation menu"""
    title_en = models.CharField(max_length=100, verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=100, verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=100, blank=True, default="", verbose_name="Title (AR)")
    url = models.CharField(max_length=500, default="#", verbose_name="URL")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True, blank=True,
                               related_name="children", verbose_name="Parent Menu")

    class Meta:
        verbose_name = "Navigation Item"
        verbose_name_plural = "Navigation Items"
        ordering = ["order"]

    def __str__(self):
        return self.title_en

    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)


class HeroSection(TimestampedModel):
    """Hero/banner section for a page.

    ``page`` is the key the frontend looks a hero up by
    (see ``core.views_frontend``):

    * one of :attr:`ROUTED_PAGES` — the four pages with a hard-coded route
    * a CMS page's **slug** — ``frontend_page`` looks up ``page=<slug>``, so a
      hero added for ``portfolio`` appears on ``/page/portfolio/``
    * :attr:`FALLBACK_PAGE` (``custom``) — used by any CMS page that has no
      hero of its own

    The dashboard builds its "Page" dropdown from exactly those values, so a
    hero can never be created for a page that does not exist.
    """
    #: Pages that have their own route in core.views_frontend.
    ROUTED_PAGES = [
        ("home", "Home"),
        ("about", "About"),
        ("services", "Services"),
        ("solutions", "Solutions"),
        ("work", "Work"),
        ("contact", "Contact"),
    ]
    #: Catch-all hero for CMS pages that have no hero of their own.
    FALLBACK_PAGE = ("custom", "Other / Custom Page")

    PAGE_CHOICES = ROUTED_PAGES + [FALLBACK_PAGE]

    page = models.CharField(max_length=50, choices=PAGE_CHOICES, unique=True, verbose_name="Page")
    heading_en = models.CharField(max_length=300, verbose_name="Heading (EN)")
    heading_fa = models.CharField(max_length=300, verbose_name="Heading (FA)")
    heading_ar = models.CharField(max_length=300, blank=True, default="", verbose_name="Heading (AR)")
    subheading_en = models.CharField(max_length=300, blank=True, default="", verbose_name="Subheading (EN)")
    subheading_fa = models.CharField(max_length=300, blank=True, default="", verbose_name="Subheading (FA)")
    subheading_ar = models.CharField(max_length=300, blank=True, default="", verbose_name="Subheading (AR)")
    background_image = models.ImageField(upload_to="hero/", blank=True, null=True, verbose_name="Background Image")
    cta_text_en = models.CharField(max_length=100, blank=True, default="", verbose_name="CTA Text (EN)")
    cta_text_fa = models.CharField(max_length=100, blank=True, default="", verbose_name="CTA Text (FA)")
    cta_text_ar = models.CharField(max_length=100, blank=True, default="", verbose_name="CTA Text (AR)")
    cta_url = models.CharField(max_length=500, blank=True, default="#", verbose_name="CTA URL")
    heading_font_size = models.PositiveIntegerField(
        default=85, verbose_name="Heading Font Size (px)",
        help_text="Desktop size for the main hero heading (e.g. AM BUSINESS). Mobile scales down automatically.",
    )
    subheading_font_size = models.PositiveIntegerField(
        default=53, verbose_name="Subheading Font Size (px)",
        help_text="Desktop size for the hero tagline under the heading. Mobile scales down automatically.",
    )
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "Hero Section"
        verbose_name_plural = "Hero Sections"

    def __str__(self):
        return f"{self.page} Hero"

    def get_page_label(self):
        """Human label for ``page``, resolving a CMS slug to the page title."""
        labels = dict(self.PAGE_CHOICES)
        if self.page in labels:
            return labels[self.page]
        page = Page.objects.filter(slug=self.page).first()
        if page:
            return f"{page.title_en} (/page/{page.slug}/)"
        return self.page

    @property
    def page_exists(self):
        """False when this hero points at a page that no longer exists."""
        if self.page in dict(self.PAGE_CHOICES):
            return True
        return Page.objects.filter(slug=self.page).exists()

    def get_heading(self, lang='en'):
        return pick_lang(self, "heading", lang)

    def get_subheading(self, lang='en'):
        return pick_lang(self, "subheading", lang)

    def get_cta_text(self, lang='en'):
        return pick_lang(self, "cta_text", lang)


class Service(TimestampedModel):
    """Services offered"""
    ICON_CHOICES = [
        ("camera", "Camera"),
        ("gear", "Settings/Gear"),
        ("image", "Image"),
        ("layers", "Layers"),
        ("window", "Window/Web"),
        ("bag-check", "eCommerce"),
        ("bullseye", "Branding"),
        ("phone", "Mobile"),
    ]
    #: Icon-font class rendered for each choice. Font icons inherit
    #: `currentColor`, so the hover colour change works out of the box.
    ICON_CLASSES = {value: ICON_LIBRARY[value][1] for value in (
        "camera", "gear", "image", "layers", "window", "bag-check", "bullseye", "phone")}
    title_en = models.CharField(max_length=200, verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (AR)")
    description_en = models.TextField(verbose_name="Description (EN)")
    description_fa = models.TextField(verbose_name="Description (FA)")
    description_ar = models.TextField(blank=True, default="", verbose_name="Description (AR)")
    icon = models.CharField(max_length=50, choices=ICON_CHOICES, default="gear", verbose_name="Icon")
    custom_svg = models.TextField(blank=True, default="", verbose_name="Custom SVG Icon",
                                  help_text="Paste custom SVG code here (overrides icon selection)")
    custom_icon = models.ImageField(upload_to="services/icons/", blank=True, null=True, verbose_name="Custom Icon Image",
                                    help_text="Upload a custom icon image (overrides icon selection)")
    image = models.ImageField(upload_to="services/", blank=True, null=True, verbose_name="Image")
    url = models.CharField(max_length=500, blank=True, default="", verbose_name="Link URL",
                           help_text="Optional — makes the whole card a link, for example "
                                     "/page/portfolio/ or https://example.com")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name="Slug")

    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"
        ordering = ["order"]

    def __str__(self):
        return self.title_en

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title_en)
        original_slug = self.slug
        counter = 1
        while Service.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            self.slug = f"{original_slug}-{counter}"
            counter += 1
        super().save(*args, **kwargs)

    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)

    def get_description(self, lang='en'):
        return pick_lang(self, "description", lang)

    @property
    def icon_class(self):
        """Icon-font class for the selected icon (falls back to the gear)."""
        return self.ICON_CLASSES.get(self.icon or "", self.ICON_CLASSES["gear"])

    @property
    def has_custom_svg(self):
        return bool((self.custom_svg or "").strip())


class AboutSection(TimestampedModel):
    """About page section"""
    title_en = models.CharField(max_length=200, default="About Us", verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, default="درباره ما", verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="من نحن", verbose_name="Title (AR)")
    content_en = models.TextField(verbose_name="Content (EN)")
    content_fa = models.TextField(verbose_name="Content (FA)")
    content_ar = models.TextField(blank=True, default="", verbose_name="Content (AR)")
    image = models.ImageField(upload_to="about/", blank=True, null=True, verbose_name="Image")
    who_we_are_en = models.TextField(blank=True, default="", verbose_name="Who We Are (EN)")
    who_we_are_fa = models.TextField(blank=True, default="", verbose_name="Who We Are (FA)")
    who_we_are_ar = models.TextField(blank=True, default="", verbose_name="Who We Are (AR)")
    we_are_expert_en = models.TextField(blank=True, default="", verbose_name="We Are Expert (EN)")
    we_are_expert_fa = models.TextField(blank=True, default="", verbose_name="We Are Expert (FA)")
    we_are_expert_ar = models.TextField(blank=True, default="", verbose_name="We Are Expert (AR)")
    why_choose_us_title_en = models.CharField(max_length=200, blank=True, default="Why Choose Us",
                                               verbose_name="Why Choose Us Title (EN)")
    why_choose_us_title_fa = models.CharField(max_length=200, blank=True, default="چرا ما را انتخاب کنید",
                                               verbose_name="Why Choose Us Title (FA)")
    why_choose_us_title_ar = models.CharField(max_length=200, blank=True, default="لماذا تختارنا",
                                               verbose_name="Why Choose Us Title (AR)")
    why_choose_us_content_en = models.TextField(blank=True, default="", verbose_name="Why Choose Us Content (EN)")
    why_choose_us_content_fa = models.TextField(blank=True, default="", verbose_name="Why Choose Us Content (FA)")
    why_choose_us_content_ar = models.TextField(blank=True, default="", verbose_name="Why Choose Us Content (AR)")
    why_choose_us_image = models.ImageField(upload_to="about/", blank=True, null=True,
                                            verbose_name="Why Choose Us Image")
    cta_text_en = models.CharField(max_length=100, blank=True, default="Get Started", verbose_name="CTA Text (EN)")
    cta_text_fa = models.CharField(max_length=100, blank=True, default="شروع کنید", verbose_name="CTA Text (FA)")
    cta_text_ar = models.CharField(max_length=100, blank=True, default="ابدأ الآن", verbose_name="CTA Text (AR)")
    cta_url = models.CharField(max_length=500, blank=True, default="#", verbose_name="CTA URL")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "About Section"
        verbose_name_plural = "About Sections"

    def __str__(self):
        return self.title_en

    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)

    def get_content(self, lang='en'):
        return pick_lang(self, "content", lang)

    def get_who_we_are(self, lang='en'):
        return pick_lang(self, "who_we_are", lang)

    def get_we_are_expert(self, lang='en'):
        return pick_lang(self, "we_are_expert", lang)

    def get_why_title(self, lang='en'):
        return pick_lang(self, "why_choose_us_title", lang)

    def get_why_content(self, lang='en'):
        return pick_lang(self, "why_choose_us_content", lang)

    def get_cta_text(self, lang='en'):
        return pick_lang(self, "cta_text", lang)

    def save(self, *args, **kwargs):
        if not self.pk and AboutSection.objects.exists():
            raise ValueError("Only one AboutSection instance is allowed.")
        super().save(*args, **kwargs)


class StatCounter(TimestampedModel):
    """Statistics/counters on About page"""
    label_en = models.CharField(max_length=200, verbose_name="Label (EN)")
    label_fa = models.CharField(max_length=200, verbose_name="Label (FA)")
    label_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Label (AR)")
    value = models.PositiveIntegerField(default=0, verbose_name="Value")
    icon_class = models.CharField(max_length=100, blank=True, default="", verbose_name="Icon Class")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Stat Counter"
        verbose_name_plural = "Stat Counters"
        ordering = ["order"]

    def __str__(self):
        return f"{self.label_en}: {self.value}"

    def get_label(self, lang='en'):
        return pick_lang(self, "label", lang)


class Feature(TimestampedModel):
    """Feature items (More Features section)"""
    ICON_CHOICES = icon_choices([
        "star", "chart", "bullseye", "rocket", "shield", "idea", "handshake",
        "users", "globe", "briefcase", "camera", "image", "layers", "window",
        "bag-check", "phone", "check", "clock", "trophy", "megaphone", "code",
        "paint", "search", "gear",
        "",
    ])
    title_en = models.CharField(max_length=200, verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (AR)")
    description_en = models.TextField(verbose_name="Description (EN)")
    description_fa = models.TextField(verbose_name="Description (FA)")
    description_ar = models.TextField(blank=True, default="", verbose_name="Description (AR)")
    icon = models.CharField(max_length=100, choices=ICON_CHOICES, blank=True, default="",
                            verbose_name="Icon",
                            help_text="Pick one of the built-in icons, or upload/paste your own below.")
    custom_svg = models.TextField(blank=True, default="", verbose_name="Custom SVG Icon",
                                  help_text="Paste SVG code here — it takes precedence over the icon above.")
    custom_icon = models.ImageField(upload_to="features/icons/", blank=True, null=True,
                                    verbose_name="Custom Icon Image",
                                    help_text="Upload an icon image (PNG/SVG). Takes precedence over everything above.")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Feature"
        verbose_name_plural = "Features"
        ordering = ["order"]

    def __str__(self):
        return self.title_en

    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)

    def get_description(self, lang='en'):
        return pick_lang(self, "description", lang)

    @property
    def icon_class(self):
        """Icon-font class for the selected icon (``""`` when unusable).

        Older rows stored a bare name such as ``star`` that never resolved to
        a font class — those now simply render no icon box at all instead of
        an empty coloured square.
        """
        return icon_css_class(self.icon)

    @property
    def has_custom_svg(self):
        return bool((self.custom_svg or "").strip())

    @property
    def has_icon(self):
        """True when anything at all should be drawn above the title."""
        return bool(self.custom_icon or self.has_custom_svg or self.icon_class)


class PricingPlan(TimestampedModel):
    """Pricing / package cards.

    The visible "price" line is free text (``price_text_*``) so editors can
    write amounts, ranges, "Contact us", option lists, etc.  The legacy
    ``price`` / ``currency`` / ``cents`` fields are kept only as a fallback
    for older rows that have not been migrated yet.
    """
    name_en = models.CharField(max_length=200, verbose_name="Name (EN)")
    name_fa = models.CharField(max_length=200, verbose_name="Name (FA)")
    name_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (AR)")
    description_en = models.TextField(verbose_name="Description (EN)")
    description_fa = models.TextField(verbose_name="Description (FA)")
    description_ar = models.TextField(blank=True, default="", verbose_name="Description (AR)")
    price_text_en = models.CharField(max_length=300, blank=True, default="", verbose_name="Price / Options (EN)",
                                     help_text="Free text shown on the card — e.g. \"$975\", \"From $500\", or an options line.")
    price_text_fa = models.CharField(max_length=300, blank=True, default="", verbose_name="Price / Options (FA)")
    price_text_ar = models.CharField(max_length=300, blank=True, default="", verbose_name="Price / Options (AR)")
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, default=None,
                                verbose_name="Price (legacy)")
    currency = models.CharField(max_length=10, blank=True, default="", verbose_name="Currency (legacy)")
    cents = models.CharField(max_length=5, blank=True, default="", verbose_name="Cents (legacy)")
    is_popular = models.BooleanField(default=False, verbose_name="Is Popular (Highlighted)")
    button_text_en = models.CharField(max_length=100, default="Buy", verbose_name="Button Text (EN)")
    button_text_fa = models.CharField(max_length=100, default="خرید", verbose_name="Button Text (FA)")
    button_text_ar = models.CharField(max_length=100, blank=True, default="", verbose_name="Button Text (AR)")
    button_url = models.CharField(max_length=500, blank=True, default="#", verbose_name="Button URL")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Pricing Plan"
        verbose_name_plural = "Pricing Plans"
        ordering = ["order"]

    def __str__(self):
        label = (self.price_text_en or "").strip()
        if not label and self.price is not None:
            label = f"{self.currency}{self.price}{self.cents}"
        return f"{self.name_en} - {label}" if label else self.name_en

    def get_name(self, lang='en'):
        return pick_lang(self, "name", lang)

    def get_description(self, lang='en'):
        return pick_lang(self, "description", lang)

    def get_button_text(self, lang='en'):
        return pick_lang(self, "button_text", lang)

    def get_price_text(self, lang='en'):
        """Visible price/options line for the active language.

        Only the free-text fields are used.  An empty value means "hide the
        price line" — legacy numeric fields must not resurrect a previous
        amount (e.g. ``000`` from ``price=0`` + ``cents=00``).
        """
        return (pick_lang(self, "price_text", lang) or "").strip()


class Testimonial(TimestampedModel):
    """Customer testimonials"""
    quote_en = models.TextField(blank=True, default="", verbose_name="Quote (EN)")
    quote_fa = models.TextField(blank=True, default="", verbose_name="Quote (FA)")
    quote_ar = models.TextField(blank=True, default="", verbose_name="Quote (AR)")
    author_name = models.CharField(max_length=200, verbose_name="Author Name")
    author_role_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Author Role (EN)")
    author_role_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Author Role (FA)")
    author_role_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Author Role (AR)")
    author_image = models.ImageField(upload_to="testimonials/", blank=True, null=True, verbose_name="Author Image")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Testimonial"
        verbose_name_plural = "Testimonials"
        ordering = ["order"]

    def __str__(self):
        return f"{self.author_name}"

    def get_quote(self, lang='en'):
        return pick_lang(self, "quote", lang)

    def get_role(self, lang='en'):
        return pick_lang(self, "author_role", lang)


class TeamMember(TimestampedModel):
    """Team members"""
    name = models.CharField(max_length=200, verbose_name="Name")
    position_en = models.CharField(max_length=200, verbose_name="Position (EN)")
    position_fa = models.CharField(max_length=200, verbose_name="Position (FA)")
    position_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Position (AR)")
    bio_en = models.TextField(verbose_name="Bio (EN)")
    bio_fa = models.TextField(verbose_name="Bio (FA)")
    bio_ar = models.TextField(blank=True, default="", verbose_name="Bio (AR)")
    image = models.ImageField(upload_to="team/", blank=True, null=True, verbose_name="Photo")
    photo_square = models.ImageField(upload_to="team/", blank=True, null=True, verbose_name="Square Photo")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"
        ordering = ["order"]

    def __str__(self):
        return self.name

    def get_position(self, lang='en'):
        return pick_lang(self, "position", lang)

    def get_bio(self, lang='en'):
        return pick_lang(self, "bio", lang)


class ContactMessage(TimestampedModel):
    """Contact form messages"""
    name = models.CharField(max_length=200, verbose_name="Name")
    email = models.EmailField(verbose_name="Email")
    subject = models.CharField(max_length=300, blank=True, default="", verbose_name="Subject")
    message = models.TextField(verbose_name="Message")
    is_read = models.BooleanField(default=False, verbose_name="Is Read")
    is_replied = models.BooleanField(default=False, verbose_name="Is Replied")

    class Meta:
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.subject or self.message[:50]}"


class NewsletterSubscriber(TimestampedModel):
    """Newsletter subscribers"""
    name = models.CharField(max_length=200, verbose_name="Name")
    email = models.EmailField(unique=True, verbose_name="Email")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "Newsletter Subscriber"
        verbose_name_plural = "Newsletter Subscribers"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.email})"


class EventCountdown(TimestampedModel):
    """Event countdown for homepage"""
    IMAGE_POSITION_CHOICES = [
        ("right", "Right side"),
        ("left", "Left side"),
    ]
    event_date = models.DateTimeField(verbose_name="Event Date")
    ended_message_en = models.CharField(max_length=300, default="We are sorry, Event ended!",
                                         verbose_name="Ended Message (EN)")
    ended_message_fa = models.CharField(max_length=300, default="متأسفیم، رویداد تمام شده است!",
                                         verbose_name="Ended Message (FA)")
    ended_message_ar = models.CharField(max_length=300, blank=True, default="نأسف، انتهى الحدث!",
                                         verbose_name="Ended Message (AR)")
    cta_text_en = models.CharField(max_length=100, default="Get Started", verbose_name="CTA Text (EN)")
    cta_text_fa = models.CharField(max_length=100, default="شروع کنید", verbose_name="CTA Text (FA)")
    cta_text_ar = models.CharField(max_length=100, blank=True, default="ابدأ الآن", verbose_name="CTA Text (AR)")
    cta_url = models.CharField(max_length=500, blank=True, default="#", verbose_name="CTA URL")
    image = models.ImageField(upload_to="countdown/", blank=True, null=True, verbose_name="Image",
                              help_text="Shown next to the countdown text (for example the company or event photo)")
    image_position = models.CharField(max_length=10, choices=IMAGE_POSITION_CHOICES, default="right",
                                      verbose_name="Image Position")
    image_alt_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Image Alt Text (EN)")
    image_alt_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Image Alt Text (FA)")
    image_alt_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Image Alt Text (AR)")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "Home Intro (below Hero)"
        verbose_name_plural = "Home Intro (below Hero)"

    def __str__(self):
        return f"Home Intro - {self.event_date}"

    def get_ended_message(self, lang='en'):
        return pick_lang(self, "ended_message", lang)

    def get_cta_text(self, lang='en'):
        return pick_lang(self, "cta_text", lang)

    def get_image_alt(self, lang='en'):
        return pick_lang(self, "image_alt", lang)

    def save(self, *args, **kwargs):
        if not self.pk and EventCountdown.objects.exists():
            raise ValueError("Only one EventCountdown instance is allowed.")
        super().save(*args, **kwargs)


class Page(TimestampedModel):
    """CMS Pages"""
    title_en = models.CharField(max_length=200, verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (AR)")
    slug = models.SlugField(max_length=200, unique=True, verbose_name="Slug")
    content_en = models.TextField(verbose_name="Content (EN)")
    content_fa = models.TextField(verbose_name="Content (FA)")
    content_ar = models.TextField(blank=True, default="", verbose_name="Content (AR)")
    meta_title_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Meta Title (EN)")
    meta_title_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Meta Title (FA)")
    meta_title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Meta Title (AR)")
    meta_description_en = models.TextField(blank=True, default="", verbose_name="Meta Description (EN)")
    meta_description_fa = models.TextField(blank=True, default="", verbose_name="Meta Description (FA)")
    meta_description_ar = models.TextField(blank=True, default="", verbose_name="Meta Description (AR)")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    show_in_menu = models.BooleanField(default=False, verbose_name="Show in Navigation")

    class Meta:
        verbose_name = "Page"
        verbose_name_plural = "Pages"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title_en

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title_en)
        original_slug = self.slug
        counter = 1
        while Page.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            self.slug = f"{original_slug}-{counter}"
            counter += 1
        super().save(*args, **kwargs)

    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)

    def get_content(self, lang='en'):
        return pick_lang(self, "content", lang)

    def get_meta_title(self, lang='en'):
        return pick_lang(self, "meta_title", lang)

    def get_meta_description(self, lang='en'):
        return pick_lang(self, "meta_description", lang)


class HomeSection(TimestampedModel):
    """The picture (and, for the About block, the button) of a homepage block.

    The headings and the body text of these blocks are edited on the
    "Sections & Backgrounds" page together with every other section, so they
    are not duplicated here.
    """
    SECTION_TYPES = [
        ("home_about", "Home About Section"),
        ("home_why", "Home Why Choose Us"),
    ]
    section_type = models.CharField(max_length=50, choices=SECTION_TYPES, unique=True, verbose_name="Section Type")
    image = models.ImageField(upload_to="home/", blank=True, null=True, verbose_name="Image",
                              help_text="Shown beside the text of this block")
    cta_text_en = models.CharField(max_length=100, blank=True, default="Get Started", verbose_name="CTA Text (EN)")
    cta_text_fa = models.CharField(max_length=100, blank=True, default="شروع کنید", verbose_name="CTA Text (FA)")
    cta_text_ar = models.CharField(max_length=100, blank=True, default="ابدأ الآن", verbose_name="CTA Text (AR)")
    cta_url = models.CharField(max_length=500, blank=True, default="#", verbose_name="CTA URL")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "Home Section"
        verbose_name_plural = "Home Sections"

    def __str__(self):
        return f"{self.get_section_type_display()}"

    def get_cta_text(self, lang='en'):
        return pick_lang(self, "cta_text", lang)


class SectionStyle(TimestampedModel):
    """Appearance (background, colours) and headings of a homepage section.

    One row per section key.  Empty colour/heading fields mean "keep the
    theme default", so an untouched install renders exactly like before.
    """

    SECTION_CHOICES = [
        ("countdown", "Home Intro (below Hero)"),
        ("pricing", "Pricing"),
        ("features", "More Features"),
        ("testimonials", "Testimonials"),
        ("why", "Why AM Business"),
        ("team", "Team"),
        ("services", "Services"),
        ("about_home", "Home About (second block)"),
        ("newsletter", "Newsletter"),
        # ── Sections added for the six-page redesign ──
        ("divisions", "Four Integrated Divisions"),
        ("solutions", "Business Solutions"),
        ("scope", "Build Your Own Scope"),
        ("how_we_work", "How We Work"),
        ("who_we_work_with", "Who We Work With"),
        ("gcc", "Oman-Based · GCC-Focused"),
        ("work", "Selected Creative Work"),
        ("snapshots", "Engagement Snapshots"),
        ("engagements", "Engagement Models"),
        ("contact_paths", "Contact — Three Paths"),
        ("next_steps", "Contact — What Happens Next"),
        ("industries", "Selected Industry Focus"),
        ("leadership", "Leadership & Management"),
        ("standards", "Our Standard"),
        ("vision_mission", "Vision & Mission"),
        ("organization", "Organization & Core Functions"),
        ("delivery", "How We Deliver"),
        ("service_vs_solution", "Service vs Solution"),
        ("discovery", "How We Recommend"),
        ("solution_guide", "Quick Solution Guide"),
    ]

    section = models.CharField(max_length=50, choices=SECTION_CHOICES, unique=True, verbose_name="Section")

    # ── Headings (all optional — blank keeps the built-in default) ──
    subheading_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Subheading (EN)")
    subheading_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Subheading (FA)")
    subheading_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Subheading (AR)")
    title_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (AR)")
    subtitle_en = models.TextField(blank=True, default="", verbose_name="Description (EN)")
    subtitle_fa = models.TextField(blank=True, default="", verbose_name="Description (FA)")
    subtitle_ar = models.TextField(blank=True, default="", verbose_name="Description (AR)")

    # ── Background & colours ──
    background_color = models.CharField(max_length=50, blank=True, default="", verbose_name="Background Colour",
                                        help_text="Pick from the palette or type a value such as #400a56")
    background_image = models.ImageField(upload_to="sections/backgrounds/", blank=True, null=True,
                                         verbose_name="Background Image",
                                         help_text="Overrides the background colour")
    overlay_color = models.CharField(max_length=50, blank=True, default="", verbose_name="Overlay Colour")
    overlay_opacity = models.PositiveIntegerField(default=0, verbose_name="Overlay Opacity (%)",
                                                  help_text="0 = no overlay, 90 = almost opaque")
    text_color = models.CharField(max_length=50, blank=True, default="", verbose_name="Body Text Colour")
    heading_color = models.CharField(max_length=50, blank=True, default="", verbose_name="Heading Colour")
    card_background = models.CharField(max_length=50, blank=True, default="", verbose_name="Card Background")
    card_text_color = models.CharField(max_length=50, blank=True, default="", verbose_name="Card Text Colour")

    show_pattern = models.BooleanField(default=True, verbose_name="Show Decorative Pattern")
    item_limit = models.PositiveIntegerField(
        default=0, verbose_name="Items to Show",
        help_text="How many cards/items of this section appear on the website. 0 = show every active item.")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "Section Appearance"
        verbose_name_plural = "Sections & Backgrounds"
        ordering = ["section"]

    def __str__(self):
        return self.get_section_display()

    # ── Heading helpers ──
    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)

    def get_subheading(self, lang='en'):
        return pick_lang(self, "subheading", lang)

    def get_subtitle(self, lang='en'):
        return pick_lang(self, "subtitle", lang)

    # ── Colour helpers (all sanitised) ──
    @property
    def bg_color(self):
        return safe_css_color(self.background_color)

    @property
    def overlay(self):
        return safe_css_color(self.overlay_color)

    @property
    def body_color(self):
        return safe_css_color(self.text_color)

    @property
    def title_color(self):
        return safe_css_color(self.heading_color)

    @property
    def card_bg(self):
        return safe_css_color(self.card_background)

    @property
    def card_text(self):
        return safe_css_color(self.card_text_color)

    def style_attribute(self):
        """CSS custom properties for the section wrapper (safe to inline).

        Only sanitised colour values are emitted, so the result contains no
        characters that HTML escaping would alter.

        ``--am-heading`` / ``--am-text`` are always set so a nested section
        (e.g. Why inside Services) cannot inherit a parent section's colours.
        """
        declarations = [
            f"--am-heading:{self.title_color or 'var(--am-heading-default)'}",
            f"--am-text:{self.body_color or 'var(--am-text-default)'}",
        ]
        if self.card_bg:
            declarations.append(f"--am-card-bg:{self.card_bg}")
        if self.card_text:
            declarations.append(f"--am-card-text:{self.card_text}")
        if self.overlay:
            opacity = max(0, min(100, self.overlay_opacity or 0)) / 100
            declarations.append(f"--am-overlay:{self.overlay}")
            declarations.append(f"--am-overlay-opacity:{opacity}")
        return ";".join(declarations)


def get_sections(create_missing=False, active_only=False):
    """Return ``{section_key: SectionStyle}`` for every editable section.

    With ``active_only=True`` the rows switched off in the dashboard are left
    out, so the website falls back to the theme defaults for those sections.
    """
    queryset = SectionStyle.objects.all()
    if active_only:
        queryset = queryset.filter(is_active=True)
    existing = {style.section: style for style in queryset}
    if create_missing:
        for key in SECTION_KEYS:
            if key not in existing:
                existing[key] = SectionStyle.objects.create(section=key)
    return existing


# ════════════════════════════════════════════════════════════════════════
#  AM BUSINESS — Solutions / Work / Industries / Leadership / Inquiries
#  Models backing the six-page website described in the client handoff.
# ════════════════════════════════════════════════════════════════════════

#: The four business divisions shown across the site.
DIVISION_CHOICES = [
    ("strategy", "AM Strategy & Advisory"),
    ("creative", "AM Creative Studio"),
    ("marketing", "AM Marketing & Growth"),
    ("digital", "AM Digital & AI Solutions"),
]

#: The four integrated business solutions (AM Launch / Boost / Next / Icon).
SOLUTION_KEYS = [
    ("launch", "AM Launch"),
    ("boost", "AM Boost"),
    ("next", "AM Next"),
    ("icon", "AM Icon"),
]


class Solution(TimestampedModel):
    """One of the four integrated Business Solutions.

    Each solution carries the structured copy from the handoff: who it is
    for, why it exists, what happens without a clear approach, the
    approach steps and the potential capabilities.
    """

    key = models.CharField(max_length=20, choices=SOLUTION_KEYS, unique=True, verbose_name="Solution")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    # ── Headline ──
    name_en = models.CharField(max_length=100, default="AM Launch", verbose_name="Name (EN)")
    name_fa = models.CharField(max_length=100, blank=True, default="", verbose_name="Name (FA)")
    name_ar = models.CharField(max_length=100, blank=True, default="", verbose_name="Name (AR)")
    tagline_en = models.CharField(max_length=200, default="", verbose_name="Tagline (EN)")
    tagline_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Tagline (FA)")
    tagline_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Tagline (AR)")
    intro_en = models.TextField(blank=True, default="", verbose_name="Intro (EN)")
    intro_fa = models.TextField(blank=True, default="", verbose_name="Intro (FA)")
    intro_ar = models.TextField(blank=True, default="", verbose_name="Intro (AR)")

    # ── The "you may need this if" bullet list (one per line) ──
    signs_en = models.TextField(blank=True, default="", verbose_name="You May Need This If (EN)")
    signs_fa = models.TextField(blank=True, default="", verbose_name="You May Need This If (FA)")
    signs_ar = models.TextField(blank=True, default="", verbose_name="You May Need This If (AR)")

    # ── Why / Without a clear approach / Approach ──
    why_en = models.TextField(blank=True, default="", verbose_name="Why This Solution? (EN)")
    why_fa = models.TextField(blank=True, default="", verbose_name="Why This Solution? (FA)")
    why_ar = models.TextField(blank=True, default="", verbose_name="Why This Solution? (AR)")
    without_en = models.TextField(blank=True, default="",
                                   verbose_name="What Can Happen Without A Clear Approach? (EN)")
    without_fa = models.TextField(blank=True, default="",
                                   verbose_name="What Can Happen Without A Clear Approach? (FA)")
    without_ar = models.TextField(blank=True, default="",
                                   verbose_name="What Can Happen Without A Clear Approach? (AR)")
    approach_en = models.CharField(max_length=300, blank=True, default="",
                                   verbose_name="How AM Business Approaches It (EN)")
    approach_fa = models.CharField(max_length=300, blank=True, default="",
                                   verbose_name="How AM Business Approaches It (FA)")
    approach_ar = models.CharField(max_length=300, blank=True, default="",
                                   verbose_name="How AM Business Approaches It (AR)")
    capabilities_en = models.TextField(blank=True, default="", verbose_name="Potential Capabilities (EN)")
    capabilities_fa = models.TextField(blank=True, default="", verbose_name="Potential Capabilities (FA)")
    capabilities_ar = models.TextField(blank=True, default="", verbose_name="Potential Capabilities (AR)")

    # ── The short "which situation sounds like yours?" blurb ──
    situation_en = models.TextField(blank=True, default="", verbose_name="Situation Blurb (EN)")
    situation_fa = models.TextField(blank=True, default="", verbose_name="Situation Blurb (FA)")
    situation_ar = models.TextField(blank=True, default="", verbose_name="Situation Blurb (AR)")
    situation_tags_en = models.CharField(max_length=300, blank=True, default="",
                                         verbose_name="Situation Tags (EN)")
    situation_tags_fa = models.CharField(max_length=300, blank=True, default="",
                                         verbose_name="Situation Tags (FA)")
    situation_tags_ar = models.CharField(max_length=300, blank=True, default="",
                                         verbose_name="Situation Tags (AR)")

    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "Business Solution"
        verbose_name_plural = "Business Solutions"
        ordering = ["order", "id"]

    def __str__(self):
        return self.name_en

    # ── Language-aware accessors ──
    def get_name(self, lang='en'):
        return pick_lang(self, "name", lang)

    def get_tagline(self, lang='en'):
        return pick_lang(self, "tagline", lang)

    def get_intro(self, lang='en'):
        return pick_lang(self, "intro", lang)

    def get_why(self, lang='en'):
        return pick_lang(self, "why", lang)

    def get_without(self, lang='en'):
        return pick_lang(self, "without", lang)

    def get_approach(self, lang='en'):
        return pick_lang(self, "approach", lang)

    def get_capabilities(self, lang='en'):
        return pick_lang(self, "capabilities", lang)

    def get_situation(self, lang='en'):
        return pick_lang(self, "situation", lang)

    def get_situation_tags(self, lang='en'):
        return pick_lang(self, "situation_tags", lang)

    def get_signs_list(self, lang='en'):
        """The bullet list, one entry per line."""
        raw = pick_lang(self, "signs", lang)
        return [line.strip() for line in raw.splitlines() if line.strip()]

    def get_capabilities_list(self, lang='en'):
        """Capabilities separated by ``;`` (the handoff uses that separator)."""
        raw = pick_lang(self, "capabilities", lang)
        parts = [p.strip() for p in raw.replace("\n", ";").split(";") if p.strip()]
        return parts

    def get_approach_steps(self, lang='en'):
        """The arrow-separated approach: ``A → B → C``."""
        raw = pick_lang(self, "approach", lang)
        parts = [p.strip() for p in raw.replace("\n", "→").split("→") if p.strip()]
        return parts

    def get_situation_tags_list(self, lang='en'):
        raw = pick_lang(self, "situation_tags", lang)
        return [p.strip() for p in raw.replace("\n", ";").split(";") if p.strip()]


class WorkItem(TimestampedModel):
    """A piece of selected creative work shown on the Work page.

    The handoff is explicit that nothing may be invented here, so every
    field is optional and a record without an image simply renders as a
    neutral "awaiting approved image" tile.
    """

    CATEGORY_CHOICES = [
        ("videography", "Videography"),
        ("photography", "Photography"),
        ("brand", "Brand & Visual Design"),
        ("content", "Content Production"),
        ("corporate", "Corporate & Commercial Creative"),
    ]

    title_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (AR)")
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="brand",
                                verbose_name="Category")
    category_label_en = models.CharField(max_length=100, blank=True, default="",
                                         verbose_name="Category Label (EN)")
    category_label_fa = models.CharField(max_length=100, blank=True, default="",
                                         verbose_name="Category Label (FA)")
    category_label_ar = models.CharField(max_length=100, blank=True, default="",
                                         verbose_name="Category Label (AR)")
    description_en = models.TextField(blank=True, default="", verbose_name="Description (EN)")
    description_fa = models.TextField(blank=True, default="", verbose_name="Description (FA)")
    description_ar = models.TextField(blank=True, default="", verbose_name="Description (AR)")
    image = models.ImageField(upload_to="work/", blank=True, null=True, verbose_name="Image")
    alt_en = models.CharField(max_length=250, blank=True, default="", verbose_name="Alt Text (EN)")
    alt_fa = models.CharField(max_length=250, blank=True, default="", verbose_name="Alt Text (FA)")
    alt_ar = models.CharField(max_length=250, blank=True, default="", verbose_name="Alt Text (AR)")
    external_link = models.CharField(max_length=500, blank=True, default="", verbose_name="External Link")

    # ── Rev 1.4 / Connect portfolio (shared data source for Work + Connect) ──
    DIVISION_CHOICES = [
        ("strategy", "AM Strategy & Advisory"),
        ("creative", "AM Creative Studio"),
        ("marketing", "AM Marketing & Growth"),
        ("digital", "AM Digital & AI Solutions"),
    ]
    PROJECT_TYPE_CHOICES = [
        ("real", "Real Project (approved, client-permitted)"),
        ("in_house", "In-house / Internal Project"),
        ("demo", "Demo Project"),
        ("concept", "Concept Project"),
    ]
    ACCESS_CHOICES = [
        ("public", "Public — displayable and shareable"),
        ("private", "Private — shared only in a controlled environment"),
        ("confidential", "Confidential — never published"),
    ]
    OUTPUT_CHOICES = [
        ("image", "Image / Document cover"),
        ("video", "Video"),
        ("website", "Website / Demo"),
        ("dashboard", "Dashboard / Report"),
    ]

    division = models.CharField(max_length=20, choices=DIVISION_CHOICES, blank=True, default="",
                                verbose_name="Division", db_index=True)
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES, default="real",
                                    verbose_name="Project Type (honest labelling)")
    access_level = models.CharField(max_length=20, choices=ACCESS_CHOICES, default="public",
                                    verbose_name="Access Level")
    output_type = models.CharField(max_length=20, choices=OUTPUT_CHOICES, default="image",
                                   verbose_name="Output Type")
    video_url = models.URLField(blank=True, default="", verbose_name="Video / Demo URL (click to play)")
    is_featured = models.BooleanField(default=False, verbose_name="Featured on Connect")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    # Rev 1.5 (W02): nothing appears publicly until management approval is
    # explicitly recorded here, in addition to being active/public/viewable.
    is_public_approved = models.BooleanField(
        default=False, verbose_name="Management Approved for Public Display",
        help_text="Only approved items with a viewable output are shown on Work, Connect and Home.",
    )
    year = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Project Year")
    deliverables_en = models.CharField(max_length=300, blank=True, default="", verbose_name="Deliverables (EN)")
    deliverables_fa = models.CharField(max_length=300, blank=True, default="", verbose_name="Deliverables (FA)")
    deliverables_ar = models.CharField(max_length=300, blank=True, default="", verbose_name="Deliverables (AR)")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Work Item"
        verbose_name_plural = "Work Items"
        ordering = ["order", "id"]

    def __str__(self):
        return self.get_title() or self.get_category_display()

    @property
    def is_demo(self):
        return self.project_type in ("demo", "concept", "in_house")

    def get_division_label(self, lang="en"):
        labels = {
            "en": {"strategy": "Strategy & Advisory", "creative": "Creative Studio",
                   "marketing": "Marketing & Growth", "digital": "Digital & AI Solutions"},
            "fa": {"strategy": "استراتژی و مشاوره", "creative": "استودیو خلاقیت",
                   "marketing": "بازاریابی و رشد", "digital": "راهکارهای دیجیتال و هوش مصنوعی"},
            "ar": {"strategy": "الاستراتيجية والاستشارات", "creative": "الاستوديو الإبداعي",
                   "marketing": "التسويق والنمو", "digital": "الحلول الرقمية والذكاء الاصطناعي"},
        }
        return labels.get(lang, labels["en"]).get(self.division, self.get_category_label(lang))

    def get_project_type_label(self, lang="en"):
        labels = {
            "en": {"real": "Real Project", "in_house": "In-house Project",
                   "demo": "Demo Project", "concept": "Concept Project"},
            "fa": {"real": "پروژه واقعی", "in_house": "پروژه داخلی",
                   "demo": "پروژه نمایشی", "concept": "پروژه مفهومی"},
            "ar": {"real": "مشروع حقيقي", "in_house": "مشروع داخلي",
                   "demo": "مشروع تجريبي", "concept": "مشروع تصوري"},
        }
        return labels.get(lang, labels["en"]).get(self.project_type, self.project_type)

    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)

    def get_description(self, lang='en'):
        return pick_lang(self, "description", lang)

    def get_alt(self, lang='en'):
        return pick_lang(self, "alt", lang)

    def get_category_label(self, lang='en'):
        """The visible chip label — custom label first, then the default."""
        custom = pick_lang(self, "category_label", lang)
        return custom or self.get_category_display()

    def get_deliverables(self, lang='en'):
        return pick_lang(self, "deliverables", lang)

    @property
    def has_viewable_output(self):
        """Rev 1.5 (W02): a public card needs something real to open or view."""
        return bool(
            (self.image and getattr(self.image, "name", ""))
            or (self.video_url or "").strip()
            or (self.external_link or "").strip()
        )


class EngagementSnapshot(TimestampedModel):
    """An approved, real engagement summary shown on the Work page.

    Per the handoff this area stays empty unless genuine engagements have
    been approved — no fabricated projects, labels or metrics.
    """

    industry_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Industry (EN)")
    industry_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Industry (FA)")
    industry_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Industry (AR)")
    challenge_en = models.TextField(blank=True, default="", verbose_name="Business Challenge (EN)")
    challenge_fa = models.TextField(blank=True, default="", verbose_name="Business Challenge (FA)")
    challenge_ar = models.TextField(blank=True, default="", verbose_name="Business Challenge (AR)")
    role_en = models.TextField(blank=True, default="", verbose_name="AM Business Role (EN)")
    role_fa = models.TextField(blank=True, default="", verbose_name="AM Business Role (FA)")
    role_ar = models.TextField(blank=True, default="", verbose_name="AM Business Role (AR)")
    delivered_en = models.TextField(blank=True, default="", verbose_name="What We Delivered (EN)")
    delivered_fa = models.TextField(blank=True, default="", verbose_name="What We Delivered (FA)")
    delivered_ar = models.TextField(blank=True, default="", verbose_name="What We Delivered (AR)")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Engagement Snapshot"
        verbose_name_plural = "Engagement Snapshots"
        ordering = ["order", "id"]

    def __str__(self):
        return self.get_industry() or f"Snapshot {self.pk}"

    def get_industry(self, lang='en'):
        return pick_lang(self, "industry", lang)

    def get_challenge(self, lang='en'):
        return pick_lang(self, "challenge", lang)

    def get_role(self, lang='en'):
        return pick_lang(self, "role", lang)

    def get_delivered(self, lang='en'):
        return pick_lang(self, "delivered", lang)


class Industry(TimestampedModel):
    """A sector AM Business works in."""

    name_en = models.CharField(max_length=200, verbose_name="Name (EN)")
    name_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (FA)")
    name_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (AR)")
    description_en = models.TextField(blank=True, default="", verbose_name="Description (EN)")
    description_fa = models.TextField(blank=True, default="", verbose_name="Description (FA)")
    description_ar = models.TextField(blank=True, default="", verbose_name="Description (AR)")
    image = models.ImageField(upload_to="industries/", blank=True, null=True, verbose_name="Image")
    alt_en = models.CharField(max_length=250, blank=True, default="", verbose_name="Alt Text (EN)")
    alt_fa = models.CharField(max_length=250, blank=True, default="", verbose_name="Alt Text (FA)")
    alt_ar = models.CharField(max_length=250, blank=True, default="", verbose_name="Alt Text (AR)")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Industry"
        verbose_name_plural = "Industries"
        ordering = ["order", "id"]

    def __str__(self):
        return self.name_en

    def get_name(self, lang='en'):
        return pick_lang(self, "name", lang)

    def get_description(self, lang='en'):
        return pick_lang(self, "description", lang)

    def get_alt(self, lang='en'):
        return pick_lang(self, "alt", lang)


class LeadershipRole(TimestampedModel):
    """One leadership card on the About page.

    Rev 1.2 (A-06) presents the founder only.  A row may be role-only (the
    v1.0 behaviour) or carry a person's name, short profile and portrait; the
    template adapts via :attr:`has_profile`.
    """

    ROLE_CHOICES = [
        ("executive", "AM Business — Executive Leadership"),
        ("strategy", "AM Strategy & Advisory"),
        ("creative", "AM Creative Studio"),
        ("marketing", "AM Marketing & Growth"),
        ("digital", "AM Digital & AI Solutions"),
        ("functional", "Functional Leadership Across"),
    ]

    role = models.CharField(max_length=40, choices=ROLE_CHOICES, default="functional",
                             verbose_name="Role")
    title_en = models.CharField(max_length=200, verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (AR)")
    responsibilities_en = models.TextField(blank=True, default="", verbose_name="Responsibilities (EN)")
    responsibilities_fa = models.TextField(blank=True, default="", verbose_name="Responsibilities (FA)")
    responsibilities_ar = models.TextField(blank=True, default="", verbose_name="Responsibilities (AR)")
    name_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (EN)",
                               help_text="Optional. Leave empty for a role-only card.")
    name_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (FA)")
    name_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (AR)")
    bio_en = models.TextField(blank=True, default="", verbose_name="Short Profile (EN)")
    bio_fa = models.TextField(blank=True, default="", verbose_name="Short Profile (FA)")
    bio_ar = models.TextField(blank=True, default="", verbose_name="Short Profile (AR)")
    photo = models.ImageField(upload_to="leadership/", blank=True, null=True, verbose_name="Photo")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Leadership Role"
        verbose_name_plural = "Leadership Roles"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title_en

    def get_title(self, lang='en'):
        return pick_lang(self, "title", lang)

    def get_responsibilities(self, lang='en'):
        return pick_lang(self, "responsibilities", lang)

    def get_name(self, lang='en'):
        return pick_lang(self, "name", lang)

    def get_bio(self, lang='en'):
        return pick_lang(self, "bio", lang)

    @property
    def has_profile(self):
        """True when this row describes a named person."""
        return bool(self.name_en or self.name_fa or self.name_ar)

    @property
    def monogram(self):
        """Initials used when a named person has no portrait uploaded yet."""
        name = (self.name_en or self.name_fa or self.name_ar or "").replace("Dr.", "").replace("دکتر", "")
        parts = [part for part in name.split() if part]
        return "".join(part[0] for part in parts[:2]).upper()

    def get_responsibilities_list(self, lang='en'):
        raw = pick_lang(self, "responsibilities", lang)
        return [line.strip() for line in raw.splitlines() if line.strip()]


class InquirySubmission(TimestampedModel):
    """A submission from one of the three contact routes.

    The handoff requires each submission to carry: the form type, the
    contact details, the goal / selected services + scope, an automatic
    timestamp, a unique ID, and a consent record.
    """

    FORM_TYPES = [
        ("project_discussion", "Project Discussion"),
        ("build_request", "Build Your Request"),
        ("general_contact", "General Contact"),
    ]

    STATUS_CHOICES = [
        ("unassigned", "Unassigned"),
        ("new", "New"),
        ("in_review", "In Review"),
        ("contacted", "Contacted"),
        # Rev 1.2, OP-02 — the pipeline the owner follows after first contact.
        ("qualified", "Qualified"),
        ("meeting", "Meeting"),
        ("discovery_scope", "Discovery / Scope"),
        ("proposal", "Proposal"),
        ("won", "Won"),
        ("lost", "Lost"),
    ]

    form_type = models.CharField(max_length=30, choices=FORM_TYPES, default="general_contact",
                                 verbose_name="Form Type")

    # ── Contact details ──
    name = models.CharField(max_length=200, verbose_name="Full Name")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=60, blank=True, default="", verbose_name="Phone / WhatsApp")
    country_code = models.CharField(max_length=12, blank=True, default="", verbose_name="Country Code")
    country = models.CharField(max_length=120, blank=True, default="", verbose_name="Country / Market")
    company = models.CharField(max_length=200, blank=True, default="", verbose_name="Company / Organization")
    role = models.CharField(max_length=200, blank=True, default="", verbose_name="Position / Role")
    website = models.CharField(max_length=300, blank=True, default="", verbose_name="Website / Social Link")

    # ── User request ──
    goal = models.TextField(blank=True, default="", verbose_name="Goal / Challenge")
    needs = models.TextField(blank=True, default="", verbose_name="Selected Needs")
    services = models.TextField(blank=True, default="", verbose_name="Selected Services")
    divisions = models.TextField(blank=True, default="", verbose_name="Selected Divisions")
    scope = models.TextField(blank=True, default="", verbose_name="Scope / Quantity Notes")
    selected_division = models.CharField(max_length=40, blank=True, default="",
                                         verbose_name="Selected Division")
    scope_items = models.JSONField(default=list, blank=True,
                                   verbose_name="Structured Scope Items")
    engagement = models.CharField(max_length=80, blank=True, default="", verbose_name="Preferred Engagement")
    timeline = models.CharField(max_length=80, blank=True, default="", verbose_name="Timeline")
    reason = models.CharField(max_length=120, blank=True, default="", verbose_name="Reason for Contact")
    message = models.TextField(blank=True, default="", verbose_name="Message")

    # ── Administrative ──
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="unassigned",
                              verbose_name="Owner / Status")
    owner = models.CharField(max_length=200, blank=True, default="", verbose_name="Owner")
    support_owner = models.CharField(max_length=200, blank=True, default="", verbose_name="Support / Tech Owner")
    submission_id = models.CharField(max_length=40, unique=True, blank=True, default="",
                                     verbose_name="Submission ID")
    consent = models.BooleanField(default=False, verbose_name="Consent Recorded")
    privacy_version = models.CharField(max_length=40, blank=True, default="", verbose_name="Privacy Version")
    consent_purpose = models.CharField(max_length=200, blank=True, default="",
                                       verbose_name="Consent Purpose")
    is_read = models.BooleanField(default=False, verbose_name="Is Read")
    is_replied = models.BooleanField(default=False, verbose_name="Is Replied")
    notes = models.TextField(blank=True, default="", verbose_name="Internal Notes")

    # ── Lead context (Rev 1.2, LE-05 / SOL-10 / OP-01) ──
    # Recorded best-effort: a missing value never blocks a submission.
    source_page = models.CharField(max_length=300, blank=True, default="",
                                   verbose_name="Source Page")
    cta_id = models.CharField(max_length=120, blank=True, default="",
                              verbose_name="CTA / Entry Point")
    selected_solution = models.CharField(max_length=120, blank=True, default="",
                                         verbose_name="Selected Solution")
    language = models.CharField(max_length=8, blank=True, default="",
                                verbose_name="Submission Language")
    utm_source = models.CharField(max_length=120, blank=True, default="",
                                  verbose_name="UTM Source")
    utm_medium = models.CharField(max_length=120, blank=True, default="",
                                  verbose_name="UTM Medium")
    utm_campaign = models.CharField(max_length=120, blank=True, default="",
                                    verbose_name="UTM Campaign")

    # ── Notification outcome (Rev 1.2, LE-12) ──
    notification_sent = models.BooleanField(default=False, verbose_name="Notification Sent")
    notification_error = models.TextField(blank=True, default="",
                                          verbose_name="Notification Error")
    notification_at = models.DateTimeField(null=True, blank=True,
                                           verbose_name="Notification Attempted At")

    class Meta:
        verbose_name = "Inquiry Submission"
        verbose_name_plural = "Inquiry Submissions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_form_type_display()}] {self.name} — {self.email}"

    @property
    def phone_display(self):
        phone = (self.phone or "").strip()
        if phone.startswith("+"):
            return phone
        code = (self.country_code or "").strip()
        return f"{code} {phone}".strip()

    def save(self, *args, **kwargs):
        if not self.submission_id:
            self.submission_id = self.generate_id()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_id():
        """A short, human-readable, collision-free submission identifier."""
        import uuid
        return f"AM-{uuid.uuid4().hex[:10].upper()}"

    def get_form_type_display_label(self, lang='en'):
        labels = {
            "en": {"project_discussion": "Project Discussion",
                   "build_request": "Build Request",
                   "general_contact": "General Contact"},
            "fa": {"project_discussion": "گفتگوی پروژه",
                   "build_request": "درخواست خدمات",
                   "general_contact": "تماس عمومی"},
            "ar": {"project_discussion": "مناقشة المشروع",
                   "build_request": "طلب الخدمة",
                   "general_contact": "تواصل عام"},
        }
        return labels.get(lang, labels["en"]).get(self.form_type, self.form_type)

    def get_status_display_label(self, lang='en'):
        labels = {
            "en": {"unassigned": "Unassigned", "new": "New",
                   "in_review": "In Review", "contacted": "Contacted",
                   "qualified": "Qualified", "meeting": "Meeting",
                   "discovery_scope": "Discovery / Scope", "proposal": "Proposal",
                   "won": "Won", "lost": "Lost"},
            "fa": {"unassigned": "تخصیص‌نیافته", "new": "جدید",
                   "in_review": "در حال بررسی", "contacted": "تماس گرفته شد",
                   "qualified": "واجد شرایط", "meeting": "جلسه",
                   "discovery_scope": "کشف نیاز / دامنه", "proposal": "پیشنهاد",
                   "won": "برنده", "lost": "از دست رفته"},
            "ar": {"unassigned": "غير مخصص", "new": "جديد",
                   "in_review": "قيد المراجعة", "contacted": "تم التواصل",
                   "qualified": "مؤهل", "meeting": "اجتماع",
                   "discovery_scope": "الاستكشاف / النطاق", "proposal": "العرض",
                   "won": "مكسوب", "lost": "مفقود"},
        }
        return labels.get(lang, labels["en"]).get(self.status, self.status)


class PageSEO(TimestampedModel):
    """Title and description of one page, editable in the dashboard.

    The six primary pages used to carry their SEO copy in Python, so the
    site owner could not change it without a developer.  One row per page
    fixes that; an empty field falls back to the built-in copy.
    """

    PAGE_CHOICES = [
        ("home", "Home"),
        ("about", "About"),
        ("services", "Services"),
        ("solutions", "Business Solutions"),
        ("work", "Work"),
        ("contact", "Contact"),
        ("connect", "AM Business Connect"),
        ("privacy", "Privacy Policy"),
        ("terms", "Terms of Use"),
    ]

    page = models.CharField(max_length=30, choices=PAGE_CHOICES, unique=True, verbose_name="Page")
    title_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Meta Title (EN)")
    title_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Meta Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Meta Title (AR)")
    description_en = models.TextField(blank=True, default="", verbose_name="Meta Description (EN)")
    description_fa = models.TextField(blank=True, default="", verbose_name="Meta Description (FA)")
    description_ar = models.TextField(blank=True, default="", verbose_name="Meta Description (AR)")

    class Meta:
        verbose_name = "Page SEO"
        verbose_name_plural = "Page SEO"
        ordering = ["page"]

    def __str__(self):
        return self.get_page_display()

    def get_title(self, lang="en"):
        return pick_lang(self, "title", lang)

    def get_description(self, lang="en"):
        return pick_lang(self, "description", lang)


class LegalSection(TimestampedModel):
    """One numbered block of the Privacy Policy or the Terms.

    The drafts arrived in Python and the review asked for the final wording
    to be approved and edited by AM Business.  Each block is a row, so the
    dashboard can edit headings and bodies in all three languages.
    """

    PAGE_CHOICES = [("privacy", "Privacy Policy"), ("terms", "Terms of Use")]

    page = models.CharField(max_length=20, choices=PAGE_CHOICES, verbose_name="Page")
    heading_en = models.CharField(max_length=250, blank=True, default="", verbose_name="Heading (EN)")
    heading_fa = models.CharField(max_length=250, blank=True, default="", verbose_name="Heading (FA)")
    heading_ar = models.CharField(max_length=250, blank=True, default="", verbose_name="Heading (AR)")
    body_en = models.TextField(blank=True, default="", verbose_name="Body (EN)")
    body_fa = models.TextField(blank=True, default="", verbose_name="Body (FA)")
    body_ar = models.TextField(blank=True, default="", verbose_name="Body (AR)")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        verbose_name = "Legal Section"
        verbose_name_plural = "Legal Sections"
        ordering = ["page", "order", "id"]

    def __str__(self):
        return f"{self.get_page_display()} — {self.heading_en or self.pk}"

    def get_heading(self, lang="en"):
        return pick_lang(self, "heading", lang)

    def get_body(self, lang="en"):
        return pick_lang(self, "body", lang)


class CompanyDocument(TimestampedModel):
    """An approved Connect document (Company Profile / Integrated One-Pager).

    The file lives outside the public media folder and is only reachable
    through the stable view/download endpoints, so replacing the file keeps
    the same public URL and deleting/disabling the row removes access.
    """

    LANGUAGE_CHOICES = [("en", "English"), ("ar", "العربية"), ("fa", "فارسی")]
    DOC_TYPE_CHOICES = [
        ("profile", "Company Profile"),
        ("one_pager", "Integrated One-Pager"),
    ]

    slug = models.SlugField(max_length=80, unique=True, verbose_name="Stable URL Key")
    doc_type = models.CharField(max_length=30, choices=DOC_TYPE_CHOICES, default="profile",
                                verbose_name="Document Type")
    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default="en",
                                verbose_name="Language")
    title_en = models.CharField(max_length=200, verbose_name="Title (EN)")
    title_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (FA)")
    title_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Title (AR)")
    description_en = models.TextField(blank=True, default="", verbose_name="Description (EN)")
    description_fa = models.TextField(blank=True, default="", verbose_name="Description (FA)")
    description_ar = models.TextField(blank=True, default="", verbose_name="Description (AR)")
    file = models.FileField(storage=private_document_storage, upload_to="connect/",
                            blank=True, null=True, verbose_name="Approved PDF")
    cover = models.ImageField(upload_to="connect/covers/", blank=True, null=True,
                              verbose_name="Cover Image")
    download_filename = models.CharField(max_length=200, blank=True, default="",
                                         verbose_name="Meaningful Download Filename",
                                         help_text="Example: AM-Business-Company-Profile-EN.pdf")
    is_active = models.BooleanField(default=True, verbose_name="Published on Connect")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    class Meta:
        verbose_name = "Connect Document"
        verbose_name_plural = "Connect Documents"
        ordering = ["order", "language", "id"]

    def __str__(self):
        return f"{self.get_title('en')} [{self.language}]"

    def get_title(self, lang="en"):
        return pick_lang(self, "title", lang)

    def get_description(self, lang="en"):
        return pick_lang(self, "description", lang)

    @property
    def public_filename(self):
        if self.download_filename:
            return self.download_filename
        if self.file and self.file.name:
            return os.path.basename(self.file.name)
        return f"{self.slug}.pdf"


class ConnectShowreel(TimestampedModel):
    """Optional 30–60s showreel. Hidden until the owner publishes an approved one."""

    title_en = models.CharField(max_length=200, blank=True, default="Showreel")
    title_fa = models.CharField(max_length=200, blank=True, default="")
    title_ar = models.CharField(max_length=200, blank=True, default="")
    division = models.CharField(max_length=20, choices=WorkItem.DIVISION_CHOICES, default="creative")
    cover = models.ImageField(upload_to="connect/showreel/", blank=True, null=True,
                              verbose_name="Video Cover")
    video_file = models.FileField(upload_to="connect/showreel/", blank=True, null=True,
                                  verbose_name="Video File (optional)")
    video_url = models.URLField(blank=True, default="", verbose_name="Video URL (optional)")
    orientation = models.CharField(max_length=10, choices=[("landscape", "16:9 Landscape"),
                                                            ("portrait", "9:16 Portrait")],
                                   default="landscape")
    is_active = models.BooleanField(default=False, verbose_name="Published (approved & ready)")

    class Meta:
        verbose_name = "Connect Showreel"
        verbose_name_plural = "Connect Showreels"

    def __str__(self):
        return self.title_en or "Showreel"

    def get_title(self, lang="en"):
        return pick_lang(self, "title", lang)

    @property
    def source_url(self):
        if self.video_file:
            return self.video_file.url
        return self.video_url
