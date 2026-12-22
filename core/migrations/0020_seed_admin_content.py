"""Seed the new dashboard tables so the owner starts from real content.

* Legal Pages — the approved blocks that ship in ``core.content`` become rows,
  so the owner can edit the wording instead of asking for a deploy.
* Page SEO — one row per page, empty on purpose: until the owner writes the
  title and description the site keeps its built-in copy.
"""

from django.db import migrations


def seed(apps, schema_editor):
    from core.content import get_copy

    LegalSection = apps.get_model("core", "LegalSection")
    PageSEO = apps.get_model("core", "PageSEO")

    for slug in ("privacy", "terms"):
        if LegalSection.objects.filter(page=slug).exists():
            continue
        en = get_copy(f"legal.{slug}.sections", "en") or []
        fa = get_copy(f"legal.{slug}.sections", "fa") or []
        ar = get_copy(f"legal.{slug}.sections", "ar") or []
        for index, section in enumerate(en):
            LegalSection.objects.create(
                page=slug,
                order=index,
                heading_en=section.get("heading", ""),
                body_en=section.get("body", ""),
                heading_fa=(fa[index].get("heading", "") if index < len(fa) else ""),
                body_fa=(fa[index].get("body", "") if index < len(fa) else ""),
                heading_ar=(ar[index].get("heading", "") if index < len(ar) else ""),
                body_ar=(ar[index].get("body", "") if index < len(ar) else ""),
                is_active=True,
            )

    for page_key in ("home", "about", "services", "solutions", "work", "contact",
                     "privacy", "terms"):
        PageSEO.objects.get_or_create(page=page_key)


def unseed(apps, schema_editor):
    LegalSection = apps.get_model("core", "LegalSection")
    PageSEO = apps.get_model("core", "PageSEO")
    LegalSection.objects.all().delete()
    PageSEO.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0019_admin_coverage"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
