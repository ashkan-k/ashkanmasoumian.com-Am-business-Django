"""Durable repairs for the client review of 27 Aban 1405 (Nov 2026).

The review mixes three kinds of finding, and each needs a different fix:

1. **Copy that lives in code** (:mod:`core.content`, templates) — corrected in
   place, so a fresh install is correct from day one.
2. **Copy that lives in the database** (menu rows, site settings, solution
   rows) — the review was written against the deployed demo database, which
   was seeded by *two* commands that disagreed.  Those rows must be repaired
   on every existing installation, not only on a new one.
3. **Schema gaps** (no CEO name/photo field, no localized footer location) —
   added by migration, then filled here.

This module holds the canonical data and the repair routines, so the same
logic drives the data migration, the ``repair_review_findings`` management
command and the test-suite.  Nothing here invents copy: every string is
either the client's own instruction or already-approved handoff text.

Run it idempotently — calling it twice changes nothing the second time.
"""

from __future__ import annotations

import json
import os
from datetime import datetime

from django.apps import apps
from django.db import connection, transaction

# ════════════════════════════════════════════════════════════════════════
#  1. Canonical navigation
#
#  Review §03-01: the menu carried both "Sample Work" and "Work" (pointing at
#  the same page), the Persian menu showed "نمونهکارها" twice, and "About"
#  sat in the middle.  The approved order is the six-item row below.
#  Review §03-02: the four Services sub-items must reach their own section of
#  the Services page, never About or the Home page.
# ════════════════════════════════════════════════════════════════════════

NAV_CANON = [
    {"order": 1, "en": "Home", "fa": "خانه", "ar": "الرئيسية", "url": "/"},
    {"order": 2, "en": "About", "fa": "درباره ما", "ar": "من نحن", "url": "/about/"},
    {"order": 3, "en": "Services", "fa": "خدمات", "ar": "الخدمات", "url": "/services/"},
    {"order": 4, "en": "Solutions", "fa": "راهکارها", "ar": "الحلول", "url": "/solutions/"},
    {"order": 5, "en": "Work", "fa": "نمونه‌کارها", "ar": "أعمالنا", "url": "/work/"},
    {"order": 6, "en": "Contact", "fa": "تماس", "ar": "اتصل بنا", "url": "/contact/"},
]

#: Sub-items shown under Services.  Each URL is an anchor on /services/.
SERVICES_NAV = [
    {"order": 1, "en": "Strategy & Advisory", "fa": "استراتژی و مشاوره",
     "ar": "الاستراتيجية والاستشارات", "url": "/services/#strategy"},
    {"order": 2, "en": "Creative Studio", "fa": "استودیو خلاقیت",
     "ar": "الاستوديو الإبداعي", "url": "/services/#creative"},
    {"order": 3, "en": "Marketing & Growth", "fa": "بازاریابی و رشد",
     "ar": "التسويق والنمو", "url": "/services/#marketing"},
    {"order": 4, "en": "Digital & AI Solutions", "fa": "راهکارهای دیجیتال و هوش مصنوعی",
     "ar": "الحلول الرقمية والذكاء الاصطناعي", "url": "/services/#digital"},
]

#: Rows created by the older ``seed_data`` command.  They duplicate the
#: canonical URLs above; they are removed (never an editor's own item).
LEGACY_NAV = [
    ("Home", "/"),
    ("Services", "/services/"),
    ("About", "/about/"),
    ("Contact Us", "/contact/"),
]

#: Labels that mean "not translated yet" and must be replaced by canon text.
PLACEHOLDER_TITLES = {
    "ddd", "ddddddd", "بيت", "ب ت ي", "ملف", "مَلَف", "house", "?", "tbd", "xxx",
}

# ════════════════════════════════════════════════════════════════════════
#  2. Text repairs (review page 6)
#
#  Applied to every translatable text column of every core model, so the fix
#  lands wherever the phrase was pasted — not only on the screen the reviewer
#  happened to open.
# ════════════════════════════════════════════════════════════════════════

