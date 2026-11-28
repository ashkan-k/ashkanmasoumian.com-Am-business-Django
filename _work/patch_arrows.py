"""Double arrows: .am-textlink::after already draws one."""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for rel in ("templates/frontend/contact.html", "templates/frontend/page.html",
            "templates/frontend/services.html", "templates/frontend/solutions.html",
            "templates/frontend/index.html", "templates/frontend/about.html",
            "templates/frontend/work.html"):
    path = os.path.join(ROOT, rel)
    src = io.open(path, encoding="utf-8", newline="").read()
    new = re.sub(r'(class="am-textlink"[^>]*>)(.*?)\s*&rarr;(\s*</a>)', r"\1\2\3", src, flags=re.S)
    if new != src:
        io.open(path, "w", encoding="utf-8", newline="").write(new)
        print("cleaned", rel, src.count("&rarr;") - new.count("&rarr;"))
    else:
        print("unchanged", rel)
