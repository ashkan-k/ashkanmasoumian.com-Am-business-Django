"""Inquiry forms for the three contact routes.

``ProjectDiscussionForm``  — a business challenge / growth objective.
``BuildRequestForm``       — a fully specified request (5 conditional steps).
``GeneralContactForm``     — a general business inquiry.

None of them exposes pricing, budget, currency or any other commercial
figure: the public pricing rule is explicit.
"""

import re

from django import forms
from django.core.validators import URLValidator

from .models import InquirySubmission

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
    ("not_sure_need", "Not Sure – Please Recommend"),
]

ENGAGEMENT_OPTIONS = [
    ("one_time", "One-Time Project"),
    ("ongoing", "Ongoing / Monthly Support"),
    ("not_sure", "Not Sure"),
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

SERVICE_DIVISION = {
    value: division
    for division, items in SERVICE_CATALOG.items()
    for value, _ in items
}

SCOPE_CHOICES = {
    "reels": [("1", "1"), ("3", "3"), ("5", "5"), ("8", "8"), ("custom", "Custom")],
    "photography": [("1_hour", "1 Hour"), ("2_hours", "2 Hours"),
                    ("half_day", "Half Day"), ("full_day", "Full Day"), ("custom", "Custom")],
    "videography": [("1_hour", "1 Hour"), ("2_hours", "2 Hours"),
                    ("half_day", "Half Day"), ("full_day", "Full Day"), ("custom", "Custom")],
    "graphic_design": [("1", "1"), ("5", "5"), ("10", "10"), ("20", "20"), ("custom", "Custom")],
    "website": [("landing_page", "Landing Page"), ("5_pages", "Up to 5 Pages"),
                ("10_pages", "Up to 10 Pages"), ("ecommerce", "E-commerce"), ("custom", "Custom")],
}

SCOPED_SERVICES = {
    "reels": "reels",
    "photography": "photography",
    "videography": "videography",
    "graphic_design": "graphic_design",
    "website": "website",
}

FREE_TEXT_SERVICES = {
    "market_research", "competitor_analysis", "business_strategy", "growth_strategy",
    "market_entry", "go_to_market", "strategic_advisory", "crm", "automation",
    "ai_solutions",
}

COUNTRY_CODES = [
    ("+968", "Oman +968"), ("+971", "UAE +971"), ("+966", "Saudi Arabia +966"),
    ("+974", "Qatar +974"), ("+973", "Bahrain +973"), ("+965", "Kuwait +965"),
    ("+98", "Iran +98"), ("+91", "India +91"), ("+44", "UK +44"),
    ("+1", "USA / Canada +1"), ("+other", "Other"),
]

_HONEYPOT_FIELD = "website_url"


def _strip_html(value):
    if not value:
        return ""
    value = re.sub(r"<[^>]+>", "", value)
    return value.strip()


CONSENT_LABEL = (
    "I agree to be contacted by AM Business regarding my inquiry. My information "
    "will be handled in accordance with the Privacy Policy."
)


class ConsentMixin:
    def clean_consent(self):
        value = self.cleaned_data.get("consent")
        if not value:
            raise forms.ValidationError(
                "Please agree to the Privacy Policy so we can contact you."
            )
        return value

    def consent_record(self):
        return {
            "consent": True,
            "privacy_version": "v1.5",
            "consent_purpose": "Response to website inquiry and relevant business communication",
        }


class BaseInquiryForm(forms.ModelForm):
    REQUIRED_FIELDS = (
        "name", "email", "phone", "country_code", "country", "company",
    )

    country_code = forms.ChoiceField(
        label="Country Code",
        choices=[("", "— Code —")] + COUNTRY_CODES,
        required=False,
    )
    country_code_other = forms.CharField(
        label="Country Code (Other)", max_length=12, required=False,
        widget=forms.TextInput(attrs={"placeholder": "+000"}),
    )

    class Meta:
        model = InquirySubmission
        fields = [
            "name", "email", "phone", "country_code", "country",
            "company", "role", "website",
        ]

    def __init__(self, *args, lang=None, **kwargs):
        self.lang = lang or "en"
        super().__init__(*args, **kwargs)
        for name in self.REQUIRED_FIELDS:
            if name in self.fields:
                self.fields[name].required = True
        self.fields["website_url"] = forms.CharField(
            required=False, widget=forms.HiddenInput(),
        )
        for name in ("source_page", "cta_id", "selected_solution",
                     "selected_division", "utm_source", "utm_medium",
                     "utm_campaign"):
            self.fields[name] = forms.CharField(
                required=False, widget=forms.HiddenInput(),
            )
        self.fields["consent"] = forms.BooleanField(
            label=CONSENT_LABEL, required=True,
        )
        order = ["name", "company", "role", "email", "country_code",
                 "country_code_other", "phone", "country", "website",
                 "website_url", "source_page", "cta_id", "selected_solution",
                 "selected_division", "utm_source", "utm_medium",
                 "utm_campaign", "consent"]
        self.order_fields([n for n in order if n in self.fields])
        for field in self.fields.values():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea,
                                         forms.EmailInput, forms.Select,
                                         forms.URLInput, forms.NumberInput)):
                existing = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = (existing + " am-input").strip()

    def clean_name(self):
        value = _strip_html(self.cleaned_data.get("name", ""))
        if not value:
            raise forms.ValidationError("Please enter your full name.")
        return value

    def clean_company(self):
        return _strip_html(self.cleaned_data.get("company", ""))

    def clean_country(self):
        return _strip_html(self.cleaned_data.get("country", ""))

    def clean_email(self):
        return self.cleaned_data.get("email", "").strip().lower()

    def clean_country_code(self):
        code = (self.cleaned_data.get("country_code") or "").strip()
        if code == "+other":
            other = re.sub(r"[^\d+]", "", self.cleaned_data.get("country_code_other") or "")
            if not re.match(r"^\+\d{1,4}$", other):
                if self.fields["country_code"].required:
                    raise forms.ValidationError("Please enter a valid country code, e.g. +90.")
                return ""
            return other
        return code

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone", "") or "").strip()
        if not phone:
            return ""
        cleaned = re.sub(r"[^\d\+\s\-()]", "", phone).strip()
        digits = re.sub(r"\D", "", cleaned)
        if not (7 <= len(digits) <= 15):
            raise forms.ValidationError("Please enter a valid phone number (7–15 digits).")
        if (self.cleaned_data.get("country_code") or "") == "+968":
            local = digits[3:] if digits.startswith("968") else digits
            if not (len(local) == 8 and local.startswith("9")):
                raise forms.ValidationError(
                    "Oman numbers must be 8 digits starting with 9 (e.g. 9xxxxxxx)."
                )
            cleaned = "+968 " + local
        elif (self.cleaned_data.get("country_code") or "").startswith("+"):
            code = self.cleaned_data["country_code"]
            cc_digits = re.sub(r"\D", "", code)
            local = digits[len(cc_digits):] if digits.startswith(cc_digits) else digits
            if len(local) < 6:
                raise forms.ValidationError("Please enter a valid phone number (7–15 digits).")
            cleaned = f"{code} {local}"
        return cleaned[:60]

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
        if cleaned.get("website_url"):
            cleaned["_honeypot_triggered"] = True
        return cleaned

    @property
    def honeypot_triggered(self):
        return bool(self.cleaned_data.get("_honeypot_triggered"))


