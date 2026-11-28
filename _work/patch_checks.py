"""Repair the check-suite's HTML parsing (entities, nav switcher, language-aware labels)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

P = "tests/client_review_check.py"

# 1. Decode entities so "&amp;" / "&copy;" / "&#8211;" compare with plain text.
sub(P, allow_missing=True, r'import argparse\r?\nimport json\r?\nimport os\r?\nimport re\r?\nimport sys\r?\nimport unicodedata\r?\n',
    '''import argparse
import html as html_lib
import json
import os
import re
import sys
import unicodedata
''')

sub(P, allow_missing=True, r'        body = re\.sub\(r"<\[^>\]+>", " ", body\)\r?\n        return re\.sub\(r"\\s\+", " ", body\)\r?\n',
    '''        body = re.sub(r"<[^>]+>", " ", body)
        body = html_lib.unescape(body)
        return re.sub(r"\\s+", " ", body)
''')

# 2. The language switcher is a <li href="#">; it is not a menu destination.
sub(P, allow_missing=True, r'        top = re\.findall\(r\'<li class="\(\?:has-children\)\?"\?\[^>\]\*>\s\*<a href="\(\[^"\]\+\)"\[^>\]\*>\(\.\*\?\)</a>\', block, re\.S\)\r?\n        return \[\(href, re\.sub\(r"<\[^>\]+>", "", label\)\.strip\(\)\) for href, label in top\]\r?\n',
    '''        top = re.findall(r'<li class="(?:has-children)?"?[^>]*>\\s*<a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        rows = [(href, html_lib.unescape(re.sub(r"<[^>]+>", "", label)).strip())
                for href, label in top]
        # The language switcher is a menu item too, but it is not a destination.
        return [(href, label) for href, label in rows if href != "#"]
''')

# 3. Sub-item labels also carry entities.
sub(P, allow_missing=True, r'        return re\.findall\(r\'<li><a href="\(\[^"\]\+\)"\[^>\]\*>\(\.\*\?\)</a></li>\', block\.group\(0\), re\.S\)\r?\n',
    '''        return [(href, html_lib.unescape(re.sub(r"<[^>]+>", "", label)).strip())
                for href, label in re.findall(r'<li><a href="([^"]+)"[^>]*>(.*?)</a></li>', block.group(0), re.S)]
''')

# 4. "Not Sure" only appears in English; Persian and Arabic carry their own wording.
sub(P, allow_missing=True,
    r'def c14_not_sure\(\):\r?\n    for lang in LANGS:\r?\n        text = norm\(Page\(lang, "/contact/"\)\.text\)\r?\n        count = text\.count\("Not Sure â€“ Please Recommend"\) if lang == "en" else None\r?\n        assert "Not Sure" in text, f"\{lang\}: \'Not Sure\' option missing"\r?\n    en = norm\(Page\("en", "/contact/"\)\.text\)\r?\n',
    '''def c14_not_sure():
    en = norm(Page("en", "/contact/").text)
''')

# 5. Count eyebrows only, not every occurrence of the phrase on the page.
sub(P, allow_missing=True,
    r'            # "Who We Are" must not appear twice on About\.\r?\n        about = Page\(lang, "/about/"\)\.text\r?\n        who = about\.count\("Ù…Ø§ Ú©ÛŒØ³ØªÛŒÙ…"\) if lang == "fa" else about\.count\("Who We Are"\) if lang == "en" else about\.count\("Ù…Ù† Ù†Ø­Ù†"\)\r?\n        if who > 1:\r?\n            offenders\.append\(f"\{lang\}/about/: eyebrow repeated \{who\}x"\)\r?\n',
    '''        about = Page(lang, "/about/").text
        eyebrows = re.findall(r'class="am-eyebrow"[^>]*>(.*?)</span>', Page(lang, "/about/").html, re.S)
        cleaned = [html_lib.unescape(re.sub(r"<[^>]+>", "", e)).strip() for e in eyebrows]
        dupes = {label for label in cleaned if cleaned.count(label) > 1}
        if dupes:
            offenders.append(f"{lang}/about/: eyebrow repeated {sorted(dupes)}")
''')

# 6. Social links include mailto:, which has no host segment.
sub(P, allow_missing=True, r'    return " Â· "\.join\(sorted\(\{h\.split\("/"\)\[2\] for h in links\}\)\)\r?\n',
    '''    hosts = {h.split("/")[2] for h in links if h.startswith("http")}
    return " Â· ".join(sorted(hosts))
''')

