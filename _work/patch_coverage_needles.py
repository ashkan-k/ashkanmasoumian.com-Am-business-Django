"""The alt field already exists on Industry as ``alt_*``."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tests", "admin_coverage_check.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
pairs = [
    ('("industry image alt text", "/admin-panel/content/industries/", \'name="image_alt_en"\'),',
     '("industry image alt text", "/admin-panel/content/industries/", \'name="alt_en"\'),'),
    ('("CMS pages", "/admin-panel/pages/", \'name="body_en"\'),',
     '("CMS pages", "/admin-panel/pages/", \'name="content_en"\'),'),
]
for old, new in pairs:
    assert src.count(old) == 1, old[:60]
    src = src.replace(old, new)
io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("coverage needles fixed")
