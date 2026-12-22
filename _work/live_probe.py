"""Read-only probe of the currently deployed demo."""
import ssl
import urllib.request

BASE = "https://am-business-demo.ashkanmasoumian.com"
CTX = ssl.create_default_context()
PATHS = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
         "/page/privacy/", "/page/terms/", "/robots.txt", "/sitemap.xml"]


def fetch(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "AM-audit/1.2"})
    with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
        return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)


def main():
    findings = []
    for path in PATHS:
        status, body, headers = fetch(path)
        findings.append(f"{status} {path} len={len(body)}")
        if path == "/robots.txt":
            findings.append("ROBOTS:\n" + body)
        if path == "/":
            for needle, label in (
                ("Understand &amp; Diagnose", "approved how-we-work"),
                ("#400a56", "brand purple in html?"),
                ("instagram.com", "instagram"),
                ("linkedin.com/showcase/ambusinessintl", "linkedin showcase"),
                ("wa.me/96894749749", "whatsapp"),
                ("hreflang=\"fa\"", "hreflang"),
                ("/set-language/fa", "old hreflang switcher"),
                ("?lang=fa", "new hreflang"),
                ("noindex", "noindex"),
                ("index, follow", "index follow"),
            ):
                findings.append(f"  home {label}: {needle in body}")
        if path == "/contact/":
            for needle in ("Verified Company Email", "Verified Phone",
                           "AI-Powered Video Production", "Company Email"):
                findings.append(f"  contact {needle!r}: {needle in body}")
        if path == "/services/":
            for needle in ("AI-Powered Video Production", "Note for Marketing",
                           "hybrid model", "Go-to-Market Execution"):
                findings.append(f"  services {needle!r}: {needle in body}")
        if path == "/about/":
            findings.append("  about founder: " + str("Dr. Ashkan Masoumian" in body))
            findings.append("  about approved bio: " + str(
                "Leads the strategic direction, growth, major client relationships" in body))
        if path == "/solutions/":
            findings.append("  solutions launch cta context: " + str("solution=launch" in body))
            findings.append("  solutions guide link: " + str("#solution-launch" in body))
    print("\n".join(findings))


if __name__ == "__main__":
    main()
