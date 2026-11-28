"""Spot-check the dashboard pages the QA checklists link to."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django  # noqa: E402

django.setup()

from django.contrib.auth import get_user_model  # noqa: E402
from django.test import Client  # noqa: E402

USER = get_user_model()
user, _ = USER.objects.get_or_create(username="qa_spotcheck", defaults={"is_staff": True, "is_superuser": True})
user.set_password("spotcheck-2026")
user.is_staff = user.is_superuser = True
user.save()

client = Client()
assert client.login(username="qa_spotcheck", password="spotcheck-2026"), "login failed"

for path in ("/admin-panel/", "/admin-panel/navigation/", "/admin-panel/inquiries/",
             "/admin-panel/settings/", "/admin-panel/content/leadership/",
             "/accounts/login/"):
    resp = client.get(path)
    print(f"{resp.status_code}  {path}")

user.delete()
print("temp user removed")
