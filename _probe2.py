import os, sys, django
sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE","am_business.settings")
django.setup()
from core.models import Navigation, SiteSettings, Solution, Industry, LeadershipRole
print("== NAV ==")
for n in Navigation.objects.all().order_by("order","id"):
    print(n.id, repr(n.title_en), "|", n.title_fa, "|", n.title_ar, "| url=", n.url, "| parent=", n.parent_id, "| active=", n.is_active, "| order=", n.order)
print("== SITE ==", SiteSettings.objects.count())
print("== SOLUTIONS ==")
for s in Solution.objects.all():
    print(s.id, s.key, s.name_en, "|", s.name_fa, "|", s.name_ar)
print("== LEADERSHIP ==")
for l in LeadershipRole.objects.all():
    print(l.id, l.title_en if hasattr(l,'title_en') else '', getattr(l,'is_active',None))
