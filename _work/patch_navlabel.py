"""Menu labels: look at the translated column, not at the English fallback."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

sub("core/views_frontend.py",
    r'        label = \(row\.get_title\(lang\) or ""\)\.strip\(\)\r?\n',
    '''        # Read the translated column itself: ``get_title`` falls back to
        # English, which would hide an untranslated Arabic row behind
        # "Contact Us" instead of repairing it (review §03-03).
        raw = getattr(row, f"title_{lang}", "") if lang in ("fa", "ar") else row.title_en
        label = (raw or "").strip()
''')
