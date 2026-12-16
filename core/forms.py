"""Inquiry forms for the three contact routes.

The handoff defines three distinct routes, each with its own field set:

``ProjectDiscussionForm``  — a business challenge / growth objective.
``BuildRequestForm``       — a fully specified request (5 conditional steps).
``GeneralContactForm``     — a general business inquiry.

None of them exposes pricing, budget, currency or any other commercial
figure: the handoff explicitly forbids public pricing.
"""

import re

from django import forms
from django.core.validators import URLValidator

from .models import InquirySubmission

# ────────────────────────────────────────────────────────────────────────
#  Option lists (exactly as specified in the handoff)
# ────────────────────────────────────────────────────────────────────────

NEED_OPTIONS = [
    ("new_business", "New Business / Launch"),
    ("growth_sales", "Growth / Sales"),
    ("marketing", "Marketing"),
    ("brand_creative", "Brand / Creative"),
    ("market_entry", "Market Entry"),
    ("digital_website", "Digital / Website"),
    ("crm_automation", "CRM / Automation"),
    ("ai_technology", "AI / Technology"),
    ("transformation", "Business Transformation"),
    ("personal_brand", "Personal Brand"),
    ("not_sure", "Not Sure – Please Recommend"),
]

ENGAGEMENT_OPTIONS = [
    ("one_time", "One-Time Project"),
    ("ongoing", "Ongoing / Monthly Support"),
    ("not_sure", "Not Sure – Please Recommend"),
]

TIMELINE_OPTIONS = [
    ("asap", "As Soon As Possible"),
    ("one_month", "Within 1 Month"),
    ("one_to_three", "1–3 Months"),
    ("three_plus", "3+ Months"),
    ("flexible", "Flexible / Not Sure"),
]

CONTACT_REASON_OPTIONS = [
    ("general_inquiry", "General Inquiry"),
    ("partnership", "Business Partnership"),
    ("supplier", "Supplier or Specialist Collaboration"),
    ("media", "Media / PR"),
    ("other", "Other"),
]

DIVISION_OPTIONS = [
    ("strategy", "AM Strategy & Advisory"),
    ("creative", "AM Creative Studio"),
    ("marketing", "AM Marketing & Growth"),
    ("digital", "AM Digital & AI Solutions"),
]

SERVICE_CATALOG = {
    "strategy": [
        ("market_research", "Market Research"),
        ("competitor_analysis", "Competitor Analysis"),
        ("business_strategy", "Business Strategy"),
        ("growth_strategy", "Growth Strategy"),
        ("market_entry", "Market Entry"),
        ("go_to_market", "Go-to-Market"),
        ("strategic_advisory", "Strategic Advisory"),
    ],
    "creative": [
        ("brand_identity", "Brand Identity"),
        ("graphic_design", "Graphic Design"),
        ("company_profile", "Company Profile"),
        ("photography", "Photography"),
        ("videography", "Videography"),
        ("reels", "Reels"),
        ("corporate_video", "Corporate / Commercial Video"),
        ("motion_graphics", "Motion Graphics"),
        ("ai_video", "AI-Powered Video Production"),
    ],
    "marketing": [
        ("marketing_strategy", "Marketing Strategy"),
        ("social_media", "Social Media Management"),
        ("content_marketing", "Content Marketing"),
        ("campaign_management", "Campaign Management"),
        ("paid_advertising", "Paid Advertising"),
        ("lead_generation", "Lead Generation"),
        ("pr_communications", "PR / Communications"),
    ],
    "digital": [
        ("website", "Website"),
        ("landing_page", "Landing Page"),
        ("digital_platform", "Digital Platform"),
        ("crm", "CRM"),
        ("automation", "Automation"),
        ("ai_solutions", "AI Solutions"),
        ("dashboards", "Dashboards / Reporting"),
        ("digital_optimization", "Digital Optimization"),
    ],
}

