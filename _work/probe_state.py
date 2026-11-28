"""Dump the live DB state that the client's review refers to."""
import os
import sys

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django  # noqa: E402

django.setup()

from core import models  # noqa: E402

print("== NAV ==")
for n in models.Navigation.objects.order_by("order", "id"):
    print(f"  id={n.id} order={n.order} {n.title_en!r} | {n.title_fa!r} | {n.title_ar!r} url={n.url} active={n.is_active} parent={n.parent_id}")

print("\n== SITE == count", models.SiteSettings.objects.count())
s = models.SiteSettings.objects.first()
if s:
    for f in ["site_name_en", "phone", "email", "footer_phone", "footer_location",
              "footer_location_fa", "footer_location_ar", "footer_email",
              "footer_linkedin", "footer_instagram", "footer_whatsapp",
              "copyright_text_en", "address_en"]:
        print(f"  {f} = {getattr(s, f, '<missing>')!r}")

print("\n== SOCIAL ==", models.SocialLink.objects.count())
for x in models.SocialLink.objects.all():
    print(f"  {x.platform!r} {x.url!r} icon={x.icon_class!r} active={x.is_active}")

print("\n== SOLUTIONS ==")
for x in models.Solution.objects.order_by("order", "id"):
    print(f"  order={x.order} key={x.key} name={x.name_en!r} active={x.is_active} signs_len={len(x.signs_en)}")

print("\n== LEADERSHIP ==")
for x in models.LeadershipRole.objects.order_by("order", "id"):
    print(f"  order={x.order} title={x.title_en!r} name={getattr(x,'name_en','?')!r} photo={getattr(x,'photo','?')} active={x.is_active}")

print("\n== WORK ==", models.WorkItem.objects.count())
print("== PAGES ==", models.Page.objects.count())
print("== SERVICES ==", models.Service.objects.count())
print("== FEATURES ==", models.Feature.objects.count())
print("== INDUSTRIES ==")
for x in models.Industry.objects.all():
    print("   ", x.name_en, x.is_active)
print("\n== SECTION STYLES ==")
for x in models.SectionStyle.objects.all():
    print(f"  {x.section!r} enabled={x.is_enabled} limit={x.item_limit}")
