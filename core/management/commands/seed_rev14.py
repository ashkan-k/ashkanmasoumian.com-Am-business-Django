"""Seed Rev 1.4 / AM Business Connect content.

Idempotent and safe to re-run. Updates the approved copy for Solutions,
the two-person leadership team, industry order, official social links and
Connect document metadata.

The old built-in concept/demo portfolio (44 illustrated covers) is retired:
real, management-approved work is added through the admin panel only.
Re-running this command removes any leftover legacy concept covers without
touching real work or management decisions.

Usage::

    python manage.py seed_rev14
"""

import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from core.content import get_copy
from core.models import (
    CompanyDocument, Industry, LeadershipRole, Solution, SiteSettings,
    SocialLink, WorkItem,
)

LANGS = ("en", "fa", "ar")

DOCS = [
    {
        "slug": "company-profile-en", "doc_type": "profile", "language": "en", "order": 1,
        "title_en": "AM Business Company Profile", "title_fa": "پروفایل شرکت ای ام بیزینس",
        "title_ar": "ملف شركة إي إم بيزنس",
        "description_en": "Company overview, integrated divisions, capabilities and how AM Business works.",
        "description_fa": "معرفی شرکت، بخش‌های یکپارچه، قابلیت‌ها و روش کار ای ام بیزینس.",
        "description_ar": "نبذة عن الشركة وأقسامها المتكاملة وقدراتها وطريقة عملها.",
        "file": "connect/company-profile-en.pdf",
        "download_filename": "AM-Business-Company-Profile-EN.pdf",
    },
    {
        "slug": "company-profile-ar", "doc_type": "profile", "language": "ar", "order": 2,
        "title_en": "AM Business Company Profile (Arabic)", "title_fa": "پروفایل شرکت ای ام بیزینس (عربی)",
        "title_ar": "ملف شركة إي إم بيزنس",
        "description_en": "Arabic edition of the company overview, divisions, capabilities and approach.",
        "description_fa": "نسخه عربی معرفی شرکت، بخش‌ها، قابلیت‌ها و رویکرد.",
        "description_ar": "النسخة العربية من نبذة الشركة وأقسامها وقدراتها ومنهجها.",
        "file": "connect/company-profile-ar.pdf",
        "download_filename": "AM-Business-Company-Profile-AR.pdf",
    },
    {
        "slug": "one-pager-en", "doc_type": "one_pager", "language": "en", "order": 3,
        "title_en": "AM Business Integrated One-Pager", "title_fa": "وان‌پیجر یکپارچه ای ام بیزینس",
        "title_ar": "الملف المختصر المتكامل لإي إم بيزنس",
        "description_en": "A concise single-page overview of the four integrated divisions and engagement models.",
        "description_fa": "مرور مختصر یک‌صفحه‌ای از چهار بخش یکپارچه و مدل‌های همکاری.",
        "description_ar": "نظرة موجزة في صفحة واحدة على الأقسام الأربعة المتكاملة ونماذج التعاون.",
        "file": "connect/one-pager-en.pdf",
        "download_filename": "AM-Business-Integrated-One-Pager-EN.pdf",
    },
    {
        "slug": "one-pager-ar", "doc_type": "one_pager", "language": "ar", "order": 4,
        "title_en": "AM Business Integrated One-Pager (Arabic)", "title_fa": "وان‌پیجر یکپارچه ای ام بیزنس (عربی)",
        "title_ar": "الملف المختصر المتكامل لإي إم بيزنس",
        "description_en": "Arabic edition of the single-page overview of divisions and engagement models.",
        "description_fa": "نسخه عربی مرور یک‌صفحه‌ای بخش‌ها و مدل‌های همکاری.",
        "description_ar": "النسخة العربية للنظرة الموجزة على الأقسام ونماذج التعاون.",
        "file": "connect/one-pager-ar.pdf",
        "download_filename": "AM-Business-Integrated-One-Pager-AR.pdf",
    },
]

LEGACY_COVER_RE = re.compile(
    r"^work/concept-(strategy|creative|marketing|digital)-\d{2}\.svg$"
)
LEGACY_FILE_RE = re.compile(
    r"^concept-(strategy|creative|marketing|digital)-\d{2}\.svg$"
)


def translated(path, lang):
    return get_copy(path, lang, "")


def purge_legacy_gallery():
    """Remove the retired 44 concept/demo rows and their generated SVG covers."""
    removed = 0
    for row in list(WorkItem.objects.all()):
        name = "" if not row.image else (row.image.name or "")
        if LEGACY_COVER_RE.match(name):
            row.image.delete(save=False)
            row.delete()
            removed += 1

    media_work = Path(settings.MEDIA_ROOT) / "work"
    if media_work.exists():
        for path in media_work.glob("concept-*.svg"):
            if LEGACY_FILE_RE.match(path.name):
                path.unlink(missing_ok=True)
    return removed


