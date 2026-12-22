"""Check local docs lock and language fallback without following redirects."""
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


opener = urllib.request.build_opener(NoRedirect)

for path in ("/swagger/", "/redoc/", "/swagger.json", "/api/", "/set-language/ar/"):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-local"})
    try:
        resp = opener.open(req, timeout=15)
        print(resp.status, path, "location", resp.geturl())
    except urllib.error.HTTPError as exc:
        print(exc.code, path, "location", exc.headers.get("Location"))
