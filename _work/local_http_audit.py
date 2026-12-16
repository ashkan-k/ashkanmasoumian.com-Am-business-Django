"""Read-only HTTP audit of the local development server."""
import urllib.request

BASE = "http://127.0.0.1:8000"
PATHS = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
         "/page/privacy/", "/page/terms/", "/robots.txt", "/sitemap.xml",
         "/?lang=fa", "/?lang=ar", "/contact/?lang=fa", "/contact/?lang=ar",
         "/this-page-does-not-exist/"]


def fetch(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-local-audit/1.2"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace"), dict(exc.headers)


def main():
    findings = []
    for path in PATHS:
        status, body, headers = fetch(path)
        findings.append(f"{status} {path} len={len(body)}")
        if path == "/":
            for needle, label in (
                ("Understand &amp; Diagnose", "how-we-work"),
                ("Strategize &amp; Define", "strategize"),
                ("Create, Build &amp; Activate", "create-build"),
                ("Measure, Improve &amp; Grow", "measure"),
                ("#400a56", "theme-color"),
                ("instagram.com", "instagram"),
                ("linkedin.com/showcase/ambusinessintl", "linkedin"),
                ("wa.me/96894749749", "whatsapp"),
                ("?lang=fa", "new hreflang"),
                ("/set-language/fa", "old hreflang"),
                ("?cta=home-hero", "home hero cta"),
                ("From Vision to Success.", "tagline"),
                ("Oman-Based. GCC-Focused.", "oman gcc"),
            ):
                findings.append(f"  home {label}: {needle in body}")
        if path == "/?lang=fa":
            findings.append("  fa rtl: " + str('dir="rtl"' in body and 'lang="fa"' in body))
        if path == "/?lang=ar":
            findings.append("  ar rtl: " + str('dir="rtl"' in body and 'lang="ar"' in body))
        if path == "/contact/":
            for needle in ("Verified Company Email", "Verified Phone",
                           "AI-Powered Video Production", "Company Email",
                           "name=\"project-cta_id\"", "name=\"general-website_url\""):
                findings.append(f"  contact {needle!r}: {needle in body}")
        if path == "/services/":
            for needle in ("AI-Powered Video Production", "Note for Marketing",
                           "hybrid model", "Go-to-Market Execution"):
                findings.append(f"  services {needle!r}: {needle in body}")
        if path == "/about/":
            findings.append("  about founder: " + str("Dr. Ashkan Masoumian" in body))
            findings.append("  about fictitious: " + str("فرضی" in body))
            findings.append("  about approved bio: " + str(
                "Leads the strategic direction, growth, major client relationships" in body))
        if path == "/solutions/":
            findings.append("  solutions launch cta: " + str("solution=launch" in body))
            findings.append("  solutions guide: " + str("#solution-launch" in body))
            findings.append("  solutions 10 internal: " + str("10" in body))
        if path == "/work/":
            findings.append("  work coming soon: " + str("coming soon" in body.lower()))
        if path == "/robots.txt":
            findings.append("ROBOTS:\n" + body)
        if path == "/sitemap.xml":
            findings.append("SITEMAP has 8 routes: " + str(all(
                p in body for p in ("/about/", "/services/", "/solutions/",
                                    "/work/", "/contact/", "/page/privacy/",
                                    "/page/terms/"))))
    print("\n".join(findings))


if __name__ == "__main__":
    main()
