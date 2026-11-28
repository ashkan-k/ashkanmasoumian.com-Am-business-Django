"""Industry tiles: give the editor an alt-text field (accessibility + SEO)."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, pairs):
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8", newline="").read()
    crlf = "\r\n" in src
    if crlf:
        src = src.replace("\r\n", "\n")
    for old, new in pairs:
        assert src.count(old) == 1, (path, src.count(old), old[:60])
        src = src.replace(old, new)
    if crlf:
        src = src.replace("\n", "\r\n")
    io.open(full, "w", encoding="utf-8", newline="").write(src)
    print("patched", path)


patch("core/models.py", [
    ('''    image = models.ImageField(upload_to="industries/", blank=True, null=True, verbose_name="Image")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")''',
     '''    image = models.ImageField(upload_to="industries/", blank=True, null=True, verbose_name="Image")
    image_alt_en = models.CharField(max_length=200, blank=True, default="", verbose_name="Image Alt Text (EN)")
    image_alt_fa = models.CharField(max_length=200, blank=True, default="", verbose_name="Image Alt Text (FA)")
    image_alt_ar = models.CharField(max_length=200, blank=True, default="", verbose_name="Image Alt Text (AR)")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")'''),
    ('''class Industry(TimestampedModel):
    """A sector AM Business works in."""''',
     '''class Industry(TimestampedModel):
    """A sector AM Business works in.

    ``image_alt_*`` exists so the tile image can carry a real description for
    screen readers and search engines instead of repeating the sector name.
    """'''),
])

# a getter the templates can use
full = os.path.join(ROOT, "core", "models.py")
src = io.open(full, encoding="utf-8", newline="").read()
marker = '''    def get_name(self, lang="en"):
        return pick_lang(self, "name", lang)'''
if src.count(marker) >= 1:
    # only the Industry implementation sits right before its own description getter
    industry_block = src[src.find("class Industry"):src.find("class LeadershipRole")]
    assert "def get_alt" not in industry_block
    old = '''    def get_description(self, lang="en"):
        return pick_lang(self, "description", lang)'''
    assert industry_block.count(old) == 1
    new = '''    def get_image_alt(self, lang="en"):
        """Alt text of the tile image, falling back to the sector name."""
        return pick_lang(self, "image_alt", lang) or pick_lang(self, "name", lang)

    def get_description(self, lang="en"):
        return pick_lang(self, "description", lang)'''
    start = src.find("class Industry")
    end = src.find("class LeadershipRole")
    block = src[start:end].replace(old, new)
    src = src[:start] + block + src[end:]
    io.open(full, "w", encoding="utf-8", newline="").write(src)
    print("added Industry.get_image_alt")
else:
    raise SystemExit("get_name pattern not found")

# the About page reads the new field
patch("templates/frontend/about.html", [
    ('{% tget industry "alt" as industry_alt %}', '{% tget industry "image_alt" as industry_alt %}'),
])

# fix the coverage check's CMS needle
patch("tests/admin_coverage_check.py", [
    ('    ("CMS pages", "/admin-panel/pages/", \'name="body_en"\'),',
     '    ("CMS pages", "/admin-panel/pages/", \'name="content_en"\'),'),
])
