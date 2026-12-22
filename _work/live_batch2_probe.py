"""Live checks for the second technical deploy batch."""
import http.cookiejar
import ssl
import urllib.error
import urllib.request

BASE = "https://am-business-demo.ashkanmasoumian.com"
CTX = ssl.create_default_context()
RESULTS = []


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, detail)


def opener(lang=None, follow=True):
    jar = http.cookiejar.CookieJar()
    if lang:
        jar.set_cookie(http.cookiejar.Cookie(
            0, "django_language", lang, None, False,
            "am-business-demo.ashkanmasoumian.com", False, False,
            "/", True, False, None, False, None, None, {}))
    handlers = [
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=CTX),
    ]
    if not follow:
        handlers.append(NoRedirect())
    return urllib.request.build_opener(*handlers)


def status_of(op, path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-batch2/1.2"})
    try:
        with op.open(req, timeout=45) as resp:
            return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace") if exc.fp else ""
        return exc.code, path, body, dict(exc.headers or {})


nofollow = opener(follow=False)
for path in ("/swagger/", "/redoc/", "/swagger.json", "/swagger.yaml"):
    code, url, body, headers = status_of(nofollow, path)
    location = headers.get("Location") or headers.get("location") or ""
    check(f"{path} locked", code in (302, 403) and "/accounts/login/" in location,
          f"{code} {location}")

code, url, body, headers = status_of(nofollow, "/api/")
check("/api/ staff only", code in (401, 403), str(code))

code, url, body, headers = status_of(nofollow, "/set-language/ar/")
location = headers.get("Location") or headers.get("location") or ""
check("set-language fallback home", code in (301, 302) and location.rstrip("/").endswith(".com") or location in ("/", BASE + "/"),
      f"{code} {location}")
if location in ("/admin-panel/", "/admin/", "/accounts/login/"):
    check("set-language not admin", False, location)
else:
    check("set-language not admin", True, location)

en = opener("en")
fa = opener("fa")
ar = opener("ar")
_, _, en_html, _ = status_of(en, "/solutions/?lang=en")
_, _, fa_html, _ = status_of(fa, "/solutions/?lang=fa")
_, _, ar_html, _ = status_of(ar, "/solutions/?lang=ar")

check("EN keeps Market Research", "Market Research" in en_html)
check("FA no Market Research leftover", "Market Research" not in fa_html)
check("AR no Market Research leftover", "Market Research" not in ar_html)
check("FA translated launch cap", "پژوهش بازار" in fa_html)
check("AR translated launch cap", "بحوث السوق" in ar_html)
check("FA no Competitor Analysis leftover", "Competitor Analysis" not in fa_html)
check("AR no Competitor Analysis leftover", "Competitor Analysis" not in ar_html)

_, _, home, headers = status_of(en, "/")
robots = headers.get("X-Robots-Tag", "")
check("demo still noindex", "noindex" in home or "noindex" in robots.lower(), robots)

failed = [item for item in RESULTS if not item[1]]
print(f"checks: {len(RESULTS)}  failures: {len(failed)}")
for name, ok, detail in failed:
    print("FAIL", name, detail)
if failed:
    raise SystemExit(1)
