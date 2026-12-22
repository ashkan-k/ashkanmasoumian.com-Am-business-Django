"""Order the menu by the approved sequence, then by the editor's order."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "core", "views_frontend.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in src else "\n"

old = nl.join([
    '        row.menu_label = label',
    '        rows.append(row)',
    '    return rows',
])
new = nl.join([
    '        row.menu_label = label',
    '        # A canonical destination always takes its approved position, so a',
    '        # leftover row with order=0 cannot push "Home" into the middle.',
    '        row.menu_order = (canon.get(key) or {}).get("order", row.order)',
    '        rows.append(row)',
    '    rows.sort(key=lambda row: (row.menu_order, row.order, row.id))',
    '    return rows',
])

assert old in src
io.open(PATH, "w", encoding="utf-8", newline="").write(src.replace(old, new))
print("menu ordered")
