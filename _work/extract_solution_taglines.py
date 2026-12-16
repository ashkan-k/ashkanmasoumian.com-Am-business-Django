"""Extract rendered solution taglines from local and live HTML."""
import re
import ssl
import urllib.request

LOCAL = "http://127.0.0.1:8000"
LIVE = "https://am-business-demo.ashkanmasoumian.com"
CTX = ssl.create_default_context()


def fetch(base, path, live=False):
    req = urllib.request.Request(base + path, headers={"User-Agent": "AM-audit/1.2"})
    kwargs = {"timeout": 30}
    if live:
        kwargs["context"] = CTX
    with urllib.request.urlopen(req, **kwargs) as resp:
        return resp.read().decode("utf-8", "replace")


def cards(html):
    names = re.findall(r'am-solution-card__name[^>]*>(.*?)</h3>', html, re.S)
    tags = re.findall(r'am-solution-card__tagline[^>]*>(.*?)</p>', html, re.S)
    heads = re.findall(r'<h2 class="am-section-title am-section-title--wide">(.*?)</h2>', html, re.S)
    clean = lambda items: [re.sub(r"\s+", " ", re.sub("<[^>]+>", "", x)).strip() for x in items]
    return clean(names), clean(tags), clean(heads)


for label, base, live in (("LOCAL", LOCAL, False), ("LIVE", LIVE, True)):
    print("=" * 20, label)
    for path in ("/?lang=ar", "/?lang=fa", "/solutions/?lang=ar", "/solutions/?lang=en"):
        html = fetch(base, path, live=live)
        names, tags, heads = cards(html)
        print(path)
        print("  names", names)
        print("  tags ", tags)
        print("  h2   ", heads[:8])
        print("  placeholder", "هذه الصفحة قيد الترجمة" in html)
        print("  launch signs leftover", "البحث قبل التوصية" in html and "تبدأ عملاً جديداً" not in html)
        print("  approved launch signs", "تبدأ عملاً جديداً" in html)
