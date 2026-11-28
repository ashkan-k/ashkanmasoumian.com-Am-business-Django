import os, sys
sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
import django
django.setup()
from core import models

for s in models.Solution.objects.order_by("order"):
    print("---", s.key, "|", s.name_fa, "|", s.tagline_fa[:60])
    print("   signs_fa:", (s.signs_fa or "").splitlines()[:3])
    print("   situation_tags_fa:", s.situation_tags_fa)
    print("   situation_fa:", (s.situation_fa or "")[:100])
    print("   capabilities_fa:", (s.capabilities_fa or "")[:120])
print("== INDUSTRIES ==")
for i in models.Industry.objects.all():
    print(" ", i.name_en, "|", i.name_fa, "|", i.name_ar, "|", (i.description_fa or "")[:80])
print("== LEADERSHIP ==")
for r in models.LeadershipRole.objects.order_by("order"):
    print(" ", r.title_en, "|", r.title_fa, "|", r.title_ar, "|", (r.responsibilities_fa or "")[:100])