SCOPE_CHOICES = {
    "reels": [
        ("1", "1"), ("3", "3"), ("5", "5"), ("8", "8"), ("custom", "Custom"),
    ],
    "photography": [
        ("1_hour", "1 Hour"), ("2_hours", "2 Hours"),
        ("half_day", "Half Day"), ("full_day", "Full Day"), ("custom", "Custom"),
    ],
    "videography": [
        ("1_hour", "1 Hour"), ("2_hours", "2 Hours"),
        ("half_day", "Half Day"), ("full_day", "Full Day"), ("custom", "Custom"),
    ],
    "graphic_design": [
        ("1", "1"), ("5", "5"), ("10", "10"), ("20", "20"), ("custom", "Custom"),
    ],
    "website": [
        ("landing_page", "Landing Page"), ("5_pages", "Up to 5 Pages"),
        ("10_pages", "Up to 10 Pages"), ("ecommerce", "E-commerce"),
        ("custom", "Custom"),
    ],
}

#: Services that use one of the fixed scope tables above.
SCOPED_SERVICES = {
    "reels": "reels",
    "photography": "photography",
    "videography": "videography",
    "graphic_design": "graphic_design",
    "website": "website",
}

#: Services that are described in free text instead of a fixed scope table.
FREE_TEXT_SERVICES = {
    "market_research", "competitor_analysis", "business_strategy", "growth_strategy",
    "market_entry", "go_to_market", "strategic_advisory", "crm", "automation",
    "ai_solutions",
}

#: Common international dialling codes offered in the phone field.
COUNTRY_CODES = [
    ("+968", "Oman +968"), ("+971", "UAE +971"), ("+966", "Saudi Arabia +966"),
    ("+974", "Qatar +974"), ("+973", "Bahrain +973"), ("+965", "Kuwait +965"),
    ("+91", "India +91"), ("+44", "UK +44"),
    ("+1", "USA / Canada +1"), ("+other", "Other"),
]

_HONEYPOT_FIELD = "website_url"


def _strip_html(value):
    """Remove any markup so stored text can never render as HTML."""
    if not value:
        return ""
    value = re.sub(r"<[^>]+>", "", value)
    return value.strip()


CONSENT_LABEL = (
    "I agree to be contacted by AM Business regarding my inquiry and "
    "accept the Privacy Policy."
)


class ConsentMixin:
    """Shared consent handling.

    The handoff requires a consent record that captures the privacy
    version and the explicit purpose of the consent.  The field itself is
    attached in :meth:`BaseInquiryForm.__init__` because Django's form
    metaclass does not collect ``Field`` attributes from plain mixins.
    """

    def clean_consent(self):
        value = self.cleaned_data.get("consent")
        if not value:
            raise forms.ValidationError(
                "Please agree to the Privacy Policy so we can contact you."
            )
        return value

    def consent_record(self):
        """The stored consent metadata for this submission."""
        return {
            "consent": True,
            "privacy_version": "v1.0",
            "consent_purpose": "Response to website inquiry and relevant business communication",
        }


