"""Skip captioning non-HTML documents (XML sitemap)."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness.py")
src = io.open(PATH, encoding="utf-8", newline="").read()

old = "  if (!document.body) return;"
new = '  if (!document.body || document.contentType.indexOf("html") === -1) return;'
assert old in src
src = src.replace(old, new)
io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("caption skips non-html documents")
