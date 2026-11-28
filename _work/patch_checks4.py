"""Fix EXPECTED_MENU and restore the lxml eyebrows helper."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tests", "client_review_check.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in src else "\n"

old_menu = 'EXPECTED_MENU = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact"]'
new_menu = 'EXPECTED_MENU = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/"]'
assert old_menu in src, "menu constant not found"
src = src.replace(old_menu, new_menu)

anchor = '    def claims(self, needle):'
if "def eyebrows(self):" not in src:
    method = nl.join([
        "    def eyebrows(self):",
        '        """Every eyebrow label on the page, in document order."""',
        "        return [plain(node) for node in",
        "                self._tree().xpath(\"//*[contains(@class,'am-eyebrow')]\")]",
        "",
    ])
    assert anchor in src
    src = src.replace(anchor, method + anchor, 1)

io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("patched check suite")
