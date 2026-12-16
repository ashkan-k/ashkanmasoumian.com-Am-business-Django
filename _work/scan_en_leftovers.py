"""Find leftover English capability/service labels on FA/AR public pages."""
import re
import urllib.request

BASE = "http://127.0.0.1:8000"
NEEDLES = [
    "Market Research", "Competitor Analysis", "Opportunity Assessment",
    "Market Entry Strategy", "Go-to-Market Strategy", "Brand & Identity",
    "Creative & Content", "Digital Platforms", "CRM / Automation",
    "Business & Growth Strategy", "Customer & Competitor Research",
    "Marketing Strategy", "Content & Campaigns", "Lead Generation",
    "Performance Marketing", "Brand Optimization", "Digital Optimization",
    "Business Transformation Advisory", "Business Process Review",
    "Brand Modernization", "CRM Strategy & Implementation",
    "Workflow Automation", "AI Integration", "Data & Dashboards",
    "Systems Integration", "Personal Positioning", "Brand Identity",
    "Content Strategy", "Photography & Video", "Thought Leadership Content",
    "Social Media", "PR & Communications", "Digital Presence",
    "Note for Marketing", "Verified Company Email",
]
PAGES = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/"]


def fetch(path, lang):
    req = urllib.request.Request(
        f"{BASE}{path}?lang={lang}",
        headers={"User-Agent": "AM-en-scan/1.2"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "replace")


for lang in ("fa", "ar"):
    print("=" * 12, lang)
    for path in PAGES:
        html = fetch(path, lang)
        hits = [n for n in NEEDLES if n in html]
        print(path, hits or "none")
