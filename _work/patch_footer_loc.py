"""Footer location: pick_lang looks for footer_location_en, which does not exist."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, old, new):
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8", newline="").read()
    crlf = "\r\n" in src
    if crlf:
        old = old.replace("\n", "\r\n")
        new = new.replace("\n", "\r\n")
    assert old in src, (path, old[:60])
    io.open(full, "w", encoding="utf-8", newline="").write(src.replace(old, new))
    print("patched", path)


# ── model ────────────────────────────────────────────────────────────────
patch("core/models.py", '''    def get_footer_location(self, lang='en'):
        """City-level location for the footer, localized when available."""
        return (
            pick_lang(self, "footer_location", lang)
            or self.footer_location
        )''', '''    def get_footer_location(self, lang='en'):
        """City-level location for the footer, localized when available.

        The English column is ``footer_location`` (no suffix), so it cannot go
        through :func:`pick_lang`, which would look for ``footer_location_en``
        and return an empty string — the reason the footer showed no location
        at all after the review.
        """
        lang = (lang or "en").split("-")[0]
        if lang == "en":
            return self.footer_location or ""
        return (
            getattr(self, f"footer_location_{lang}", "")
            or self.footer_location
            or ""
        )''')

# ── context ──────────────────────────────────────────────────────────────
patch("core/views_frontend.py", '''        "footer_socials": _footer_socials(site, social_links),''',
      '''        "footer_socials": _footer_socials(site, social_links),
        "footer_location": site.get_footer_location(lang) if site else "",''')

# ── template ─────────────────────────────────────────────────────────────
patch("templates/frontend/base.html", '''                        {% site_field "footer_location" as footer_location %}
                        {% if footer_location %}''',
      '''                        {% if footer_location %}''')
