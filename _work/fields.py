import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
import core.models as m

for name in dir(m):
    obj = getattr(m, name)
    if isinstance(obj, type) and hasattr(obj, "_meta") and not obj._meta.abstract:
        fields = [f.name for f in obj._meta.fields]
        print(f"{name}: {', '.join(fields)}")