class Command(BaseCommand):
    help = "Seed Rev 1.4 solutions, leadership, industries, Connect documents and official channels"

    def handle(self, *args, **options):
        report = {}

        # 1. Solutions copy (approved content.py is the single source)
        sol_count = 0
        for order, key in enumerate(("launch", "boost", "next", "icon"), start=1):
            base = f"solutions.solutions.{order - 1}"
            row = {"name_en": f"AM {key.title()}"}
            for lang in LANGS:
                suffix = f"_{lang}"
                row[f"name{suffix}"] = translated(f"{base}.name", lang) or row["name_en"]
                row[f"tagline{suffix}"] = translated(f"{base}.tagline", lang)
                row[f"intro{suffix}"] = translated(f"{base}.intro", lang)
                row[f"signs{suffix}"] = "\n".join(translated(f"{base}.signals", lang) or [])
                row[f"why{suffix}"] = translated(f"{base}.why", lang)
                row[f"without{suffix}"] = translated(f"{base}.without", lang)
                row[f"approach{suffix}"] = " → ".join(translated(f"{base}.flow", lang) or [])
                row[f"capabilities{suffix}"] = "; ".join(translated(f"{base}.caps", lang) or [])
                situation = get_copy("solutions.situations", lang)
                entry = situation[order - 1] if order - 1 < len(situation) else {}
                row[f"situation{suffix}"] = entry.get("line", "")
                row[f"situation_tags{suffix}"] = entry.get("detail", "")
            row.update({"order": order, "is_active": True})
            Solution.objects.update_or_create(key=key, defaults=row)
            sol_count += 1
        report["solutions"] = sol_count

        # 2. Industries — exact six, exact order
        ind_count = 0
        seen = []
        for order in range(6):
            names = {lang: translated(f"about.industries_items.{order}.name", lang) for lang in LANGS}
            if not names["en"]:
                continue
            obj, _ = Industry.objects.update_or_create(
                name_en=names["en"],
                defaults={"name_fa": names["fa"], "name_ar": names["ar"],
                          "order": order, "is_active": True},
            )
            seen.append(obj.pk)
            ind_count += 1
        Industry.objects.exclude(pk__in=seen).update(is_active=False)
        report["industries"] = ind_count

        # 3. Leadership — exactly two named people
        roles = get_copy("about.leadership_roles", "en") or []
        leader_names = []
        for order, entry in enumerate(roles):
            en = get_copy("about.leadership_roles", "en")[order]
            fa = get_copy("about.leadership_roles", "fa")[order]
            ar = get_copy("about.leadership_roles", "ar")[order]
            defaults = {
                "role": "executive", "order": order, "is_active": True,
                "title_en": en["role_title"], "title_fa": fa["role_title"], "title_ar": ar["role_title"],
                "name_fa": fa["name"], "name_ar": ar["name"],
                "bio_en": en["bio"], "bio_fa": fa["bio"], "bio_ar": ar["bio"],
                "responsibilities_en": en["text"], "responsibilities_fa": fa["text"],
                "responsibilities_ar": ar["text"],
            }
            # avoid duplicate rows if an older seed used a different title
            existing = LeadershipRole.objects.filter(name_en=en["name"]).order_by("id").first()
            if existing:
                for k, v in defaults.items():
                    setattr(existing, k, v)
                existing.save()
                obj = existing
            else:
                obj = LeadershipRole.objects.create(name_en=en["name"], **defaults)
            leader_names.append(obj.pk)
        LeadershipRole.objects.exclude(pk__in=leader_names).update(is_active=False)
        report["leadership"] = len(leader_names)

        # 4. Site settings + official social links
        site = SiteSettings.objects.first() or SiteSettings.objects.create()
        site.footer_phone = site.footer_phone or "+968 94 749 749"
        site.footer_email = "info@ambusinessintl.com"
        site.footer_instagram = "ambusinessintl"
        site.footer_linkedin = site.footer_linkedin or "showcase/ambusinessintl"
        site.notify_email = site.notify_email or "info@ambusinessintl.com"
        if not site.official_website:
            site.official_website = "https://ambusinessintl.com"
        site.save()
        socials = [
            ("linkedin", "https://www.linkedin.com/showcase/ambusinessintl/", 1),
            ("instagram", "https://www.instagram.com/ambusinessintl/", 2),
            ("whatsapp", "https://wa.me/96894749749", 3),
            ("email", "mailto:info@ambusinessintl.com", 4),
        ]
        for platform, url, order in socials:
            row = SocialLink.objects.filter(platform=platform).order_by("id").first()
            if row:
                row.url, row.is_active, row.order = url, True, order
                row.save()
            else:
                SocialLink.objects.create(platform=platform, url=url, is_active=True, order=order)
        report["socials"] = len(socials)

        # 5. Connect documents (metadata + stable private file path)
        doc_count = 0
        for data in DOCS:
            file_name = data["file"]
            defaults = {k: v for k, v in data.items() if k not in ("slug", "file")}
            defaults.update({"file": file_name, "is_active": True})
            CompanyDocument.objects.update_or_create(slug=data["slug"], defaults=defaults)
            doc_count += 1
        report["documents"] = doc_count

        # 6. Retire the old 44 concept/demo covers (real work is added manually)
        report["legacy_gallery_removed"] = purge_legacy_gallery()

        # 7. Navigation canonical order (Connect stays out of the main menu)
        from core.repairs import normalize_navigation
        normalize_navigation()

        self.stdout.write(self.style.SUCCESS(
            "Rev 1.4 seed complete — " + ", ".join(f"{k}: {v}" for k, v in report.items())
        ))
