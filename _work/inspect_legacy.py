import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from core.models import *

print("=== NAV ===")
for n in NavigationItem.objects.all().order_by("order"):
    print(n.id, "|", n.title_en, "|", n.title_fa, "|", n.title_ar, "|", n.url, "| parent", n.parent_id, "| ord", n.order, "| active", n.is_active)

print("=== PAGES ===")
for p in Page.objects.all():
    print(p.id, p.slug, "|", p.title_en)

print("=== SITE SETTINGS ===")
s = SiteSettings.objects.first()
if s:
    for f in s._meta.fields:
        v = getattr(s, f.name)
        print(" ", f.name, "=", repr(v)[:120])

print("=== SOCIAL ===")
for x in SocialLink.objects.all():
    print(x.id, x.platform, x.url, x.icon_class, x.order, x.is_active)
