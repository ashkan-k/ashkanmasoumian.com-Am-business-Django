"""Dev-only launcher: the bundled interpreter runs with -I / safe_path, so the
project root is not on sys.path and ``python manage.py`` cannot import
``am_business``.  This wrapper puts the project root first and then delegates
to Django's standard management entry point.

Usage:  python _dev_manage.py <command> [args]
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

from django.core.management import execute_from_command_line  # noqa: E402

if __name__ == "__main__":
    execute_from_command_line([sys.argv[0]] + sys.argv[1:])
