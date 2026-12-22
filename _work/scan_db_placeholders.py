"""Scan translatable DB text for leftover placeholders and draft markers."""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from django.apps import apps

NEEDLES = (
    "هذه الصفحة قيد الترجمة", "قيد الترجمة", "در حال ترجمه",
    "ddddddd", "TODO", "FIXME", "Lorem ipsum", "TBD",
    "coming soon", "مدیران فرضی", "Verified Company",
)
hits = []
for model in apps.get_app_config("core").get_models():
    fields = [f for f in model._meta.fields if f.get_internal_type() in ("CharField", "TextField")]
    if not fields:
        continue
    for obj in model.objects.all():
        for field in fields:
            value = getattr(obj, field.name) or ""
            if not isinstance(value, str):
                continue
            for needle in NEEDLES:
                if needle.lower() in value.lower():
                    hits.append((model.__name__, obj.pk, field.name, needle, value[:120]))
print("hits", len(hits))
for row in hits:
    print(row)
