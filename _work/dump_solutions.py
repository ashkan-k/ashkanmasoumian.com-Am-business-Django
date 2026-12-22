"""Dump solution FA/AR fields for completeness review."""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from core.models import Solution

FIELDS = [
    "name_en", "name_fa", "name_ar",
    "tagline_en", "tagline_fa", "tagline_ar",
    "intro_en", "intro_fa", "intro_ar",
    "situation_en", "situation_fa", "situation_ar",
]
for s in Solution.objects.all().order_by("order", "id"):
    print("=" * 70)
    print(s.key, "active=", s.is_active)
    for f in FIELDS:
        print(f"  {f}: {getattr(s, f)!r}")