class BaseInquiryForm(forms.ModelForm):
    """Common contact fields, honeypot and consent.

    ``REQUIRED_FIELDS`` mirrors the mandatory-field table on pages 30–32 of
    the handoff.  The underlying model keeps most columns optional so a
    partially completed record can still be stored, but the public forms
    enforce the required set explicitly.
    """

    REQUIRED_FIELDS = (
        "name", "email", "phone", "country_code", "country", "company",
    )

    country_code = forms.ChoiceField(
        label="Country Code",
        choices=[("", "— Code —")] + COUNTRY_CODES,
        required=False,
    )

    class Meta:
        model = InquirySubmission
        fields = [
            "name", "email", "phone", "country_code", "country",
            "company", "role", "website",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in self.REQUIRED_FIELDS:
            if name in self.fields:
                self.fields[name].required = True
        # Honeypot — a hidden field real people never fill in.
        self.fields["website_url"] = forms.CharField(
            required=False, widget=forms.HiddenInput(),
            help_text="Leave this field empty.",
        )
        # Lead context (LE-05): filled in by a tiny script on the page and
        # always overwritten server-side when empty, so a missing value can
        # never block a submission.
        for name in ("source_page", "cta_id", "selected_solution",
                     "utm_source", "utm_medium", "utm_campaign"):
            self.fields[name] = forms.CharField(
                required=False, widget=forms.HiddenInput(),
            )
        # Explicit consent, attached here because Field attributes on a plain
        # mixin are not collected by Django's DeclarativeFieldsMetaclass.
        self.fields["consent"] = forms.BooleanField(
            label=CONSENT_LABEL, required=True,
        )
        self.order_fields(["name", "company", "role", "email", "country_code",
                           "phone", "country", "website", "website_url",
                           "source_page", "cta_id", "selected_solution",
                           "utm_source", "utm_medium", "utm_campaign",
                           "consent"])
        for field in self.fields.values():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea,
                                         forms.EmailInput, forms.Select,
                                         forms.URLInput, forms.NumberInput,
                                         forms.CheckboxSelectMultiple)):
                existing = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = (existing + " am-input").strip()

    def clean_name(self):
        return _strip_html(self.cleaned_data.get("name", ""))

    def clean_company(self):
        return _strip_html(self.cleaned_data.get("company", ""))

    def clean_country(self):
        return _strip_html(self.cleaned_data.get("country", ""))

    def clean_email(self):
        return self.cleaned_data.get("email", "").strip().lower()

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "") or ""
        phone = re.sub(r"[^\d\+\s\-()]", "", phone).strip()
        return phone[:60]

    def clean_website(self):
        value = (self.cleaned_data.get("website", "") or "").strip()
        if not value:
            return ""
        if not re.match(r"^https?://", value, re.I):
            value = "https://" + value
        try:
            URLValidator(schemes=["http", "https"])(value)
        except forms.ValidationError:
            raise forms.ValidationError("Please enter a valid web address.")
        return value[:300]

    def clean(self):
        cleaned = super().clean()
        # Honeypot: if it was filled in, pretend the submission succeeded
        # but store nothing.  Bots get no signal, people get no error.
        if cleaned.get("website_url"):
            cleaned["_honeypot_triggered"] = True
        return cleaned

    @property
    def honeypot_triggered(self):
        return bool(self.cleaned_data.get("_honeypot_triggered"))


class ProjectDiscussionForm(BaseInquiryForm, ConsentMixin):
    """Route 01 — Discuss Your Project.

    A business challenge, growth opportunity or new initiative.  The
    visitor does not need to know which service they need.
    """

    REQUIRED_FIELDS = BaseInquiryForm.REQUIRED_FIELDS + ("goal",)

    goal = forms.CharField(
        label="What are you trying to achieve or solve?",
        widget=forms.Textarea(attrs={"rows": 5}),
        required=True,
    )
    needs = forms.MultipleChoiceField(
        label="What best describes your need?",
        choices=NEED_OPTIONS,
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )
    engagement = forms.ChoiceField(
        label="Preferred Engagement",
        choices=[("", "— Select —")] + ENGAGEMENT_OPTIONS,
        required=False,
    )
    timeline = forms.ChoiceField(
        label="Timeline",
        choices=[("", "— Select —")] + TIMELINE_OPTIONS,
        required=False,
    )
    notes = forms.CharField(
        label="Anything else we should know?",
        widget=forms.Textarea(attrs={"rows": 4}),
        required=False,
    )

    class Meta(BaseInquiryForm.Meta):
        fields = BaseInquiryForm.Meta.fields + [
            "goal", "needs", "engagement", "timeline",
        ]

    def clean_goal(self):
        return _strip_html(self.cleaned_data.get("goal", ""))

    def clean_notes(self):
        return _strip_html(self.cleaned_data.get("notes", ""))

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.form_type = "project_discussion"
        instance.needs = ", ".join(self.cleaned_data.get("needs") or [])
        instance.message = self.cleaned_data.get("notes", "")
        consent = self.consent_record()
        instance.consent = consent["consent"]
        instance.privacy_version = consent["privacy_version"]
        instance.consent_purpose = consent["consent_purpose"]
        if commit:
            instance.save()
        return instance


