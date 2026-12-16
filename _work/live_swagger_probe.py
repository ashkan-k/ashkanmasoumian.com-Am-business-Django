import ssl
import urllib.request

CTX = ssl.create_default_context()
for path in ("/swagger/", "/redoc/", "/api/", "/api/v1/", "/api/v1/solutions/"):
    req = urllib.request.Request(
        "https://am-business-demo.ashkanmasoumian.com" + path,
        headers={"User-Agent": "AM-audit/1.2"},
    )
    with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
        body = resp.read().decode("utf-8", "replace")
    print("=" * 20, path, "len", len(body))
    print(body[:500].replace("\n", " ")[:500])
    for needle in ("inquiry", "Inquiry", "password", "email", "swagger"):
        print(" ", needle, needle.lower() in body.lower())
