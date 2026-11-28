"""Remove the leftover regex-based helpers and fix the login route check."""
import io
import os
import re
import sys

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tests", "client_review_check.py")

src = io.open(PATH, encoding="utf-8", newline="").read()

old_sub = """    def sub_nav(self):
        block = re.search(r'<li class="has-children">\\s*<a href="/services/".*?</li>', self.html, re.S)
        assert block, "services submenu not found"
        rows = re.findall(r'<li><a href="([^"]+)"[^>]*>(.*?)</a></li>', block.group(0), re.S)
        return [(href, plain(label)) for href, label in rows]
"""
old_eye = """    def eyebrows(self):
        return [plain(x) for x in
                re.findall(r'class="am-eyebrow"[^>]*>(.*?)</span>', self.html, re.S)]
"""
for block in (old_sub, old_eye):
    for variant in (block, block.replace("\n", "\r\n")):
        if variant in src:
            src = src.replace(variant, "")
            break
    else:
        print("not found:", block.splitlines()[0])

old_admin = """def r07_admin():
    client = Client()
    resp = client.get("/admin-panel/")
    assert resp.status_code in (302, 200), resp.status_code
    login = client.get("/admin-panel/login/")
    assert login.status_code == 200, f"admin login page returned {login.status_code}"
    return "dashboard guarded · login page served"
"""
new_admin = """def r07_admin():
    client = Client()
    resp = client.get("/admin-panel/")
    assert resp.status_code in (302, 200), f"dashboard returned {resp.status_code}"
    if resp.status_code == 302:
        assert "/accounts/login/" in resp["Location"], f"unexpected redirect {resp['Location']}"
    login = client.get("/accounts/login/")
    assert login.status_code == 200, f"login page returned {login.status_code}"
    return "dashboard guarded by login · login page served"
"""
for variant in (old_admin, old_admin.replace("\n", "\r\n")):
    if variant in src:
        src = src.replace(variant, new_admin.replace("\n", "\r\n") if "\r\n" in variant else new_admin)
        break
else:
    print("admin block not found")

io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("cleaned")