STRING_FIXES = [
    # ── Arabic (page 6, first table) ──
    ("استراتيجية إدارة الأصول والاستشارات", "الاستراتيجية والاستشارات"),
    ("البحث قبل على التوصية", "البحث قبل التوصية"),
    ("الاستراتيجية قبل على التنفيذ", "الاستراتيجية قبل التنفيذ"),
    ("اتجاه واضح قبل من الفعل", "اتجاه واضح قبل الفعل"),
    ("حيث تخلق التكامل", "حيث يخلق التكامل"),
    ("استراتيجي وحدد", "ضع الاستراتيجية وحدد"),
    # Arabic menu labels that were never translated.
    ("بيت", "الرئيسية"),
    ("مَلَف", "أعمالنا"),
    ("ملف أعمالنا", "أعمالنا"),
    # ── Persian (page 6, second table) ──
    ("سراسخ", "سراسر"),
    ("خلیج فارسی", "خلیج فارس"),
    ("شرکت‌های بین‌المللی ورود به خلیج فارس",
     "شرکت‌های بین‌المللی در حال ورود به بازار خلیج فارس"),
    ("راه حل های دیجیتال", "راهکارهای دیجیتال"),
    ("رشد و بازاریابی", "بازاریابی و رشد"),
    ("آماده‌اید · راه‌اندازی · کسب‌وکار", "کسب‌وکار · راه‌اندازی · آماده‌اید"),
    ("آماده‌اید · راه‌اندازی · کسب وکار", "کسب‌وکار · راه‌اندازی · آماده‌اید"),
]

#: Legacy site-settings values that the review flagged (page 4, items 04/05).
LEGACY_ADDRESS_MARKERS = ("murtafaat", "al matar", "al seeb", "murtfaat")
LEGACY_COPYRIGHT_MARKERS = ("creative division", "تیم خلاق", "الإبداعي", "by am business")

ADDRESS_BY_LANG = {
    "en": "Muscat, Sultanate of Oman",
    "fa": "مسقط، سلطنت عمان",
    "ar": "مسقط، سلطنة عُمان",
}
COPYRIGHT_BY_LANG = {
    "en": "All rights reserved.",
    "fa": "همه حقوق محفوظ است.",
    "ar": "جميع الحقوق محفوظة.",
}


# ════════════════════════════════════════════════════════════════════════
#  Helpers
# ════════════════════════════════════════════════════════════════════════

def _text_fields(model):
    """Every CharField/TextField on ``model``."""
    for field in model._meta.get_fields():
        if field.get_internal_type() in ("CharField", "TextField"):
            yield field


def _is_placeholder(value):
    return (value or "").strip().lower() in PLACEHOLDER_TITLES


def _norm_url(url):
    """Compare URLs without caring about a trailing slash."""
    url = (url or "").strip()
    if not url.startswith("/"):
        url = "/" + url
    return url.rstrip("/") or "/"


def _existing_columns(model):
    """Column names currently present for ``model`` in the live database.

    Data migrations call this module with the *current* models, which may
    already declare columns that a later migration has not created yet.
    """
    table = model._meta.db_table
    with connection.cursor() as cursor:
        try:
            return {col.name for col in connection.introspection.get_table_description(cursor, table)}
        except Exception:
            # A later migration has not created this table yet.
            return set()


def apply_string_fixes(dry_run=False):
    """Replace every reviewed phrase in every text column.

    Returns one record per changed field so the caller can print an audit
    trail.  Values are matched literally (no regex, no word boundaries) so a
    phrase embedded in a longer sentence is repaired too.
    """
    changes = []
    for model in apps.get_app_config("core").get_models():
        present = _existing_columns(model)
        fields = [f.name for f in _text_fields(model) if f.column in present]
        if not fields:
            continue
        for row in model.objects.all().only("pk", *fields):
            changed_fields = []
            for field_name in fields:
                value = getattr(row, field_name, None)
                if not isinstance(value, str) or not value:
                    continue
                new_value = value
                for bad, good in STRING_FIXES:
                    if bad in new_value:
                        new_value = new_value.replace(bad, good)
                if new_value != value:
                    changes.append({
                        "model": model.__name__, "pk": row.pk, "field": field_name,
                        "before": value, "after": new_value,
                    })
                    setattr(row, field_name, new_value)
                    changed_fields.append(field_name)
            if changed_fields and not dry_run:
                row.save(update_fields=changed_fields)
    return changes


