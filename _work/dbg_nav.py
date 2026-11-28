import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
import django

django.setup()

sys.path.insert(0, os.path.join(ROOT, "tests"))
from client_review_check import Page, EXPECTED_MENU  # noqa: E402

p = Page("en")
items = p.nav_items()
print([repr(h) for h, _ in items])
print([repr(h) for h in EXPECTED_MENU])
print("equal:", [h for h, _ in items] == EXPECTED_MENU)
print("types:", [type(h) for h, _ in items])
print("labels:", [l for _, l in items])
