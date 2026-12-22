import urllib.request
html = urllib.request.urlopen("http://127.0.0.1:8000/?lang=en", timeout=20).read().decode("utf-8", "replace")
for needle in (
    "Understand &amp; Diagnose", "Strategize &amp; Define",
    "Create, Build &amp; Activate", "Measure, Improve &amp; Grow",
    "From Vision to Success.", "Discuss Your Project",
    "linkedin.com/showcase/ambusinessintl", "wa.me/96894749749",
    "instagram.com", "fictitious",
):
    print(needle, needle in html)
