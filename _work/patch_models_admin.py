"""Dashboard coverage: page SEO, editable legal text, form notifications."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "core", "models.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
assert "\r\n" in src
src = src.replace("\r\n", "\n")

# ── 1. Site settings: notification mailbox + success message ─────────────
old = '''    footer_email = models.EmailField(blank=True, default="info@ambusinessintl.com", verbose_name="Footer Email")
'''
new = '''    footer_email = models.EmailField(blank=True, default="info@ambusinessintl.com", verbose_name="Footer Email")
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
'''
assert old in src
src = src.replace(old, new, 1)

# getters for the success message
old_get = '''    def get_footer_location(self, lang='en'):
'''
new_get = '''    def get_form_success_title(self, lang="en"):
        return pick_lang(self, "form_success_title", lang)

    def get_form_success_text(self, lang="en"):
        return pick_lang(self, "form_success_text", lang)

    def get_footer_location(self, lang='en'):
'''
assert old_get in src
src = src.replace(old_get, new_get, 1)

# ── 2. New models appended ───────────────────────────────────────────────
src = src.rstrip("\n") + "\n" + '''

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
'''

io.open(PATH, "w", encoding="utf-8", newline="").write(src.replace("\n", "\r\n"))
print("models updated")
