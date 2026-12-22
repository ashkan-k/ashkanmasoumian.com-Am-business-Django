"""One-off: rewrite the nav block in seed_data.py (file is CRLF)."""
import io

path = "core/management/commands/seed_data.py"
with io.open(path, "r", encoding="utf-8", newline="") as fh:
    src = fh.read()

old = "\r\n".join([
    "        # ── Navigation ──",
    "        for order, (title_en, title_fa, title_ar, url) in enumerate([",
    '            ("Home", "خانه", "الرئيسية", "/"),',
    '            ("Services", "خدمات", "الخدمات", "/services/"),',
    '            ("About", "درباره ما", "من نحن", "/about/"),',
    '            ("Contact Us", "تماس با ما", "اتصل بنا", "/contact/"),',
    "        ]):",
    "            _obj, _created, filled = upsert(",
    "                Navigation,",
    '                {"title_en": title_en, "url": url},',
    '                {"title_fa": title_fa, "title_ar": title_ar, "is_active": True, "order": order},',
    "            )",
    "            backfilled += len(filled)",
    '        self.stdout.write("  Navigation: created")',
])

new = "\r\n".join([
    "        # ── Navigation ──",
    "        # The canonical six-item menu lives in ``core.repairs`` so this command",
    "        # and ``seed_handoff`` can never disagree again (review §03-01: the two",
    "        # commands used to create overlapping rows, which put \"About\" in the",
    "        # middle of the menu and \"Work\" on it twice).",
    "        from core.repairs import normalize_navigation",
    "",
    "        normalize_navigation()",
    '        self.stdout.write("  Navigation: created")',
])

assert src.count(old) == 1, src.count(old)
src = src.replace(old, new)
with io.open(path, "w", encoding="utf-8", newline="") as fh:
    fh.write(src)
print("patched seed_data nav")
