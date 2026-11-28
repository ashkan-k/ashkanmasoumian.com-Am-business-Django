"""Launcher that restores the project on sys.path (the bundled Python runs with
safe_path enabled, so `python manage.py` cannot import `am_business`).

Usage:  python _work/dj.py runserver 8765 --noreload
"""
import os
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

from django.core.management import execute_from_command_line  # noqa: E402

if __name__ == "__main__":
    execute_from_command_line(["manage.py"] + sys.argv[1:])
