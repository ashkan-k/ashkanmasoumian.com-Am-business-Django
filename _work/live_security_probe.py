import ssl
import urllib.error
import urllib.request

BASE = "https://am-business-demo.ashkanmasoumian.com"
CTX = ssl.create_default_context()
PATHS = ["/", "/this-page-does-not-exist/", "/admin-panel/", "/admin/",
         "/swagger/", "/redoc/", "/api/", "/api/v1/inquiry-submissions/",
         "/robots.txt"]

for path in PATHS:
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-audit/1.2"})
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
            body = resp.read().decode("utf-8", "replace")
            print(resp.status, path, "len", len(body),
                  "debug404", "URLconf" in body,
                  "login", "login" in resp.geturl().lower() or "Login" in body[:400])
            if path == "/robots.txt":
                print(body)
            if path == "/this-page-does-not-exist/":
                print("  title snippet", body[body.find("<title>"):body.find("</title>")+8][:120])
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        print(exc.code, path, "debug404", "URLconf" in body, "len", len(body))
        if path == "/this-page-does-not-exist/":
            print("  title snippet", body[body.find("<title>"):body.find("</title>")+8][:160])
