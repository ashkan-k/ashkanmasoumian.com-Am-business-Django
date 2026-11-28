"""Model changes required by the client review (profile consistency + i18n)."""
import sys

PATH = "core/models.py"
SRC = open(PATH, encoding="utf-8", newline="").read().replace("\r\n", "\n")

EDITS = [
    # 4.4 — one address everywhere, and the guideline forbids the exact
    # street/office address.  The footer therefore carries the city only.
    (
        '    address_en = models.TextField(blank=True, default="", verbose_name="Address (EN)")\n'
        '    address_fa = models.TextField(blank=True, default="", verbose_name="Address (FA)")\n'
        '    address_ar = models.TextField(blank=True, default="", verbose_name="Address (AR)")\n',
        '    address_en = models.TextField(blank=True, default="Muscat, Sultanate of Oman", verbose_name="Address (EN)")\n'
        '    address_fa = models.TextField(blank=True, default="مسقط، سلطنت عمان", verbose_name="Address (FA)")\n'
        '    address_ar = models.TextField(blank=True, default="مسقط، سلطنة عُمان", verbose_name="Address (AR)")\n',
    ),
    # 4.5 — the brand name belongs to the site name; this field is the
    # rights sentence that follows it.
    (
        '    copyright_text_en = models.CharField(max_length=500, blank=True, default="By Am Business Creative Division", verbose_name="Copyright (EN)")\n'
        '    copyright_text_fa = models.CharField(max_length=500, blank=True, default="توسط تیم خلاق ای ام بیزینس", verbose_name="Copyright (FA)")\n'
        '    copyright_text_ar = models.CharField(max_length=500, blank=True, default="من فريق إي إم بيزنس الإبداعي", verbose_name="Copyright (AR)")\n',
        '    copyright_text_en = models.CharField(max_length=500, blank=True, default="All rights reserved.", verbose_name="Copyright (EN)")\n'
        '    copyright_text_fa = models.CharField(max_length=500, blank=True, default="همه حقوق محفوظ است.", verbose_name="Copyright (FA)")\n'
        '    copyright_text_ar = models.CharField(max_length=500, blank=True, default="جميع الحقوق محفوظة.", verbose_name="Copyright (AR)")\n',
    ),
    (
        '    footer_location = models.CharField(max_length=500, blank=True, default="Murtafaat Al Matar, Al Seeb, Muscat Governorate", verbose_name="Footer Location")\n',
        '    footer_location = models.CharField(max_length=500, blank=True, default="Muscat, Sultanate of Oman", verbose_name="Footer Location")\n'
        '    footer_location_fa = models.CharField(max_length=500, blank=True, default="مسقط، سلطنت عمان", verbose_name="Footer Location (FA)")\n'
        '    footer_location_ar = models.CharField(max_length=500, blank=True, default="مسقط، سلطنة عُمان", verbose_name="Footer Location (AR)")\n',
    ),
    # 6 — the Arabic footer kept the English address.
    (
        '    def get_footer_location(self, lang=\'en\'):\n'
        '        """Footer location is a single field, but Arabic/Persian locales may\n'
        '        prefer a localized label. Kept for template symmetry."""\n'
        '        return self.footer_location\n',
        '    def get_footer_location(self, lang=\'en\'):\n'
        '        """City-level location for the footer, localized when available."""\n'
        '        return (\n'
        '            pick_lang(self, "footer_location", lang)\n'
        '            or self.footer_location\n'
        '        )\n',
    ),
    # 4.1 — the approved profile names the founder; the section can now show
    # a real person while roles without a name keep the role-card layout.
    (
        '    responsibilities_ar = models.TextField(blank=True, default="", verbose_name="Responsibilities (AR)")\n'
        '    is_active = models.BooleanField(default=True, verbose_name="Is Active")\n'
        '    order = models.PositiveIntegerField(default=0, verbose_name="Order")\n',
        '    responsibilities_ar = models.TextField(blank=True, default="", verbose_name="Responsibilities (AR)")\n'
        '    name_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (EN)",\n'
        '                               help_text="Optional. Leave empty for a role-only card.")\n'
        '    name_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (FA)")\n'
        '    name_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Name (AR)")\n'
        '    bio_en = models.TextField(blank=True, default="", verbose_name="Short Profile (EN)")\n'
        '    bio_fa = models.TextField(blank=True, default="", verbose_name="Short Profile (FA)")\n'
        '    bio_ar = models.TextField(blank=True, default="", verbose_name="Short Profile (AR)")\n'
        '    photo = models.ImageField(upload_to="leadership/", blank=True, null=True, verbose_name="Photo")\n'
        '    is_active = models.BooleanField(default=True, verbose_name="Is Active")\n'
        '    order = models.PositiveIntegerField(default=0, verbose_name="Order")\n',
    ),
    (
        '    def get_responsibilities(self, lang=\'en\'):\n'
        '        return pick_lang(self, "responsibilities", lang)\n',
        '    def get_responsibilities(self, lang=\'en\'):\n'
        '        return pick_lang(self, "responsibilities", lang)\n'
        '\n'
        '    def get_name(self, lang=\'en\'):\n'
        '        return pick_lang(self, "name", lang)\n'
        '\n'
        '    def get_bio(self, lang=\'en\'):\n'
        '        return pick_lang(self, "bio", lang)\n'
        '\n'
        '    @property\n'
        '    def has_profile(self):\n'
        '        """True when this row describes a named person."""\n'
        '        return bool(self.name_en or self.name_fa or self.name_ar)\n',
    ),
]

for old, new in EDITS:
    n = SRC.count(old)
    if n != 1:
        print(f"FAIL: {n} matches for -> {old[:80]!r}")
        sys.exit(1)
    SRC = SRC.replace(old, new)

open(PATH, "w", encoding="utf-8", newline="\r\n").write(SRC)
print(f"OK models.py: {len(EDITS)} edits")
