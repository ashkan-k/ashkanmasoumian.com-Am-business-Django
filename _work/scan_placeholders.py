"""Scan local public pages for leftover placeholders and draft markers."""
import urllib.request

BASE = "http://127.0.0.1:8000"
PATHS = ["/", "/?lang=fa", "/?lang=ar", "/about/", "/about/?lang=fa", "/about/?lang=ar",
         "/services/", "/services/?lang=fa", "/services/?lang=ar",
         "/solutions/", "/solutions/?lang=fa", "/solutions/?lang=ar",
         "/work/", "/work/?lang=fa", "/work/?lang=ar",
         "/contact/", "/contact/?lang=fa", "/contact/?lang=ar",
         "/page/privacy/", "/page/terms/",
         "/page/privacy/?lang=fa", "/page/privacy/?lang=ar",
         "/page/terms/?lang=fa", "/page/terms/?lang=ar"]
NEEDLES = [
    "هذه الصفحة قيد الترجمة", "قيد الترجمة", "در حال ترجمه",
    "ddddddd", "TODO", "FIXME", "Lorem", "TBD", "coming soon",
    "Verified Company", "Note for Marketing", "مدیران فرضی",
    "فرضی", "fictitious", "placeholder",
]

def fetch(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-scan/1.2"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")

for path in PATHS:
    status, body = fetch(path)
    hits = [n for n in NEEDLES if n.lower() in body.lower() or n in body]
    print(f"{status} {path} hits={hits or '-'}")
