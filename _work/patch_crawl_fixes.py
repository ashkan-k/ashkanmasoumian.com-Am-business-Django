"""Fixes found by the first full crawl."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, pairs):
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8", newline="").read()
    crlf = "\r\n" in src
    if crlf:
        src = src.replace("\r\n", "\n")
    for old, new in pairs:
        assert src.count(old) == 1, (path, src.count(old), old[:60])
        src = src.replace(old, new)
    if crlf:
        src = src.replace("\n", "\r\n")
    io.open(full, "w", encoding="utf-8", newline="").write(src)
    print("patched", path)


# ── 1. the sitemap view needs its template, which ships with the app ─────
settings_src = io.open(os.path.join(ROOT, "am_business", "settings.py"), encoding="utf-8").read()
assert "django.contrib.sitemaps" not in settings_src, "already installed"

settings = os.path.join(ROOT, "am_business", "settings.py")
src = io.open(settings, encoding="utf-8", newline="").read()
crlf = "\r\n" in src
if crlf:
    src = src.replace("\r\n", "\n")
old = "    \"django.contrib.staticfiles\","
new = "    \"django.contrib.staticfiles\",\n    \"django.contrib.sitemaps\","
assert src.count(old) == 1
src = src.replace(old, new)
if crlf:
    src = src.replace("\n", "\r\n")
io.open(settings, "w", encoding="utf-8", newline="").write(src)
print("INSTALLED_APPS += sitemaps")

# ── 2/3/4. crawl fixes ───────────────────────────────────────────────────
patch("tests/site_crawl_check.py", [
    ('''API = ["/api/", "/api/v1/solutions/?format=json", "/api/v1/navigation/?format=json",
       "/api/v1/page-seo/?format=json"]''',
     '''API = ["/api/", "/api/v1/solutions/?format=json", "/api/v1/navigation/?format=json",
       "/api/v1/work-items/?format=json"]'''),

    ('''PLACEHOLDERS = ["ddddddd", "Lorem ipsum", "TODO", "FIXME", "بيت", "مَلَف", "سراسخ",
                "Not Sure</option>", "Role titles", "Murtafaat"]''',
     '''PLACEHOLDERS = ["ddddddd", "Lorem ipsum", "TODO", "FIXME", "بيت", "مَلَف", "سراسخ",
                ">Not Sure<", "Role titles", "Murtafaat"]'''),

    ('''def c10_static():
    tree = lxml.html.fromstring(get("/").content.decode("utf-8"))
    assets = tree.xpath("//link[@rel='stylesheet']/@href") + tree.xpath("//script/@src")
    local = [a for a in assets if a.startswith("/static/")]
    assert local, "no local assets on the page"
    missing = []
    for src in local:
        if get(src.split("?")[0]).status_code != 200:
            missing.append(src)
    return f"{len(local)} local assets reachable" if not missing else \\
        (_ for _ in ()).throw(AssertionError("; ".join(missing)))''',
     '''def c10_static():
    """The test client does not serve /static/, so check the files on disk."""
    from django.contrib.staticfiles import finders

    tree = lxml.html.fromstring(get("/").content.decode("utf-8"))
    assets = tree.xpath("//link[@rel='stylesheet']/@href") + tree.xpath("//script/@src")
    local = [a for a in assets if a.startswith("/static/")]
    assert local, "no local assets on the page"
    missing = [
        src for src in local
        if finders.find(src.split("?")[0].replace("/static/", "")) is None
    ]
    assert not missing, "; ".join(missing)
    return f"{len(local)} local assets found on disk"'''),
])
