"""Second pass of template corrections (about + contact)."""
import re
import sys

ROOT = "templates/frontend/"


def read(path):
    with open(ROOT + path, encoding="utf-8", newline="") as fh:
        return fh.read().replace("\r\n", "\n")


def write(path, data):
    with open(ROOT + path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(data)


def patch(path, pairs):
    data = read(path)
    for old, new in pairs:
        count = data.count(old)
        if count != 1:
            print(f"FAIL {path}: {count} matches for -> {old[:90]!r}")
            sys.exit(1)
        data = data.replace(old, new)
    write(path, data)
    print(f"OK   {path}: {len(pairs)} edits")


patch("about.html", [
    # 5.7 — the second column repeated the "Who We Are" eyebrow.
    (
        '<p class="am-lead">{% txt "about.hero_p2" %}</p>\n'
        "            </div>\n"
        '            <div class="am-split__body">\n'
        '                <span class="am-eyebrow">{% txt "about.who_title" %}</span>',
        '<p class="am-lead">{% txt "about.hero_p2" %}</p>\n'
        "            </div>\n"
        '            <div class="am-split__body">\n'
        '                <span class="am-eyebrow">{% txt "about.model_eyebrow" %}</span>',
    ),
])

# 3.4 — internal reminder printed as a public tag (Unicode-safe replacement).
REPL = (
    '{% tr "One accountable leadership team" '
    '"یک تیم رهبری پاسخ\u200cگو" "فريق قيادة واحد مسؤول" %}'
)
data = read("about.html")
data, n = re.subn(r'\{% tr "Roles, not named individuals"[^%]*%\}', lambda m: REPL, data)
if n != 1:
    print(f"FAIL regex about.html: {n}")
    sys.exit(1)
write("about.html", data)
print("OK   about.html: regex edit")

patch("contact.html", [
    # 5.3 — the dropdown options were printed again underneath.
    (
        '                    {% include "frontend/partials/_field.html" with field=build_form.engagement %}\n'
        '                    <p class="am-scope__text" style="font-size:12px;">{% txt "contact.build_step1" %}</p>',
        '                    {% include "frontend/partials/_field.html" with field=build_form.engagement %}',
    ),
])
