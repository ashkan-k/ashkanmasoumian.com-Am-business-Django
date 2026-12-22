"""Stage 4 — prove the live site is healthy and carries the fixes."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"

PROBE = (
    "from core.models import Navigation, SiteSettings, LegalSection, PageSEO, LeadershipRole\n"
    "print('nav', Navigation.objects.filter(parent=None).count(), "
    "'sub', Navigation.objects.filter(parent__isnull=False).count())\n"
    "s = SiteSettings.objects.first()\n"
    "print('footer', repr(s.footer_location), '| copyright', repr(s.copyright_text_en))\n"
    "print('legal', LegalSection.objects.count(), '| seo', PageSEO.objects.count())\n"
    "r = LeadershipRole.objects.filter(title_en__icontains='CEO').first()\n"
    "print('ceo', repr(r.name_en) if r else None)\n"
    "print('nav items', list(Navigation.objects.filter(parent=None).order_by('order')"
    ".values_list('title_en', flat=True)))\n"
)

COMMANDS = [
    ("apache vhost", "curl -sS -o /dev/null -w 'http-vhost:%{http_code}\\n' "
                     "-H 'Host: am-business-demo.ashkanmasoumian.com' http://127.0.0.1/"),
    ("public https", "curl -sS -o /dev/null -w 'https:%{http_code}\\n' https://am-business-demo.ashkanmasoumian.com/"),
    ("data", f"cd {APP} && {PY} manage.py shell -c \"{PROBE}\""),
    ("menu html", "curl -sS -H 'Host: am-business-demo.ashkanmasoumian.com' http://127.0.0.1/ "
                  "| grep -o 'id=\"amMainNav\"' | head -1"),
    ("title", "curl -sS -H 'Host: am-business-demo.ashkanmasoumian.com' http://127.0.0.1/ "
              "| grep -o '<title>[^<]*</title>'"),
    ("sitemap", "curl -sS -H 'Host: am-business-demo.ashkanmasoumian.com' http://127.0.0.1/sitemap.xml | head -6"),
]

with connect() as client:
    for label, command in COMMANDS:
        print(f"\n===== {label} =====")
        code, out, err = run(client, command)
        if err.strip():
            print("stderr:", err[:300])
