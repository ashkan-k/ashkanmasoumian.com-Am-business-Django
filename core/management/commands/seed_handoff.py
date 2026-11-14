"""Seed the v1.0 handoff content into the new content tables.

Idempotent: existing rows are never overwritten, so an editor's changes
survive a re-run.  Work items and engagement snapshots are deliberately NOT
seeded — the handoff forbids invented projects and hides that section until
genuine, approved material exists.

Usage::

    python manage.py seed_handoff
"""

from django.core.management.base import BaseCommand

from core.content import get_copy
from core.models import Solution, Industry, LeadershipRole, Navigation

LANGS = ("en", "fa", "ar")


def translated(path, lang):
    return get_copy(path, lang, "")


def fill_empty(obj, values):
    """Backfill blank fields without overwriting anything an editor typed."""
    changed = []
    for field, value in values.items():
        if value in (None, ""):
            continue
        if getattr(obj, field, None) in (None, ""):
            setattr(obj, field, value)
            changed.append(field)
    if changed:
        obj.save(update_fields=changed)
    return bool(changed)


class Command(BaseCommand):
    help = "Seed the four Solutions, six Industries, three Leadership roles and the six-page navigation"

    def handle(self, *args, **options):
        created = {"solutions": 0, "industries": 0, "leadership": 0, "navigation": 0}

        # ── 1. The four integrated Business Solutions ───────────────────
        for order, key in enumerate(("launch", "boost", "next", "icon"), start=1):
            base = f"solutions.solutions.{order - 1}"
            row = {"order": order}
            for lang in LANGS:
                suffix = f"_{lang}"
                row[f"name{suffix}"] = translated(f"{base}.name", lang)
                row[f"tagline{suffix}"] = translated(f"{base}.tagline", lang)
                row[f"intro{suffix}"] = translated(f"{base}.intro", lang)
                row[f"signs{suffix}"] = "\n".join(translated(f"{base}.signals", lang) or [])
                row[f"why{suffix}"] = translated(f"{base}.why", lang)
                row[f"without{suffix}"] = translated(f"{base}.without", lang)
                row[f"approach{suffix}"] = " → ".join(translated(f"{base}.flow", lang) or [])
                row[f"capabilities{suffix}"] = "; ".join(translated(f"{base}.caps", lang) or [])
            # Situation blurbs come from the "which situation" table.
            for lang in LANGS:
                suffix = f"_{lang}"
                situation = get_copy("solutions.situations", lang)
                entry = situation[order - 1] if order - 1 < len(situation) else {}
                row[f"situation{suffix}"] = entry.get("line", "")
                row[f"situation_tags{suffix}"] = entry.get("detail", "")
            obj, was_created = Solution.objects.get_or_create(key=key, defaults=row)
            if was_created:
                created["solutions"] += 1
            elif fill_empty(obj, row):
                created["solutions"] += 1

        # ── 2. Selected industry focus ──────────────────────────────────
        for order in range(6):
            names = {lang: translated(f"about.industries_items.{order}.name", lang) for lang in LANGS}
            if not names["en"]:
                continue
            obj, was_created = Industry.objects.get_or_create(
                name_en=names["en"],
                defaults={"name_fa": names["fa"], "name_ar": names["ar"],
                          "order": order, "is_active": True},
            )
            if was_created:
                created["industries"] += 1
            elif fill_empty(obj, {"name_fa": names["fa"], "name_ar": names["ar"]}):
                created["industries"] += 1

        # ── 3. Leadership roles (titles only — never names or photos) ────
        for order in range(3):
            titles = {lang: translated(f"about.leadership_roles.{order}.name", lang) for lang in LANGS}
            if not titles["en"]:
                continue
            values = {
                "title_fa": titles["fa"], "title_ar": titles["ar"],
                "responsibilities_en": translated(f"about.leadership_roles.{order}.text", "en"),
                "responsibilities_fa": translated(f"about.leadership_roles.{order}.text", "fa"),
                "responsibilities_ar": translated(f"about.leadership_roles.{order}.text", "ar"),
            }
            obj, was_created = LeadershipRole.objects.get_or_create(
                title_en=titles["en"],
                defaults={"role": "functional", "order": order, "is_active": True, **values},
            )
            if was_created:
                created["leadership"] += 1
            elif fill_empty(obj, values):
                created["leadership"] += 1

        # ── 4. Six-page navigation ──────────────────────────────────────
        nav = [
            ("Home", "خانه", "الرئيسية", "/"),
            ("About", "درباره ما", "من نحن", "/about/"),
            ("Services", "خدمات", "الخدمات", "/services/"),
            ("Solutions", "راهکارها", "الحلول", "/solutions/"),
            ("Work", "نمونهکارها", "أعمالنا", "/work/"),
            ("Contact", "تماس", "اتصل بنا", "/contact/"),
        ]
        for order, (en, fa, ar, url) in enumerate(nav, start=1):
            if Navigation.objects.filter(url=url, parent=None).exists():
                continue
            Navigation.objects.create(
                title_en=en, title_fa=fa, title_ar=ar,
                url=url, order=order, is_active=True,
            )
            created["navigation"] += 1

        self.stdout.write(self.style.SUCCESS(
            "Handoff seed complete — solutions: {solutions}, industries: {industries}, "
            "leadership: {leadership}, navigation: {navigation}".format(**created)
        ))
        self.stdout.write(
            "Work items and engagement snapshots were left empty on purpose "
            "(handoff: no invented projects; the section stays hidden)."
        )
