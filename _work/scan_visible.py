"""Check whether placeholder hits are visible visitor text or only markup."""
import re
import urllib.request

BASE = "http://127.0.0.1:8000"
PATHS = ["/", "/?lang=fa", "/?lang=ar", "/work/", "/about/", "/solutions/?lang=ar"]
NEEDLES = [
    "coming soon", "Coming Soon", "placeholder", "هذه الصفحة قيد الترجمة",
    "Approved project image pending", "صورة المشروع", "تصویر پروژه",
]


def fetch(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-scan/1.2"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "replace")


def visible(html):
    html = re.sub(r"(?is)<script.*?>.*?</script>", " ", html)
    html = re.sub(r"(?is)<style.*?>.*?</style>", " ", html)
    html = re.sub(r"(?is)<!--.*?-->", " ", html)
    html = re.sub(r"(?is)<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", html)


for path in PATHS:
    html = fetch(path)
    text = visible(html)
    print("=" * 60, path)
    for needle in NEEDLES:
        in_html = needle.lower() in html.lower()
        in_text = needle.lower() in text.lower()
        if in_html or in_text:
            print(f"  {needle!r}: html={in_html} visible={in_text}")
            if in_html:
                idx = html.lower().find(needle.lower())
                print("   html ctx:", html[max(0, idx - 80): idx + 80].replace("\n", " "))
            if in_text:
                idx = text.lower().find(needle.lower())
                print("   text ctx:", text[max(0, idx - 60): idx + 80])