def normalize_navigation(dry_run=False, backup_dir=None, force_labels=True):
    """Make the menu exactly the approved six items + four Services anchors.

    ``force_labels`` rewrites the three labels of every canonical destination
    to the wording the client approved.  The deployed demo called /work/
    "Portfolio" and /contact/ "Contact Us"; both are the same pages, so the
    label is what has to change.  Pass ``force_labels=False`` to keep labels
    an editor has since changed by hand.

    Idempotent: a correct menu is left untouched.  Deleted rows are written to
    ``backup_dir`` as JSON before removal, so nothing is lost silently.
    """
    from .models import Navigation

    report = {"created": [], "updated": [], "deleted": [], "children_reset": []}

    def remember(row):
        return {
            "id": row.id, "title_en": row.title_en, "title_fa": row.title_fa,
            "title_ar": row.title_ar, "url": row.url, "order": row.order,
            "parent_id": row.parent_id,
        }

    def rows_for(url, parent=None):
        """Rows matching ``url``, tolerating a missing or extra trailing slash."""
        wanted = _norm_url(url)
        out = [row for row in Navigation.objects.filter(parent=parent).order_by("id")
               if _norm_url(row.url) == wanted]
        return out

    # ── Top level ──
    for item in NAV_CANON:
        rows = rows_for(item["url"])
        if not rows:
            report["created"].append(item["url"])
            if not dry_run:
                Navigation.objects.create(
                    title_en=item["en"], title_fa=item["fa"], title_ar=item["ar"],
                    url=item["url"], order=item["order"], is_active=True,
                )
            continue

        keep, extras = rows[0], rows[1:]
        field_changes = []
        for lang in ("en", "fa", "ar"):
            field = f"title_{lang}"
            current = (getattr(keep, field) or "").strip()
            wanted = item[lang]
            replace = force_labels or (not current) or _is_placeholder(current)
            if replace and current != wanted:
                setattr(keep, field, wanted)
                field_changes.append(field)
        if keep.order != item["order"]:
            keep.order = item["order"]
            field_changes.append("order")
        if not keep.is_active:
            keep.is_active = True
            field_changes.append("is_active")
        if field_changes:
            report["updated"].append({"url": item["url"], "fields": field_changes})
            if not dry_run:
                keep.save(update_fields=field_changes)

        for extra in extras:
            report["deleted"].append(remember(extra))
            if not dry_run:
                extra.delete()

    # Legacy rows whose label came from the old seed and whose URL is now
    # canonical are duplicates by definition; anything else is left alone.
    legacy_labels = {label for label, _ in LEGACY_NAV}
    canon_urls = {_norm_url(item["url"]) for item in NAV_CANON}
    leftovers = [row for row in Navigation.objects.filter(parent__isnull=True).order_by("order", "id")
                 if row.title_en in legacy_labels and _norm_url(row.url) not in canon_urls]
    for row in leftovers:
        report["deleted"].append(remember(row))
        if not dry_run:
            row.delete()

    # ── Services children ──
    services_rows = rows_for("/services/")
    services = services_rows[0] if services_rows else None
    if services is not None:
        current = list(Navigation.objects.filter(parent=services).order_by("order", "id"))
        wanted_urls = [child["url"] for child in SERVICES_NAV]

        for child, spec in zip(current, SERVICES_NAV):
            changed = []
            if child.url != spec["url"]:
                child.url = spec["url"]
                changed.append("url")
            if child.title_en != spec["en"]:
                child.title_en = spec["en"]
                changed.append("title_en")
            if child.title_fa != spec["fa"]:
                child.title_fa = spec["fa"]
                changed.append("title_fa")
            if child.title_ar != spec["ar"]:
                child.title_ar = spec["ar"]
                changed.append("title_ar")
            if child.order != spec["order"]:
                child.order = spec["order"]
                changed.append("order")
            if not child.is_active:
                child.is_active = True
                changed.append("is_active")
            if changed:
                report["children_reset"].append({"url": spec["url"], "fields": changed})
                if not dry_run:
                    child.save(update_fields=changed)

        # More rows than the approved four → the surplus goes.
        for extra in current[len(SERVICES_NAV):]:
            report["deleted"].append(remember(extra))
            if not dry_run:
                extra.delete()

        # Fewer rows than four → create the missing ones.
        for spec in SERVICES_NAV[len(current):]:
            if spec["url"] in wanted_urls:
                report["created"].append(spec["url"])
                if not dry_run:
                    Navigation.objects.create(
                        title_en=spec["en"], title_fa=spec["fa"], title_ar=spec["ar"],
                        url=spec["url"], order=spec["order"], is_active=True,
                        parent=services,
                    )

    if report["deleted"] and backup_dir and not dry_run:
        os.makedirs(backup_dir, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        with open(os.path.join(backup_dir, f"navigation-{stamp}.json"), "w", encoding="utf-8") as fh:
            json.dump(report["deleted"], fh, ensure_ascii=False, indent=1)

    return report


def normalize_site_settings(dry_run=False):
    """One address, one copyright line, in all three languages."""
    from django.db import connection
    from .models import SiteSettings

    report = {"updated": [], "created": False}
    table = SiteSettings._meta.db_table
    with connection.cursor() as cursor:
        existing = {col.name for col in connection.introspection.get_table_description(cursor, table)}
    fields = [f.name for f in SiteSettings._meta.concrete_fields if f.name in existing]
    site = SiteSettings.objects.only(*fields).first()
    if site is None:
        return report

    changed = []

    for lang in ("en", "fa", "ar"):
        field = f"address_{lang}"
        value = getattr(site, field, "") or "" if field in existing else ""
        if field in existing and ((not value.strip()) or any(m in value.lower() for m in LEGACY_ADDRESS_MARKERS)):
            setattr(site, field, ADDRESS_BY_LANG[lang])
            changed.append(field)

        location_field = "footer_location" if lang == "en" else f"footer_location_{lang}"
        location = getattr(site, location_field, "") or "" if location_field in existing else ""
        if location_field in existing and ((not location.strip()) or any(m in location.lower() for m in LEGACY_ADDRESS_MARKERS)):
            setattr(site, location_field, ADDRESS_BY_LANG[lang])
            changed.append(location_field)

        copy_field = f"copyright_text_{lang}"
        copy = getattr(site, copy_field, "") or "" if copy_field in existing else ""
        if copy_field in existing and ((not copy.strip()) or any(m in copy.lower() for m in LEGACY_COPYRIGHT_MARKERS)):
            setattr(site, copy_field, COPYRIGHT_BY_LANG[lang])
            changed.append(copy_field)

    if changed:
        report["updated"] = changed
        if not dry_run:
            site.save(update_fields=changed)
    return report


def normalize_leadership(dry_run=False):
    """Give the Founder & CEO row the profile the client asked for (page 4-01).

    Only the *name* and a one-paragraph profile built from already-approved
    focus areas are filled in; the photo stays an upload that the owner
    completes from the dashboard, because no portrait file was supplied.
    """
    from .models import LeadershipRole

    report = {"updated": []}
    row = LeadershipRole.objects.filter(title_en__icontains="CEO").order_by("order").first()
    if row is None:
        return report

    desired = {
        "name_en": "Dr. Ashkan Masoumian",
        "name_fa": "دکتر اشکان معصومیان",
        "name_ar": "د. أشكان معصوميان",
        "bio_en": ("Founder and CEO of AM Business. Leads strategic direction, corporate growth, "
                   "business development, partnerships and GCC expansion."),
        "bio_fa": ("بنیان‌گذار و مدیرعامل ای ام بیزینس. رهبری جهت‌گیری استراتژیک، رشد سازمانی، توسعه "
                   "کسب‌وکار، مشارکت‌ها و گسترش در خلیج فارس."),
        "bio_ar": ("المؤسس والرئيس التنفيذي لإي إم بيزنس. يقود التوجه الاستراتيجي ونمو الشركة وتطوير "
                   "الأعمال والشراكات والتوسع في دول الخليج."),
    }
    changed = []
    for field, value in desired.items():
        if not (getattr(row, field, "") or "").strip():
            setattr(row, field, value)
            changed.append(field)
    if changed:
        report["updated"] = changed
        if not dry_run:
            row.save(update_fields=changed)
    return report


def normalize_social_profiles(dry_run=False):
    """Publish the approved social destinations (Rev 1.2, correction 03).

    LinkedIn is a *showcase* page (``showcase/ambusinessintl``), not a company
    page, and WhatsApp is the business number.  Instagram is deliberately left
    alone: its exact URL is still awaiting the owner's confirmation, and the
    footer hides the legacy handle until then.
    """
    from .models import SiteSettings, SocialLink

    report = {"updated": []}
    from django.db import connection
    table = SiteSettings._meta.db_table
    with connection.cursor() as cursor:
        existing = {col.name for col in connection.introspection.get_table_description(cursor, table)}
    fields = [f.name for f in SiteSettings._meta.concrete_fields if f.name in existing]
    site = SiteSettings.objects.only(*fields).first()
    if site is not None:
        changed = []
        linkedin = (site.footer_linkedin or "").strip() if "footer_linkedin" in existing else ""
        if "footer_linkedin" in existing and (not linkedin or "company/ambusinessintl" in linkedin.lower() or linkedin.lower() == "ambusinessintl"):
            site.footer_linkedin = "showcase/ambusinessintl"
            changed.append("footer_linkedin")
        if "footer_whatsapp" in existing and not (site.footer_whatsapp or "").strip():
            site.footer_whatsapp = "+968 94 749 749"
            changed.append("footer_whatsapp")
        if changed:
            report["updated"].extend(f"SiteSettings.{f}" for f in changed)
            if not dry_run:
                site.save(update_fields=changed)

    for row in SocialLink.objects.filter(platform__iexact="linkedin"):
        url = (row.url or "").strip()
        if "linkedin.com/company/ambusinessintl" in url.lower():
            row.url = "https://www.linkedin.com/showcase/ambusinessintl"
            report["updated"].append(f"SocialLink#{row.pk}.url")
            if not dry_run:
                row.save(update_fields=["url"])

    if not SocialLink.objects.filter(platform__iexact="whatsapp", url__icontains="96894749749").exists():
        report["updated"].append("SocialLink.whatsapp")
        if not dry_run:
            SocialLink.objects.create(
                platform="whatsapp", url="https://wa.me/96894749749",
                is_active=True, order=2,
            )
    return report


#: Legacy leadership cards removed by Rev 1.2 (A-06).  Matched by title so an
#: editor's own row is never deleted by accident.
LEGACY_LEADERSHIP_TITLES = (
    "Creative Director",
    "Media Production Director",
    "Functional Leadership Across",
)

#: Approved Founder & CEO copy (handoff p.29 / Company Profile p.5).
FOUNDER = {
    "title_en": "Founder & CEO",
    "title_fa": "بنیان‌گذار و مدیرعامل",
    "title_ar": "المؤسس والرئيس التنفيذي",
    "name_en": "Dr. Ashkan Masoumian",
    "name_fa": "دکتر اشکان معصومیان",
    "name_ar": "د. أشكان معصوميان",
    "bio_en": ("Leads the strategic direction, growth, major client relationships, and overall "
               "development of AM Business."),
    "bio_fa": ("رهبری جهت‌گیری استراتژیک، رشد، روابط با مشتریان کلیدی و توسعه کلی ای ام بیزینس."),
    "bio_ar": ("يقود التوجه الاستراتيجي والنمو وعلاقات العملاء الرئيسيين والتطوير الشامل لإي إم بيزنس."),
    "responsibilities_en": ("Business Strategy · Strategic Advisory · Business Development · "
                            "Strategic Partnerships · GCC Growth"),
    "responsibilities_fa": ("استراتژی کسب‌وکار · مشاوره استراتژیک · توسعه کسب‌وکار · "
                            "مشارکت‌های استراتژیک · رشد در خلیج فارس"),
    "responsibilities_ar": ("استراتيجية الأعمال · الاستشارات الاستراتيجية · تطوير الأعمال · "
                            "الشراكات الاستراتيجية · النمو الخليجي"),
}


#: Responsibilities strings written by the pre-1.2 seeds.  Only these are
#: replaced; anything an editor typed by hand is left alone.
LEGACY_FOUNDER_RESPONSIBILITIES = {
    "Strategic Direction / Corporate Growth / Business Development / Partnerships / GCC Expansion",
}

#: Founder biographies written by the pre-1.2 seeds.  Matched by prefix so a
#: seed that only differs in trailing punctuation still receives the approved
#: p.29 sentence ("Leads the strategic direction, growth, major client
#: relationships, and overall development of AM Business.").
LEGACY_FOUNDER_BIOS = (
    "Founder and CEO of AM Business.",
    "بنیان‌گذار و مدیرعامل ای ام بیزینس.",
    "المؤسس والرئيس التنفيذي لإي إم بيزنس.",
)


def normalize_leadership_roster(dry_run=False):
    """Leave exactly one leadership card: the Founder & CEO.

    Rev 1.2 (A-06) removes the unnamed role cards.  Only the founder's real
    name, portrait and approved description are shown; no other manager is
    introduced in this section.  That is a presentation decision — it does not
    claim the other roles are fictitious, so no "hypothetical manager" wording
    is used anywhere.
    """
    from .models import LeadershipRole

    report = {"updated": [], "deleted": [], "created": False}

    removed = LeadershipRole.objects.filter(title_en__in=LEGACY_LEADERSHIP_TITLES)
    for row in removed:
        report["deleted"].append({"id": row.pk, "title_en": row.title_en})
        if not dry_run:
            row.delete()

    founder = (LeadershipRole.objects.filter(title_en__icontains="CEO").order_by("order", "id").first()
               or LeadershipRole.objects.filter(name_en__icontains="Masoumian").order_by("order", "id").first())
    if founder is None:
        report["created"] = True
        if not dry_run:
            LeadershipRole.objects.create(
                role="executive", order=0, is_active=True, **FOUNDER
            )
        return report

    changed = []
    for field, value in FOUNDER.items():
        current = (getattr(founder, field, "") or "").strip()
        replace = not current or current in LEGACY_FOUNDER_RESPONSIBILITIES
        if field.startswith("bio_"):
            replace = not current or current.startswith(LEGACY_FOUNDER_BIOS)
        # The card label is always the approved one; prose is only filled when
        # blank (or when it is the superseded seed text).
        if field.startswith("title_"):
            replace = True
        if replace and current != value:
            setattr(founder, field, value)
            changed.append(field)
    if founder.role != "executive":
        founder.role = "executive"
        changed.append("role")
    if founder.order != 0:
        founder.order = 0
        changed.append("order")
    if not founder.is_active:
        founder.is_active = True
        changed.append("is_active")
    if changed:
        report["updated"] = changed
        if not dry_run:
            founder.save(update_fields=changed)
    return report


#: Legacy brand hexes → official Company Profile colours (Rev 1.2, correction
#: 01).  The handoff's own note says its proposed values are only suggestions
#: and the brand file has priority, so every stored colour is migrated here.
BRAND_COLOUR_MAP = {
    "#530e69": "#400a56",
    "#3a0a4a": "#2c0739",
    "#2b0736": "#1c0424",
    "#e2a83e": "#ebcd6a",
    "#c4912e": "#b4751b",
    "#f0c477": "#f4e3a6",
    "#6d1a8a": "#5a1276",
    "#8b2fa8": "#7a2395",
    "#f5d68a": "#f4e3a6",
    "#fdf3dd": "#fdf8e7",
}


#: Arabic solution fields that were filled with leftover menu labels or an
#: unfinished-translation marker instead of the approved solution copy.
KNOWN_BAD_SOLUTION_COPY = {
    ("launch", "tagline_ar"): {"الاستراتيجية والاستشارات"},
    ("boost", "tagline_ar"): {"هذه الصفحة قيد الترجمة"},
}
LAUNCH_SIGNS_AR_LEFTOVER = (
    "البحث قبل التوصية\n"
    "الاستراتيجية قبل التنفيذ\n"
    "اتجاه واضح قبل الفعل\n"
    "حيث يخلق التكامل\n"
    "ضع الاستراتيجية وحدد"
)


def _approved_solution_value(key, field):
    """Approved FA/AR/EN solution copy from :mod:`core.content`."""
    from .content import get_copy

    order = {"launch": 0, "boost": 1, "next": 2, "icon": 3}[key]
    name, lang = field.rsplit("_", 1)
    base = f"solutions.solutions.{order}"
    if name == "signs":
        return "\n".join(get_copy(f"{base}.signals", lang) or [])
    if name == "approach":
        return " → ".join(get_copy(f"{base}.flow", lang) or [])
    if name == "capabilities":
        return "; ".join(get_copy(f"{base}.caps", lang) or [])
    return get_copy(f"{base}.{name}", lang, "")


def normalize_solution_copy(dry_run=False):
    """Replace known-bad Arabic solution fields with the approved copy.

    Editor-written translations are left alone. Only the leftover menu label,
    the unfinished-translation marker, and the homepage why-list pasted into
    AM Launch signals are rewritten.
    """
    from .models import Solution

    report = {"updated": []}
    if "core_solution" not in connection.introspection.table_names():
        return report

    for solution in Solution.objects.all():
        changed = []
        for (key, field), bad_values in KNOWN_BAD_SOLUTION_COPY.items():
            if solution.key != key:
                continue
            current = (getattr(solution, field, "") or "").strip()
            if current in bad_values:
                setattr(solution, field, _approved_solution_value(key, field))
                changed.append(field)
        if solution.key == "launch":
            current_signs = (solution.signs_ar or "").strip()
            if current_signs == LAUNCH_SIGNS_AR_LEFTOVER or (
                "البحث قبل التوصية" in current_signs
                and "تبدأ عملاً جديداً" not in current_signs
            ):
                solution.signs_ar = _approved_solution_value("launch", "signs_ar")
                changed.append("signs_ar")
        english_caps = (solution.capabilities_en or "").strip()
        for lang in ("fa", "ar"):
            field = f"capabilities_{lang}"
            current = (getattr(solution, field, "") or "").strip()
            approved = _approved_solution_value(solution.key, field)
            # Seeded FA/AR rows were copies of the English labels. Replace only
            # those leftovers; an editor-written translation stays untouched.
            if approved and (not current or current == english_caps):
                setattr(solution, field, approved)
                changed.append(field)
        if changed:
            report["updated"].extend(
                f"Solution[{solution.key}].{field}" for field in changed
            )
            if not dry_run:
                solution.save(update_fields=changed)
    return report


def normalize_brand_colours(dry_run=False):
    """Rewrite stored theme colours to the official brand palette."""
    from .models import SectionStyle, SiteSettings

    report = {"updated": []}
    fields = ("background_color", "overlay_color", "text_color", "heading_color",
              "card_background", "card_text_color")

    for row in SectionStyle.objects.all():
        changed = []
        for field in fields:
            value = (getattr(row, field, "") or "").strip()
            replacement = BRAND_COLOUR_MAP.get(value.lower())
            if replacement:
                setattr(row, field, replacement)
                changed.append(field)
        if changed:
            report["updated"].extend(f"SectionStyle[{row.section}].{f}" for f in changed)
            if not dry_run:
                row.save(update_fields=changed)

    from django.db import connection
    table = SiteSettings._meta.db_table
    with connection.cursor() as cursor:
        existing = {col.name for col in connection.introspection.get_table_description(cursor, table)}
    fields = [f.name for f in SiteSettings._meta.concrete_fields if f.name in existing]
    site = SiteSettings.objects.only(*fields).first()
    if site is not None and "footer_background_color" in existing:
        value = (site.footer_background_color or "").strip()
        replacement = BRAND_COLOUR_MAP.get(value.lower())
        if replacement:
            site.footer_background_color = replacement
            report["updated"].append("SiteSettings.footer_background_color")
            if not dry_run:
                site.save(update_fields=["footer_background_color"])
    return report


@transaction.atomic
def repair_review_findings(dry_run=False, backup_dir=None, force_labels=True):
    """Run every repair; safe to call on every deploy."""
    if dry_run:
        # Don't let a dry run touch the database at all.
        with transaction.atomic():
            report = _run_all(dry_run=True, backup_dir=backup_dir,
                              force_labels=force_labels)
            transaction.set_rollback(True)
        return report
    return _run_all(dry_run=False, backup_dir=backup_dir, force_labels=force_labels)


def _run_all(dry_run=False, backup_dir=None, force_labels=True):
    return {
        "strings": apply_string_fixes(dry_run=dry_run),
        "navigation": normalize_navigation(dry_run=dry_run, backup_dir=backup_dir,
                                           force_labels=force_labels),
        "site_settings": normalize_site_settings(dry_run=dry_run),
        "leadership": normalize_leadership(dry_run=dry_run),
        "leadership_roster": normalize_leadership_roster(dry_run=dry_run),
        "brand_colours": normalize_brand_colours(dry_run=dry_run),
        "solution_copy": normalize_solution_copy(dry_run=dry_run),
        "social_profiles": normalize_social_profiles(dry_run=dry_run),
    }
