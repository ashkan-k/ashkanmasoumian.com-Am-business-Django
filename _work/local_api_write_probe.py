"""Check whether anonymous visitors can write through the local CMS API."""
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"
PATHS = [
    "/api/v1/navigation/",
    "/api/v1/services/",
    "/api/v1/solutions/",
    "/api/v1/social-links/",
    "/api/v1/site-settings/",
    "/api/v1/inquiry-submissions/",
    "/api/v1/messages/",
]


def call(method, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path, data=data, method=method,
        headers={"User-Agent": "AM-api-probe", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", "replace")
            return resp.status, body[:180]
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:180]


for path in PATHS:
    get_status, get_body = call("GET", path)
    post_status, post_body = call("POST", path, {})
    print(f"{path} GET {get_status} POST {post_status} {post_body!r}")
