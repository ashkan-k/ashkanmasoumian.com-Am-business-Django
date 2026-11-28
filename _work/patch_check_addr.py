"""Scope the address check to the footer contact block."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tests", "client_review_check.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in src else "\n"

old = nl.join([
    '    for lang in LANGS:',
    '        home = norm(Page(lang, "/").text)',
    '        contact = norm(Page(lang, "/contact/").text)',
    '        assert "Murtafaat" not in home and "Al Seeb" not in home, f"{lang}: street address still in the footer"',
    '        assert norm(canonical[lang]) in home, f"{lang}: footer location is not {canonical[lang]!r}"',
    '        assert norm(canonical[lang]) in contact, f"{lang}: contact location is not {canonical[lang]!r}"',
])

new = nl.join([
    '    for lang in LANGS:',
    '        page = Page(lang, "/")',
    '        footer = page._tree().xpath("//*[contains(@class,\'am-footer-contact\')]")',
    '        assert footer, f"{lang}: the footer contact block is missing"',
    '        footer_text = plain(footer[0].text_content())',
    '        assert "Murtafaat" not in footer_text and "Al Seeb" not in footer_text, \\',
    '            f"{lang}: the street address is still in the footer"',
    '        assert norm(canonical[lang]) in norm(footer_text), \\',
    '            f"{lang}: the footer shows {footer_text!r} instead of {canonical[lang]!r}"',
    '        contact = norm(Page(lang, "/contact/").text)',
    '        assert norm(canonical[lang]) in contact, f"{lang}: the contact page location is not {canonical[lang]!r}"',
])

assert old in src, "address loop not found"
io.open(PATH, "w", encoding="utf-8", newline="").write(src.replace(old, new))
print("address check scoped to the footer")
