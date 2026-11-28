"""Compare Persian menu labels without zero-width non-joiners."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tests", "client_review_check.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in src else "\n"

old = nl.join([
    '    fa_labels = [label for _, label in Page("fa").nav_items()]',
    '    assert fa_labels.count("\u0646\u0645\u0648\u0646\u0647\u200c\u06a9\u0627\u0631\u0647\u0627") == 1, f"Persian menu duplicates Work: {fa_labels}"',
    '    assert "\u06a9\u0627\u0631\u0647\u0627" not in fa_labels, f"Persian menu still carries a separate \u00ab\u06a9\u0627\u0631\u0647\u0627\u00bb item: {fa_labels}"',
])

new = nl.join([
    '    # Compare without zero-width non-joiners: the approved label uses them.',
    '    zwnj = "\\u200c"',
    '    fa_labels = [label.replace(zwnj, "") for _, label in Page("fa").nav_items()]',
    '    assert fa_labels.count("\u0646\u0645\u0648\u0646\u0647\u06a9\u0627\u0631\u0647\u0627") == 1, f"Persian menu duplicates Work: {fa_labels}"',
    '    assert "\u06a9\u0627\u0631\u0647\u0627" not in fa_labels, f"Persian menu still carries a separate item: {fa_labels}"',
])

if old in src:
    src = src.replace(old, new)
    io.open(PATH, "w", encoding="utf-8", newline="").write(src)
    print("patched")
else:
    print("NOT FOUND")
    print(repr(src[src.find("fa_labels") - 60:src.find("fa_labels") + 400]))
