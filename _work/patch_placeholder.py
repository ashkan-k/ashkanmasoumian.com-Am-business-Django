"""§05-09: an empty media panel rendered as a large dark block on a phone."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── 1. mark the panels that hold no image ────────────────────────────────
for rel in ("templates/frontend/index.html", "templates/frontend/about.html"):
    path = os.path.join(ROOT, rel)
    src = io.open(path, encoding="utf-8", newline="").read()
    before = src
    src = src.replace('<div class="am-split__media">\n                <div class="am-split__media--placeholder">',
                      '<div class="am-split__media am-split__media--empty">\n                <div class="am-split__media--placeholder">')
    src = src.replace('<div class="am-split__media">\r\n                <div class="am-split__media--placeholder">',
                      '<div class="am-split__media am-split__media--empty">\r\n                <div class="am-split__media--placeholder">')
    if src != before:
        io.open(path, "w", encoding="utf-8", newline="").write(src)
        print("marked", rel)
    else:
        print("no change", rel)

# ── 2. give the brand new class something sane ───────────────────────────
CSS = os.path.join(ROOT, "static", "frontend", "css", "theme.css")
css = io.open(CSS, encoding="utf-8", newline="").read()
BLOCK = """
/* A media panel that holds no photograph is a decorative block only.  On a
   phone it read as a large empty area between the hero and the next section
   (review §05-09), so it is dropped below the tablet breakpoint. */
@media (max-width: 991.98px) {
    .am-split__media--empty {
        display: none;
    }
}
"""
if "am-split__media--empty" not in css:
    io.open(CSS, "a", encoding="utf-8", newline="").write(BLOCK)
    print("css appended")
else:
    print("css already present")
