"""Render-check the new dashboard screens."""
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

for path in ("/admin-panel/seo/", "/admin-panel/content/legal/", "/admin-panel/settings/",
             "/admin-panel/content/work/", "/admin-panel/content/industries/",
             "/admin-panel/content/leadership/"):
    resp = client.get(path)
    size = len(resp.content)
    flag = "ok " if resp.status_code == 200 else "FAIL"
    print(f"{flag} {resp.status_code} {path} ({size}b)")

# a public page still renders
for path in ("/", "/page/privacy/", "/page/terms/"):
    resp = client.get(path)
    print(f"{'ok ' if resp.status_code == 200 else 'FAIL'} {resp.status_code} {path}")

user.delete()
print("done")
