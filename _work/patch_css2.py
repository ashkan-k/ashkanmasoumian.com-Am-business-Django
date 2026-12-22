"""Extra: the Services dropdown inherited the light theme's white panel."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "static", "frontend", "css", "theme.css")

BLOCK = """
/* The Services dropdown still carried the light theme's white panel from
   style.css, which has a more specific selector.  A dark surface keeps the
   menu readable and consistent with the rest of the navigation. */
.site-nav .site-menu .has-children .dropdown,
.site-nav .site-menu .has-children .dropdown ul {
    background-color: var(--am-charcoal-2);
    border-color: var(--am-line);
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45);
}

.site-nav .site-menu .has-children .dropdown li a {
    background-color: transparent;
    color: var(--am-text-muted);
}

.site-nav .site-menu .has-children .dropdown li a:hover,
.site-nav .site-menu .has-children .dropdown li a:focus {
    background-color: rgba(226, 168, 62, 0.09);
    color: var(--am-gold);
}
"""

src = io.open(PATH, encoding="utf-8", newline="").read()
marker = "keep the menu readable"
if marker in src:
    print("already applied")
else:
    io.open(PATH, "a", encoding="utf-8", newline="").write(BLOCK)
    print("dropdown styling appended")
