"""The SEO view shadowed the context processor's ``languages`` list."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "core", "views.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
old = '        "page_title": "Page SEO",\r\n        "languages": SEO_LANGS,\r\n    })'
new = '        "page_title": "Page SEO",\r\n        "seo_languages": SEO_LANGS,\r\n    })'
assert old in src, "block not found"
io.open(PATH, "w", encoding="utf-8", newline="").write(src.replace(old, new))
print("fixed languages key collision")
