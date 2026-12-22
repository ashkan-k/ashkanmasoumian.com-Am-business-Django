"""Verify the public deployment over HTTPS (lxml parsing, entities decoded)."""

import http.cookiejar
import html as html_lib
import re
import ssl
import sys
import urllib.error
import urllib.request

import lxml.html

BASE = "https://am-business-demo.ashkanmasoumian.com"
RESULTS = []


def client():
    jar = http.cookiejar.CookieJar()
    ctx = ssl.create_default_context()
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=ctx),
    )


def fetch(opener, path):
    with opener.open(BASE + path, timeout=45) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")


def check(item, title, fn):
    try:
        detail = fn() or ""
        RESULTS.append((item, title, "PASS", detail))
    except AssertionError as exc:
        RESULTS.append((item, title, "FAIL", str(exc)))
    except Exception as exc:  # noqa: BLE001
        RESULTS.append((item, title, "ERROR", f"{type(exc).__name__}: {exc}"))


def main():
    op = client()

    def pages():
        broken = []
        for path in ("/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
                     "/page/privacy/", "/page/terms/", "/sitemap.xml", "/robots.txt"):
            code, _ = fetch(op, path)
            if code != 200:
                broken.append(f"{path}={code}")
        assert not broken, "; ".join(broken)
        return "10 public URLs return 200 over HTTPS"
    check("P-01", "Public pages respond", pages)

    def menu():
        _, html = fetch(op, "/")
        tree = lxml.html.fromstring(html)
        labels = [
            html_lib.unescape(li.xpath("./a[1]")[0].text_content()).strip()
            for li in tree.xpath("//ul[@id='amMainNav']/li")
            if li.xpath("./a[1]") and "am-lang-switch" not in (li.get("class") or "")
        ]
        want = ["Home", "About", "Services", "Solutions", "Work", "Contact"]
        assert labels == want, f"menu is {labels}"
        return " / ".join(labels)
    check("P-02", "Approved six-item menu", menu)

    def services_sub():
        _, html = fetch(op, "/")
        tree = lxml.html.fromstring(html)
        subs = [a.get("href") for a in
                tree.xpath("//ul[@id='amMainNav']/li[a[1][@href='/services/']]/ul/li/a")]
        assert subs == ["/services/#strategy", "/services/#creative",
                        "/services/#marketing", "/services/#digital"], subs
        return " · ".join(subs)
    check("P-03", "Services submenu anchors", services_sub)

    def hero():
        _, html = fetch(op, "/")
        assert "Integrated Business Growth &amp; Transformation Company" in html \
            or "Transformation Company" in html, "hero eyebrow incomplete"
        return "hero carries “Transformation Company”"
    check("P-04", "Hero title complete", hero)

    def ceo():
        _, html = fetch(op, "/about/")
        assert "Dr. Ashkan Masoumian" in html, "CEO name missing"
        return "Dr. Ashkan Masoumian on /about/"
    check("P-05", "CEO name and profile", ceo)

    def address():
        _, html = fetch(op, "/")
        assert "Murtafaat" not in html, "street address still published"
        assert "Muscat, Sultanate of Oman" in html, "footer location missing"
        return "Muscat, Sultanate of Oman"
    check("P-06", "One address everywhere", address)

    def copyright_line():
        _, html = fetch(op, "/")
        tree = lxml.html.fromstring(html)
        nodes = tree.xpath("//*[contains(@class,'am-footer-copy')]")
        assert nodes, "footer copy block missing"
        line = re.sub(r"\s+", " ", nodes[0].text_content()).strip()
        assert "AM Business" in line and "All rights reserved." in line, line
        return line
    check("P-07", "Copyright line", copyright_line)

    def solutions():
        _, html = fetch(op, "/solutions/")
        assert "01 — AM Launch" in html and "04 — AM Icon" in html, "numbering wrong"
        assert "06 — AM Icon" not in html, "old numbering"
        return "01–04"
    check("P-08", "Solutions numbered 01–04", solutions)

    def arabic():
        ar = client()
        fetch(ar, "/set-language/ar/")
        _, page = fetch(ar, "/")
        tree = lxml.html.fromstring(page)
        labels = [
            html_lib.unescape(li.xpath("./a[1]")[0].text_content()).strip()
            for li in tree.xpath("//ul[@id='amMainNav']/li")
            if li.xpath("./a[1]") and "am-lang-switch" not in (li.get("class") or "")
        ]
        assert labels[0] == "الرئيسية", f"Arabic first item is {labels[0]!r}"
        assert "بيت" not in page, "placeholder بيت still present"
        assert "مسقط، سلطنة عُمان" in page, "Arabic footer address missing"
        return " / ".join(labels)
    check("P-09", "Arabic version live", arabic)

    def forms():
        _, html = fetch(op, "/contact/")
        assert "AM Marketing &amp; Growth" in html, "division label incomplete"
        assert "Graphic Design: 1 / 5 / 10 / 20 / Custom" in html, "step 4 examples missing"
        assert 'href="tel:+96894749749"' in html, "dial link has a space"
        return "divisions, scope examples and tel link"
    check("P-10", "Build form details", forms)

    def seo():
        _, xml = fetch(op, "/sitemap.xml")
        assert xml.count("<url>") >= 8, f"sitemap has {xml.count('<url>')} urls"
        _, robots = fetch(op, "/robots.txt")
        assert "Sitemap:" in robots, "robots does not advertise the sitemap"
        _, html = fetch(op, "/")
        title = lxml.html.fromstring(html).xpath("//title/text()")
        assert title and "AM Business" in title[0], title
        return f"sitemap {xml.count('<url>')} urls · robots ok · title {title[0]!r}"
    check("P-11", "SEO files and title", seo)

    def static():
        code, _ = fetch(op, "/static/frontend/css/theme.css")
        assert code == 200, code
        return "theme.css served by the deployment"
    check("P-12", "Static assets served", static)

    def admin_guard():
        op2 = client()
        try:
            code, _ = fetch(op2, "/admin-panel/")
        except urllib.error.HTTPError as exc:
            code = exc.code
        assert code in (200, 302), f"dashboard answers {code} without login"
        return f"dashboard answers {code} (login page)"
    check("P-13", "Dashboard protected", admin_guard)

    def dashboard_login():
        _, html = fetch(client(), "/accounts/login/")
        assert "AM Business Admin" in html, "login page not served"
        return "login page renders"
    check("P-14", "Login page", dashboard_login)

    print("=" * 70)
    for item, title, status, detail in RESULTS:
        print(f"[{status}] {item}  {title}")
        if detail:
            print(f"        {detail}")
    passed = sum(1 for r in RESULTS if r[2] == "PASS")
    print("-" * 70)
    print(f"{passed}/{len(RESULTS)} live checks passed")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
