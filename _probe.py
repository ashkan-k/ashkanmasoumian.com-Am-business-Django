import os, sys, django
sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE","am_business.settings")
django.setup()
from core import models
for name in dir(models):
    obj = getattr(models, name)
    if hasattr(obj, "objects") and hasattr(obj, "_meta"):
        print(f"{name:32s} {obj.objects.count()}")
