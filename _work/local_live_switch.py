import re
import ssl
import urllib.error
import urllib.request

req = urllib.request.Request("http://127.0.0.1:8000/", headers={"User-Agent": "AM"})
html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
print("LOCAL hrefs", sorted(set(re.findall(r'href="([^"]*(?:lang=|set-language)[^"]*)"', html)))[:20])
print("LOCAL instagram.com", "instagram.com" in html)

ctx = ssl.create_default_context()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx), NoRedirect())
req = urllib.request.Request(
    "https://am-business-demo.ashkanmasoumian.com/set-language/ar/",
    headers={
        "User-Agent": "AM",
        "Referer": "https://am-business-demo.ashkanmasoumian.com/about/",
    },
)
try:
    opener.open(req, timeout=20)
except urllib.error.HTTPError as exc:
    print("LIVE switch with referer", exc.code, exc.headers.get("Location"), exc.headers.get("Set-Cookie"))
