"""Find double-encoded (mojibake) text in templates."""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pat = re.compile("[\u00d8\u00d9\u00db][\u00a0-\u00bf\u0080-\u009f]")
hits = []
for base, _dirs, files in os.walk(os.path.join(ROOT, "templates")):
    for name in files:
        if not name.endswith(".html"):
            continue
        path = os.path.join(base, name)
        text = io.open(path, encoding="utf-8", errors="replace").read()
        count = len(pat.findall(text))
        if count:
            hits.append((os.path.relpath(path, ROOT), count))

for path, count in sorted(hits, key=lambda x: -x[1]):
    print(f"{count:5d}  {path}")
print("files:", len(hits))
