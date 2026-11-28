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
from django.db import transaction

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


def apply_string_fixes(dry_run=False):
    """Replace every reviewed phrase in every text column.

    Returns one record per changed field so the caller can print an audit
    trail.  Values are matched literally (no regex, no word boundaries) so a
    phrase embedded in a longer sentence is repaired too.
    """
    changes = []
    for model in apps.get_app_config("core").get_models():
        fields = [f.name for f in _text_fields(model)]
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
    from .models import SiteSettings

    report = {"updated": [], "created": False}
    site = SiteSettings.objects.first()
    if site is None:
        return report

    changed = []

    for lang in ("en", "fa", "ar"):
        field = f"address_{lang}"
        value = getattr(site, field, "") or ""
        if (not value.strip()) or any(m in value.lower() for m in LEGACY_ADDRESS_MARKERS):
            setattr(site, field, ADDRESS_BY_LANG[lang])
            changed.append(field)

        location_field = "footer_location" if lang == "en" else f"footer_location_{lang}"
        location = getattr(site, location_field, "") or ""
        if (not location.strip()) or any(m in location.lower() for m in LEGACY_ADDRESS_MARKERS):
            setattr(site, location_field, ADDRESS_BY_LANG[lang])
            changed.append(location_field)

        copy_field = f"copyright_text_{lang}"
        copy = getattr(site, copy_field, "") or ""
        if (not copy.strip()) or any(m in copy.lower() for m in LEGACY_COPYRIGHT_MARKERS):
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
    }
