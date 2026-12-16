"""Inspect live language switching without following into the admin login."""
import re
import ssl
import urllib.request

BASE = "https://am-business-demo.ashkanmasoumian.com"
CTX = ssl.create_default_context()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(path, cookie=None, follow=True):
    headers = {"User-Agent": "AM-audit/1.2"}
    if cookie:
        headers["Cookie"] = cookie
    req = urllib.request.Request(BASE + path, headers=headers)
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=CTX),
        *([] if follow else [NoRedirect()]),
    )
    try:
        with opener.open(req, timeout=30) as resp:
            return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Location"), exc.read().decode("utf-8", "replace"), dict(exc.headers)


status, url, body, headers = fetch("/")
print("home switch hrefs", sorted(set(re.findall(r'href="([^"]*(?:lang=|set-language)[^"]*)"', body)))[:20])
print("home lang", re.search(r'<html[^>]*lang="([^"]+)"', body).group(1))

for path in ("/set-language/ar/", "/set-language/fa/", "/?lang=ar"):
    status, url, body, headers = fetch(path, follow=False)
    print("nofollow", path, status, "location", url, "set-cookie", headers.get("Set-Cookie"))

# Follow cookie from a successful switch if any.
status, url, body, headers = fetch("/set-language/ar/", follow=False)
cookie = headers.get("Set-Cookie", "")
lang_cookie = None
if "django_language=" in cookie:
    lang_cookie = cookie.split("django_language=", 1)[1].split(";", 1)[0]
print("ar cookie", lang_cookie)
if lang_cookie:
    status, url, body, headers = fetch("/", cookie=f"django_language={lang_cookie}")
    print("home with ar cookie", re.search(r'<html[^>]*lang="([^"]+)"', body).group(1),
          re.search(r"<title>(.*?)</title>", body, re.S).group(1).strip())
