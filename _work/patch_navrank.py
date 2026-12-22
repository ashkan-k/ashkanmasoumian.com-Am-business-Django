"""Pick the most complete row when two menu rows share one destination."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "core", "views_frontend.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in src else "\n"

old = nl.join([
    '    rows, seen = [], set()',
    '    for row in Navigation.objects.filter(is_active=True, parent=parent).order_by("order", "id"):',
    '        key = _norm_url(row.url)',
    '        if key in seen:',
    '            continue',
    '        seen.add(key)',
])

new = nl.join([
    '    # Two rows can point at one destination.  Keep the most complete one:',
    '    # the row that owns children first (a legacy "Services" row without',
    '    # them must not hide the submenu), then the row whose label matches the',
    '    # approved menu, then the oldest row.',
    '    def rank(row):',
    '        has_children = Navigation.objects.filter(parent=row).exists()',
    '        spec = canon.get(_norm_url(row.url)) or {}',
    '        return (not has_children, row.title_en != spec.get("en", ""), row.order, row.id)',
    '',
    '    candidates = sorted(',
    '        Navigation.objects.filter(is_active=True, parent=parent).order_by("order", "id"),',
    '        key=rank,',
    '    )',
    '',
    '    rows, seen = [], set()',
    '    for row in candidates:',
    '        key = _norm_url(row.url)',
    '        if key in seen:',
    '            continue',
    '        seen.add(key)',
])

assert old in src, "menu loop not found"
src = src.replace(old, new)
io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("ranked menu rows")