class ProjectDiscussionForm(BaseInquiryForm, ConsentMixin):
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
        value = _strip_html(self.cleaned_data.get("goal", ""))
        if not value:
            raise forms.ValidationError("Please describe what you want to achieve.")
        return value

    def clean_notes(self):
        return _strip_html(self.cleaned_data.get("notes", ""))

    def clean_needs(self):
        selected = self.cleaned_data.get("needs") or []
        if "not_sure_need" in selected and len(selected) > 1:
            raise forms.ValidationError(
                "'Not Sure – Please Recommend' cannot be combined with other options."
            )
        return selected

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
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Additional details (optional)"}),
        required=False,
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
        self.fields["divisions"].choice_prefix = "division_"
        self._all_service_choices = self._flatten_service_choices()
        self.fields["services"].choices = self._all_service_choices
        for service_key in SCOPED_SERVICES:
            self.fields[f"scope_{service_key}"] = forms.ChoiceField(
                label=service_key.replace("_", " ").title(),
                choices=[("", "— Select —")] + SCOPE_CHOICES[service_key],
                required=False,
                widget=forms.Select(attrs={"data-scope-for": service_key}),
            )
            self.fields[f"scope_{service_key}_custom"] = forms.CharField(
                label="Custom scope",
                required=False,
                max_length=200,
                widget=forms.TextInput(attrs={"data-scope-custom-for": service_key}),
            )
            self.fields[f"scope_{service_key}"].choice_prefix = "scope_"
        for name in [n for n in self.fields if n.startswith("scope_") and n != "scope_notes"]:
            field = self.fields[name]
            if isinstance(field.widget, (forms.TextInput, forms.Textarea, forms.Select)):
                field.widget.attrs["class"] = (field.widget.attrs.get("class", "") + " am-input").strip()
        self.order_fields([n for n in self.fields if not n.startswith("scope_")] +
                          [f"scope_{s}" for s in SCOPED_SERVICES] +
                          [f"scope_{s}_custom" for s in SCOPED_SERVICES])

    @staticmethod
    def _flatten_service_choices():
        return [(division, list(services)) for division, services in SERVICE_CATALOG.items()]

    def clean_services(self):
        valid = set(SERVICE_DIVISION)
        selected = self.cleaned_data.get("services") or []
        if any(value not in valid for value in selected):
            raise forms.ValidationError("Please select services from the list.")
        divisions = self.cleaned_data.get("divisions") or []
        if divisions:
            outside = [s for s in selected if SERVICE_DIVISION.get(s) not in divisions]
            if outside:
                raise forms.ValidationError(
                    "Selected services must belong to the selected divisions."
                )
            missing = [d for d in divisions
                       if not any(SERVICE_DIVISION.get(s) == d for s in selected)]
            if missing:
                raise forms.ValidationError(
                    "Please select at least one service for each selected division."
                )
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

    def clean(self):
        cleaned = super().clean()
        selected = cleaned.get("services") or []
        parts = []
        scope_items = []
        for service_key, scope_key in SCOPED_SERVICES.items():
            if service_key not in selected:
                continue
            value = cleaned.get(f"scope_{service_key}") or ""
            custom = _strip_html(cleaned.get(f"scope_{service_key}_custom") or "")
            service_label = dict(SERVICE_CATALOG_ITEMS).get(
                service_key, service_key.replace("_", " ").title()
            )
            if value == "custom":
                if not custom:
                    self.add_error(
                        f"scope_{service_key}_custom",
                        "Please describe the requested quantity or scope.",
                    )
                    continue
                parts.append(f"{service_label}: {custom}")
                scope_items.append({
                    "service": service_key,
                    "service_label": service_label,
                    "value": "custom",
                    "display": custom,
                })
            elif value:
                text = dict(SCOPE_CHOICES[scope_key]).get(value, value)
                parts.append(f"{service_label}: {text}")
                scope_items.append({
                    "service": service_key,
                    "service_label": service_label,
                    "value": value,
                    "display": text,
                })
        self._scope_summary = " · ".join(parts)
        self._scope_items = scope_items
        return cleaned

    @property
    def composed_scope(self):
        summary = getattr(self, "_scope_summary", "")
        extra = self.cleaned_data.get("scope", "") if hasattr(self, "cleaned_data") else ""
        if summary and extra:
            return f"{summary} · {extra}"
        return summary or extra

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.form_type = "build_request"
        instance.divisions = ", ".join(self.cleaned_data.get("divisions") or [])
        instance.services = ", ".join(self.cleaned_data.get("services") or [])
        instance.scope = self.composed_scope
        instance.scope_items = getattr(self, "_scope_items", [])
        instance.message = self.cleaned_data.get("notes", "")
        consent = self.consent_record()
        instance.consent = consent["consent"]
        instance.privacy_version = consent["privacy_version"]
        instance.consent_purpose = consent["consent_purpose"]
        if commit:
            instance.save()
        return instance

    def scope_options(self, service_key):
        scope_key = SCOPED_SERVICES.get(service_key)
        return SCOPE_CHOICES.get(scope_key, []) if scope_key else []

    def is_free_text_service(self, service_key):
        return service_key in FREE_TEXT_SERVICES


SERVICE_CATALOG_ITEMS = [
    (value, label)
    for items in SERVICE_CATALOG.values() for value, label in items
]


class GeneralContactForm(BaseInquiryForm, ConsentMixin):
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
        fields = [
            "name", "company", "email", "phone", "country_code", "country",
            "reason", "message",
        ]

    def clean_message(self):
        value = _strip_html(self.cleaned_data.get("message", ""))
        if not value:
            raise forms.ValidationError("Please enter your message.")
        return value

    def clean_general(self):
        """Role and website were removed from the general route (REV1.4 C11)."""
        return ""

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.form_type = "general_contact"
        instance.role = ""
        instance.website = ""
        consent = self.consent_record()
        instance.consent = consent["consent"]
        instance.privacy_version = consent["privacy_version"]
        instance.consent_purpose = consent["consent_purpose"]
        if commit:
            instance.save()
        return instance


INQUIRY_FORMS = {
    "project_discussion": ProjectDiscussionForm,
    "build_request": BuildRequestForm,
    "general_contact": GeneralContactForm,
}
