import io
import re

t = io.open("templates/admin_panel/pages.html", encoding="utf-8").read()
print("textarea:", sorted(set(re.findall(r'textarea name="([a-z_]+)"', t))))
print("inputs:", sorted(set(re.findall(r'input [^>]*name="([a-z_]+)"', t))))
