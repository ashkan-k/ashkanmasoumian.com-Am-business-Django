"""Rebuild the database state the client reviewed (before the repair).

The review was written against the deployed demo, whose database was seeded
by two commands that disagreed.  This script puts those exact defects back so
the repair can be demonstrated on a real database instead of a claim:

    python _work/sim/inject_defects.py            # reproduce the review build
    python _dev_manage.py repair_review_findings  # repair it
    python tests/client_review_check.py           # prove every item

Nothing here is invented: each defect is quoted from the review PDF.
It is re-runnable — it repairs first, then injects.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django  # noqa: E402

django.setup()

from core.models import Navigation, SiteSettings, Solution  # noqa: E402
from core.repairs import repair_review_findings  # noqa: E402


def main():
    # Always start from the canonical state, so the script can be re-run.
    repair_review_findings()
    print("Injecting the reviewed state…")

    services = Navigation.objects.filter(url="/services/", parent__isnull=True).first()
    if services is None:
        raise SystemExit("run the migrations first: no Services menu row")

    # ── §03-01  the menu carried duplicate rows for the same pages ──
    legacy = [
        ("Home", "خانه", "بيت", "/", 0),
        ("Services", "خدمات", "الخدمات", "/services/", 1),
        ("About", "درباره ما", "", "/about/", 2),
        ("Contact Us", "تماس با ما", "", "/contact/", 3),
    ]
    for en, fa, ar, url, order in legacy:
        Navigation.objects.create(
            title_en=en, title_fa=fa, title_ar=ar, url=url, order=order, is_active=True,
        )
        print(f"  + duplicate top-level {en!r} -> {url}")

    work = Navigation.objects.filter(url="/work/", parent__isnull=True).first()
    if work:
        work.title_ar = "مَلَف"
        work.save(update_fields=["title_ar"])
    Navigation.objects.create(
        title_en="Work", title_fa="کارها", title_ar="مَلَف",
        url="/work/", order=5, is_active=True,
    )
    print("  + second Work item (کارها / مَلَف)")

    # ── §03-02  three sub-items went to the home page, one to About ──
    children = list(Navigation.objects.filter(parent=services).order_by("order", "id"))
    for child, url in zip(children, ["/about/", "/", "/", "/"]):
        child.url = url
        child.save(update_fields=["url"])
        print(f"  + sub-item {child.title_en!r} now points at {url}")

    # ── §04-04 / §04-05  the footer carried the street address and old line ──
    site = SiteSettings.objects.first()
    if site:
        site.footer_location = "Murtafaat Al Matar, Al Seeb, Muscat Governorate"
        site.address_en = "Murtafaat Al Matar, Al Seeb, Muscat Governorate"
        site.address_fa = "مورتافات المطار، السيب، محافظة مسقط"
        site.address_ar = "مورتافات المطار، السيب، محافظة مسقط"
        site.copyright_text_en = "By Am Business Creative Division"
        site.copyright_text_fa = "توسط تیم خلاق ای ام بیزینس"
        site.copyright_text_ar = "من فريق إي إم بيزنس الإبداعي"
        site.save()

    # ── §06-01 / §06-02  the wrong phrases the reviewer listed ──
    launch = Solution.objects.filter(key="launch").first()
    if launch:
        launch.tagline_ar = "استراتيجية إدارة الأصول والاستشارات"
        launch.signs_ar = "\n".join([
            "البحث قبل على التوصية",
            "الاستراتيجية قبل على التنفيذ",
            "اتجاه واضح قبل من الفعل",
            "حيث تخلق التكامل",
            "استراتيجي وحدد",
        ])
        launch.save(update_fields=["tagline_ar", "signs_ar"])

    child = Navigation.objects.filter(parent=services).order_by("order").first()
    if child:
        child.title_fa = "رشد و بازاریابی · راه حل های دیجیتال"
        child.save(update_fields=["title_fa"])

    print("\nReviewed state restored:")
    for row in Navigation.objects.filter(parent__isnull=True).order_by("order", "id"):
        print(f"  {row.order} {row.title_en:<12} | {row.title_fa:<28} | {row.url}")
    if site:
        print(f"  footer: {site.footer_location!r}")
        print(f"  copyright: {site.copyright_text_en!r}")


if __name__ == "__main__":
    main()
