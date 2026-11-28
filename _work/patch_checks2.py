"""Tests: parse the menu with lxml and use the real login route."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

P = "tests/client_review_check.py"

# ── lxml for structured parsing (nested <ul> defeats a regex) ─────────────
sub(P, r'import unicodedata\r?\n',
    '''import unicodedata

import lxml.html
''')

sub(P,
    r'    def nav_items\(self\):\r?\n.*?        return \[\(href, label\) for href, label in rows if href != "#"\]\r?\n',
    '''    def _tree(self):
        return lxml.html.fromstring(self.html)

    def nav_items(self):
        """Top-level menu destinations, in document order."""
        tree = self._tree()
        out = []
        for li in tree.xpath("//ul[@id='amMainNav']/li"):
            classes = li.get("class") or ""
            if "am-lang-switch" in classes:
                continue
            links = li.xpath("./a[1]")
            if not links:
                continue
            out.append((links[0].get("href"), plain(links[0].text_content())))
        return out

    def sub_nav(self):
        """Destinations of the Services dropdown."""
        tree = self._tree()
        anchors = tree.xpath("//ul[@id='amMainNav']/li[a[1][@href='/services/']]/ul/li/a")
        return [(a.get("href"), plain(a.text_content())) for a in anchors]
''')

sub(P, r'    def sub_nav\(self\):\r?\n        block = re\.search\(r\'<li class="has-children">\\s\*<a href="/services/".\*?</li>\', self\.html, re\.S\)\r?\n        assert block, "services submenu not found"\r?\n        rows = re\.findall\(r\'<li><a href="\(\[^"\]\+\)"\[^>\]\*>\(\.\*\?\)</a></li>\', block\.group\(0\), re\.S\)\r?\n        return \[\(href, plain\(label\)\) for href, label in rows\]\r?\n',
    '')

sub(P, r'    def eyebrows\(self\):\r?\n        return \[plain\(x\) for x in\r?\n                re\.findall\(r\'class="am-eyebrow"\[^>\]\*>\(\.\*\?\)</span>\', self\.html, re\.S\)\]\r?\n',
    '''    def eyebrows(self):
        return [plain(x) for x in
                self._tree().xpath("//*[contains(@class,'am-eyebrow')]/text()")]
''')

# ── the dashboard login lives at /accounts/login/ ────────────────────────
sub(P, r'def r07_admin\(\):\r?\n    client = Client\(\)\r?\n    resp = client\.get\("/admin-panel/"\)\r?\n    assert resp\.status_code in \(302, 200\), resp\.status_code\r?\n    login = client\.get\("/admin-panel/login/"\)\r?\n    assert login\.status_code == 200, f"admin login page returned \{login\.status_code\}"\r?\n    return "dashboard guarded · login page served"\r?\n',
    '''def r07_admin():
    client = Client()
    resp = client.get("/admin-panel/")
    assert resp.status_code in (302, 200), f"dashboard returned {resp.status_code}"
    if resp.status_code == 302:
        assert "/accounts/login/" in resp["Location"], f"unexpected redirect {resp['Location']}"
    login = client.get("/accounts/login/")
    assert login.status_code == 200, f"login page returned {login.status_code}"
    return "dashboard guarded by login · login page served"
''')
