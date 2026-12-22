"""Compare DB solution translations against content.py approved copy."""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from core.content import get_copy
from core.models import Solution

FIELDS = ("name", "tagline", "intro", "why", "without")
mismatches = []
for order, key in enumerate(("launch", "boost", "next", "icon"), start=1):
    obj = Solution.objects.get(key=key)
    base = f"solutions.solutions.{order - 1}"
    for lang in ("en", "fa", "ar"):
        for field in FIELDS:
            expected = get_copy(f"{base}.{field}", lang, "")
            actual = getattr(obj, f"{field}_{lang}")
            if (actual or "").strip() != (expected or "").strip():
                mismatches.append((key, field, lang, expected, actual))
    for lang in ("en", "fa", "ar"):
        signs = "\n".join(get_copy(f"{base}.signals", lang) or [])
        actual = getattr(obj, f"signs_{lang}")
        if (actual or "").strip() != signs.strip():
            mismatches.append((key, "signs", lang, signs[:80], (actual or "")[:80]))

print("mismatches", len(mismatches))
for row in mismatches:
    key, field, lang, expected, actual = row
    print(f"{key}.{field}_{lang}")
    print("  expected:", repr(expected)[:180])
    print("  actual  :", repr(actual)[:180])
