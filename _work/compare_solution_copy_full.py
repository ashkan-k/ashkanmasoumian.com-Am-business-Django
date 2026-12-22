"""Full FA/AR solution field comparison against content.py."""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from core.content import get_copy
from core.models import Solution, LeadershipRole, Industry

mismatches = []
for order, key in enumerate(("launch", "boost", "next", "icon"), start=1):
    obj = Solution.objects.get(key=key)
    base = f"solutions.solutions.{order - 1}"
    for lang in ("en", "fa", "ar"):
        mapping = {
            f"name_{lang}": get_copy(f"{base}.name", lang, ""),
            f"tagline_{lang}": get_copy(f"{base}.tagline", lang, ""),
            f"intro_{lang}": get_copy(f"{base}.intro", lang, ""),
            f"why_{lang}": get_copy(f"{base}.why", lang, ""),
            f"without_{lang}": get_copy(f"{base}.without", lang, ""),
            f"signs_{lang}": "\n".join(get_copy(f"{base}.signals", lang) or []),
            f"approach_{lang}": " → ".join(get_copy(f"{base}.flow", lang) or []),
            f"capabilities_{lang}": "; ".join(get_copy(f"{base}.caps", lang) or []),
        }
        situation = get_copy("solutions.situations", lang) or []
        entry = situation[order - 1] if order - 1 < len(situation) else {}
        mapping[f"situation_{lang}"] = entry.get("line", "")
        mapping[f"situation_tags_{lang}"] = entry.get("detail", "")
        for field, expected in mapping.items():
            actual = getattr(obj, field) or ""
            if actual.strip() != (expected or "").strip():
                mismatches.append((key, field, expected, actual))

print("solution mismatches", len(mismatches))
for key, field, expected, actual in mismatches:
    print(f"{key}.{field}")
    print("  expected:", repr(expected)[:200])
    print("  actual  :", repr(actual)[:200])

print("leadership:")
for row in LeadershipRole.objects.all():
    print(row.pk, row.title_en, row.name_en, row.title_ar, row.name_ar)
    print(" bio_ar", (row.bio_ar or "")[:80])
print("industries", Industry.objects.count())
for row in Industry.objects.all().order_by("order"):
    print(row.order, row.name_en, "|", row.name_fa, "|", row.name_ar)
