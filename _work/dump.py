import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from core.models import *

print("=== NAV ===")
for n in Navigation.objects.all().order_by("order"):
    print(f"#{n.id} parent={n.parent_id} ord={n.order} active={n.is_active} url={n.url!r}")
    print(f"    EN={n.title_en!r}")
    print(f"    FA={n.title_fa!r}")
    print(f"    AR={n.title_ar!r}")

print("\n=== SERVICES ===")
for s in Service.objects.all().order_by("order"):
    print(f"#{s.id} slug={s.slug!r} url={s.url!r} ord={s.order} active={s.is_active}")
    print(f"    EN={s.title_en!r}")
    print(f"    FA={s.title_fa!r}")
    print(f"    AR={s.title_ar!r}")

print("\n=== SOLUTIONS ===")
for s in Solution.objects.all().order_by("order"):
    print(f"#{s.id} key={s.key} ord={s.order} active={s.is_active} EN={s.name_en!r} FA={s.name_fa!r} AR={s.name_ar!r}")

print("\n=== PAGES ===")
for p in Page.objects.all():
    print(f"#{p.id} slug={p.slug!r} active={p.is_active} menu={p.show_in_menu} EN={p.title_en!r}")

print("\n=== TEAM ===")
for t in TeamMember.objects.all().order_by("order"):
    print(f"#{t.id} active={t.is_active} name={t.name!r} EN={t.position_en!r}")
