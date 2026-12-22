"""Beat style.css's five-class dropdown selector (same specificity, later wins)."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "static", "frontend", "css", "theme.css")
src = io.open(PATH, encoding="utf-8", newline="").read()

old = """.site-nav .site-menu .has-children .dropdown,
.site-nav .site-menu .has-children .dropdown ul {"""
new = """.site-nav .site-navigation .site-menu .has-children .dropdown,
.site-nav .site-navigation .site-menu .has-children .dropdown ul {"""

old_a = """.site-nav .site-menu .has-children .dropdown li a {
    background-color: transparent;
    color: var(--am-text-muted);
}"""
new_a = """.site-nav .site-navigation .site-menu .has-children .dropdown li a {
    background-color: transparent;
    color: var(--am-text-muted);
}"""

old_h = """.site-nav .site-menu .has-children .dropdown li a:hover,
.site-nav .site-menu .has-children .dropdown li a:focus {"""
new_h = """.site-nav .site-navigation .site-menu .has-children .dropdown li a:hover,
.site-nav .site-navigation .site-menu .has-children .dropdown li a:focus {"""

for old_text, new_text in ((old, new), (old_a, new_a), (old_h, new_h)):
    assert old_text in src, old_text[:50]
    src = src.replace(old_text, new_text)

io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("specificity raised")