class BuildRequestForm(BaseInquiryForm, ConsentMixin):
    """Route 02 — Build Your Request.

    A five-step request: engagement type → divisions → services →
    quantity/scope → contact details.
    """

    engagement = forms.ChoiceField(
        label="Engagement Type",
        choices=[("", "— Select —")] + ENGAGEMENT_OPTIONS,
        required=True,
    )
    divisions = forms.MultipleChoiceField(
        label="Divisions",
        choices=DIVISION_OPTIONS,
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={"required": "Please select at least one division."},
    )
    services = forms.MultipleChoiceField(
        label="Services",
        choices=[],
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={"required": "Please select at least one service."},
    )
    scope = forms.CharField(
        label="Scope / Quantity Notes",
        widget=forms.Textarea(attrs={"rows": 4}),
        required=False,
        help_text="Tell us the approximate quantity or scope you have in mind.",
    )
    timeline = forms.ChoiceField(
        label="Preferred Timeline",
        choices=[("", "— Select —")] + TIMELINE_OPTIONS,
        required=False,
    )
    notes = forms.CharField(
        label="Additional Notes",
        widget=forms.Textarea(attrs={"rows": 4}),
        required=False,
    )

    class Meta(BaseInquiryForm.Meta):
        fields = BaseInquiryForm.Meta.fields + [
            "engagement", "divisions", "services", "scope", "timeline",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The division labels are looked up under "division_*" so the value
        # "marketing" (also a need option, labelled "Marketing") cannot win.
        self.fields["divisions"].choice_prefix = "division_"
        self._all_service_choices = self._flatten_service_choices()
        self.fields["services"].choices = self._all_service_choices

    @staticmethod
    def _flatten_service_choices():
        """Every service option, grouped by division (optgroups)."""
        return [
            (division, list(services))
            for division, services in SERVICE_CATALOG.items()
        ]

    def clean_services(self):
        """Reject any value that is not part of the published catalogue."""
        valid = {value for value, _ in
                 [item for services in SERVICE_CATALOG.values() for item in services]}
        selected = self.cleaned_data.get("services") or []
        unknown = [value for value in selected if value not in valid]
        if unknown:
            raise forms.ValidationError("Please select services from the list.")
        return selected

    def clean_divisions(self):
        valid = {value for value, _ in DIVISION_OPTIONS}
        selected = self.cleaned_data.get("divisions") or []
        if any(value not in valid for value in selected):
            raise forms.ValidationError("Please select divisions from the list.")
        return selected

    def clean_scope(self):
        return _strip_html(self.cleaned_data.get("scope", ""))

    def clean_notes(self):
        return _strip_html(self.cleaned_data.get("notes", ""))

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.form_type = "build_request"
        instance.divisions = ", ".join(self.cleaned_data.get("divisions") or [])
        instance.services = ", ".join(self.cleaned_data.get("services") or [])
        instance.message = self.cleaned_data.get("notes", "")
        consent = self.consent_record()
        instance.consent = consent["consent"]
        instance.privacy_version = consent["privacy_version"]
        instance.consent_purpose = consent["consent_purpose"]
        if commit:
            instance.save()
        return instance

    def scope_options(self, service_key):
        """Scope choices for a service, or an empty list when it is free text."""
        scope_key = SCOPED_SERVICES.get(service_key)
        return SCOPE_CHOICES.get(scope_key, []) if scope_key else []

    def is_free_text_service(self, service_key):
        return service_key in FREE_TEXT_SERVICES


class GeneralContactForm(BaseInquiryForm, ConsentMixin):
    """Route 03 — General Contact.

    General inquiries, partnerships, introductions and other business
    communication.
    """

    REQUIRED_FIELDS = ("name", "email", "message")

    reason = forms.ChoiceField(
        label="Reason for Contact",
        choices=[("", "— Select —")] + CONTACT_REASON_OPTIONS,
        required=False,
    )
    message = forms.CharField(
        label="Message",
        widget=forms.Textarea(attrs={"rows": 6}),
        required=True,
    )

    class Meta(BaseInquiryForm.Meta):
        fields = BaseInquiryForm.Meta.fields + ["reason", "message"]

    def clean_message(self):
        return _strip_html(self.cleaned_data.get("message", ""))

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.form_type = "general_contact"
        consent = self.consent_record()
        instance.consent = consent["consent"]
        instance.privacy_version = consent["privacy_version"]
        instance.consent_purpose = consent["consent_purpose"]
        if commit:
            instance.save()
        return instance


#: Route slug → form class.
INQUIRY_FORMS = {
    "project_discussion": ProjectDiscussionForm,
    "build_request": BuildRequestForm,
    "general_contact": GeneralContactForm,
}
