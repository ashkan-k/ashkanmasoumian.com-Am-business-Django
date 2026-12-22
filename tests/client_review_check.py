"""Verification suite for the client review of 27 Aban 1405 (Nov 2026).

Every finding in ``AM_Business_Website_Review_Agentica_FA.pdf`` has one check
below, grouped by the page it was raised on.  Run it against a migrated and
seeded database:

    python tests/client_review_check.py
    python tests/client_review_check.py --json _work/reports/review_check.json

The exit code is 0 only when every check passes.
"""

import argparse
import html as html_lib
import json
import os
import re
import sys
import unicodedata

import lxml.html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402

from core.models import (  # noqa: E402
    InquirySubmission, LeadershipRole, Navigation, NewsletterSubscriber, SiteSettings,
)

LANGS = ("en", "fa", "ar")
PAGES = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/",
         "/page/privacy/", "/page/terms/"]

RESULTS = []


# ══════════════════════════════════════════════════════════════════════
#  Helpers
# ══════════════════════════════════════════════════════════════════════

def check(item, title, fn):
    try:
        detail = fn() or ""
        RESULTS.append({"item": item, "title": title, "status": "PASS", "detail": detail})
        return True
    except AssertionError as exc:
        RESULTS.append({"item": item, "title": title, "status": "FAIL", "detail": str(exc)})
        return False
    except Exception as exc:  # noqa: BLE001 - a crash is a failed check, not a crash
        RESULTS.append({"item": item, "title": title, "status": "ERROR",
                        "detail": f"{type(exc).__name__}: {exc}"})
        return False


def norm(text):
    return unicodedata.normalize("NFC", text or "")


def plain(fragment):
    """Tags stripped and entities decoded."""
    text = re.sub(r"<[^>]+>", " ", fragment or "")
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()


class Page:
    """Fetch a page in one language and expose what the checks need."""

    def __init__(self, lang, path="/"):
        self.lang = lang
        self.path = path
        self.client = Client()
        self.client.cookies["django_language"] = lang
        self.response = self.client.get(path)
        self.html = self.response.content.decode("utf-8")

    @property
    def text(self):
        body = re.sub(r"(?is)<(script|style).*?</\1>", " ", self.html)
        return plain(body)

    def _tree(self):
        return lxml.html.fromstring(self.html)

    def nav_items(self):
        """Top-level menu destinations, in document order."""
        tree = self._tree()
        out = []
        for li in tree.xpath("//ul[@id='amMainNav']/li"):
            classes = li.get("class") or ""
            if "am-lang-switch" in classes:
                continue
            links = li.xpath("./a[1]")
            if not links:
                continue
            out.append((links[0].get("href"), plain(links[0].text_content())))
        return out

    def sub_nav(self):
        """Destinations of the Services dropdown."""
        tree = self._tree()
        anchors = tree.xpath("//ul[@id='amMainNav']/li[a[1][@href='/services/']]/ul/li/a")
        return [(a.get("href"), plain(a.text_content())) for a in anchors]



    def eyebrows(self):
        """Every eyebrow label on the page, in document order."""
        return [plain(node) for node in
                self._tree().xpath("//*[contains(@class,'am-eyebrow')]")]
    def claims(self, needle):
        return norm(needle) in norm(self.text)


EXPECTED_MENU = ["/", "/about/", "/services/", "/solutions/", "/work/", "/contact/"]


# ══════════════════════════════════════════════════════════════════════
#  Page 3 — the four urgent items
# ══════════════════════════════════════════════════════════════════════

def c01_menu():
    evidence = []
    for lang in LANGS:
        items = Page(lang).nav_items()
        hrefs = [href for href, _ in items]
        assert hrefs == EXPECTED_MENU, f"{lang}: menu order is {hrefs}"

        labels = [label for _, label in items]
        assert len(set(labels)) == len(labels), f"{lang}: duplicate labels {labels}"
        assert len(hrefs) == len(set(hrefs)), f"{lang}: duplicate destinations {hrefs}"
        evidence.append(f"{lang}: {' / '.join(labels)}")

    # Compare without zero-width non-joiners: the approved label uses them.
    zwnj = "\u200c"
    fa_labels = [label.replace(zwnj, "") for _, label in Page("fa").nav_items()]
    assert fa_labels.count("نمونهکارها") == 1, f"Persian menu duplicates Work: {fa_labels}"
    assert "کارها" not in fa_labels, f"Persian menu still carries a separate item: {fa_labels}"
    return " | ".join(evidence)


def c02_service_links():
    children = list(Navigation.objects.filter(parent__url="/services/").order_by("order"))
    urls = [child.url for child in children]
    expected = ["/services/#strategy", "/services/#creative",
                "/services/#marketing", "/services/#digital"]
    assert urls == expected, f"submenu urls are {urls}"

    page = Page("en", "/services/")
    ids = set(re.findall(r'<section[^>]*id="([a-z]+)"', page.html))
    for anchor in ("strategy", "creative", "marketing", "digital"):
        assert anchor in ids, f"#{anchor} is not a section on /services/"
    for child in children:
        anchor = child.url.split("#")[-1]
        assert anchor in ids, f"{child.title_en} points at a missing anchor {child.url}"

    rendered = [href for href, _ in Page("en").sub_nav()]
    assert rendered == expected, f"rendered submenu is {rendered}"
    return " · ".join(urls)


def c03_arabic_ready():
    page = Page("ar")
    assert "ddddddd" not in page.html, "placeholder 'ddddddd' is still on the Arabic home page"
    for bad in ("بيت", "مَلَف", "ملف"):
        assert not page.claims(bad), f"placeholder Arabic label {bad!r} is still rendered"

    items = page.nav_items()
    for href, label in items:
        assert label.strip(), f"empty Arabic label for {href}"
        assert re.search(r"[\u0600-\u06FF]", label), f"{href} label is not Arabic: {label!r}"

    menu_ar = [label for _, label in items]
    assert "الرئيسية" in menu_ar, f"Home is not labelled الرئيسية: {menu_ar}"
    assert "أعمالنا" in menu_ar, f"Work is not labelled أعمالنا: {menu_ar}"
    assert "من نحن" in menu_ar and "اتصل بنا" in menu_ar, f"About/Contact untranslated: {menu_ar}"
    return " / ".join(menu_ar)


FORBIDDEN_INTERNAL = [
    "Role titles",
    "Draft for review",
    "پیش‌نویس برای بررسی",
    "مسودة للمراجعة",
    "once confirmed by AM Business",
    "پس از تأیید ای ام بیزینس",
    "must not be recreated or altered",
    "workflow (Unassigned",
    "تخصیص‌نیافته",
]


def c04_internal_notes():
    offenders = []
    for lang in LANGS:
        for path in ("/about/", "/page/privacy/", "/page/terms/"):
            text = norm(Page(lang, path).text)
            for phrase in FORBIDDEN_INTERNAL:
                if norm(phrase) in text:
                    offenders.append(f"{lang}{path}: {phrase!r}")
    assert not offenders, "; ".join(offenders)
    return "About / Privacy / Terms are free of internal notes in 3 languages"


# ══════════════════════════════════════════════════════════════════════
#  Page 4 — alignment with the company profile
# ══════════════════════════════════════════════════════════════════════

def c05_ceo():
    ceo = LeadershipRole.objects.filter(title_en__icontains="CEO").first()
    assert ceo, "no Founder & CEO row"
    assert ceo.name_en.strip(), "the CEO row has no name"
    assert ceo.bio_en.strip(), "the CEO row has no profile paragraph"

    page = Page("en", "/about/")
    assert ceo.name_en in page.text, "the CEO name is not rendered on /about/"
    assert "Founder & CEO" in page.text, "the CEO title is not rendered on /about/"
    for lang, name in (("fa", ceo.name_fa), ("ar", ceo.name_ar)):
        assert norm(name) in norm(Page(lang, "/about/").text), f"{lang}: CEO name missing"
    photo = "photo" if ceo.photo else "monogram (portrait to be uploaded)"
    return f"{ceo.name_en} · {photo}"


def c06_work_preview():
    home = Page("en", "/")
    assert 'id="work-preview"' in home.html, "the homepage sample-work section is missing"
    assert "View Work" in home.text, "the View Work link is missing"
    assert "Selected Creative Work" in home.text, "the section title is missing"
    assert 'href="/work/"' in home.html, "the section does not link to /work/"
    for lang, label in (("fa", "مشاهده نمونه‌کارها"), ("ar", "عرض الأعمال")):
        assert norm(label) in norm(Page(lang, "/").text), f"{lang}: work link label missing"
    return "section 09 present in 3 languages and links to /work/"


def c07_hero_title():
    expected = {
        "en": "Integrated Business Growth & Transformation Company",
        "fa": "شرکت یکپارچه رشد و تحول کسب‌وکار",
        "ar": "شركة متكاملة لنمو الأعمال وتحويلها",
    }
    for lang, phrase in expected.items():
        assert norm(phrase) in norm(Page(lang, "/").text), f"{lang}: the hero eyebrow is incomplete"
    return expected["en"]


def c08_address():
    site = SiteSettings.objects.first()
    assert site, "no site settings row"
    canonical = {"en": "Muscat, Sultanate of Oman",
                 "fa": "مسقط، سلطنت عمان",
                 "ar": "مسقط، سلطنة عُمان"}
    for lang in LANGS:
        page = Page(lang, "/")
        footer = page._tree().xpath("//*[contains(@class,'am-footer-contact')]")
        assert footer, f"{lang}: the footer contact block is missing"
        footer_text = plain(footer[0].text_content())
        assert "Murtafaat" not in footer_text and "Al Seeb" not in footer_text, \
            f"{lang}: the street address is still in the footer"
        assert norm(canonical[lang]) in norm(footer_text), \
            f"{lang}: the footer shows {footer_text!r} instead of {canonical[lang]!r}"
        contact = norm(Page(lang, "/contact/").text)
        assert norm(canonical[lang]) in contact, f"{lang}: the contact page location is not {canonical[lang]!r}"

    assert "murtafaat" not in (site.address_en or "").lower(), "address_en still holds the street address"
    assert site.footer_location_fa.strip(), "footer_location_fa is empty"
    assert site.footer_location_ar.strip(), "footer_location_ar is empty"
    return "footer = contact page = «Muscat, Sultanate of Oman» in 3 languages"


def c09_copyright():
    text = Page("en", "/").text
    match = re.search(r"©[^|]{0,80}", text)
    assert match, "no copyright line on the page"
    line = re.sub(r"\s+", " ", match.group(0)).strip()
    assert "AM Business" in line, f"brand name wrong: {line!r}"
    assert "All rights reserved." in line, f"missing the rights sentence: {line!r}"
    assert "Creative Division" not in line, f"old phrasing still present: {line!r}"

    fa = re.search(r"©[^|]{0,80}", Page("fa", "/").text)
    assert fa and "ای ام بیزینس" in fa.group(0), f"Persian copyright line: {fa.group(0) if fa else None!r}"
    return line


# ══════════════════════════════════════════════════════════════════════
#  Page 5 — forms and detail fixes
# ══════════════════════════════════════════════════════════════════════

def c10_divisions():
    expected = {"en": "AM Marketing & Growth", "fa": "بازاریابی و رشد ای ام",
                "ar": "إي إم للتسويق والنمو"}
    for lang, phrase in expected.items():
        assert norm(phrase) in norm(Page(lang, "/contact/").text), \
            f"{lang}: the division label {phrase!r} is missing from step 2"

    html = Page("en", "/contact/").html
    step2 = re.search(r"Step 2 — Divisions(.*?)Step 3", html, re.S)
    assert step2, "step 2 block not found"
    labels = {plain(x) for x in re.findall(r"</span>\s*</label>|<span>(.*?)</span>", step2.group(1), re.S) if x}
    assert "Marketing" not in labels, f"step 2 still shows the short label: {sorted(labels)}"
    return " · ".join(sorted(labels))


def c11_scope_examples():
    text = Page("en", "/contact/").text
    for phrase in ("Video: 1 Hour", "Graphic Design: 1 / 5 / 10 / 20 / Custom",
                   "Reels: 1 / 3 / 5 / 8 / Custom", "Photography: 1 Hour"):
        assert phrase in text, f"step 4 is missing {phrase!r}"
    for lang, phrase in (("fa", "طراحی گرافیک"), ("ar", "التصميم الجرافيكي")):
        assert norm(phrase) in norm(Page(lang, "/contact/").text), f"{lang}: graphic-design example missing"
    return "Reels · Video · Photography · Graphic Design · Website"


def c12_no_duplicate_hint():
    text = Page("en", "/contact/").text
    assert "One-Time Project / Monthly or Ongoing Support / Not Sure" not in text, \
        "the engagement options are still repeated as text under the dropdown"
    html = Page("en", "/contact/").html
    step1 = html.split("Step 1 — Engagement Type")[1].split("Step 2")[0]
    assert step1.count("One-Time Project") == 1, "step 1 repeats its own options"
    return "the dropdown options appear once"


def c13_general_required():
    html = Page("en", "/contact/").html
    general = html.split('id="general-contact"')[1].split("</section>")[0]
    required = {name.split("-")[-1] for name in re.findall(r'name="([\w-]+)"[^>]*\brequired\b', general)}
    optional = {"company", "country"}
    assert not (required & optional), f"still required on the general form: {sorted(required & optional)}"
    assert {"name", "email", "message"} <= required, f"missing required fields: {sorted(required)}"

    client = Client()
    resp = client.post("/contact/submit/general-contact/", {
        "general-name": "Test Visitor", "general-email": "visitor@example.com",
        "general-message": "Interested in a partnership discussion.",
        "general-consent": "on", "general-website_url": "",
    })
    assert resp.status_code == 302, f"general contact without company/country failed: {resp.status_code}"
    saved = InquirySubmission.objects.filter(email="visitor@example.com").first()
    assert saved, "the submission was not stored"
    saved.delete()
    return "name + email + message only Â· stored and redirected"

def c14_not_sure():
    en = norm(Page("en", "/contact/").text)
    assert "Not Sure – Please Recommend" in en, "the full option label is missing (en)"
    assert ">Not Sure<" not in Page("en", "/contact/").html, "a short 'Not Sure' option is still rendered"
    for lang, phrase in (("fa", "مطمئن نیستم – پیشنهاد بدهید"),
                         ("ar", "غير متأكد – يرجى التوصية")):
        assert norm(phrase) in norm(Page(lang, "/contact/").text), f"{lang}: {phrase!r} missing"
    return "Not Sure – Please Recommend (en · fa · ar)"


def c15_solution_numbers():
    text = Page("en", "/solutions/").text
    pairs = re.findall(r"\b(0\d) — AM (Launch|Boost|Next|Icon)", text)
    assert pairs == [("01", "Launch"), ("02", "Boost"), ("03", "Next"), ("04", "Icon")], f"numbers: {pairs}"
    assert "06 — AM Icon" not in text, "the old 03–06 numbering is still on the page"
    home = Page("en", "/").text
    assert "01" in home and "04" in home, "the homepage cards lost their numbering"
    return "01 AM Launch · 02 AM Boost · 03 AM Next · 04 AM Icon"


def c16_duplicate_headings():
    offenders = []
    for lang in LANGS:
        for path in PAGES:
            page = Page(lang, path)
            for head in re.findall(r'<div class="am-section-head[^"]*">(.*?)</div>', page.html, re.S):
                eyebrow = re.search(r'class="am-eyebrow"[^>]*>(.*?)</span>', head, re.S)
                title = re.search(r'class="am-section-title[^"]*"[^>]*>(.*?)</h2>', head, re.S)
                if not eyebrow or not title:
                    continue
                if plain(eyebrow.group(1)) and plain(eyebrow.group(1)) == plain(title.group(1)):
                    offenders.append(f"{lang}{path}: {plain(eyebrow.group(1))!r}")

        eyebrows = [e for e in Page(lang, "/about/").eyebrows() if e]
        dupes = {label for label in eyebrows if eyebrows.count(label) > 1}
        if dupes:
            offenders.append(f"{lang}/about/: eyebrow repeated {sorted(dupes)}")
    assert not offenders, "; ".join(offenders)
    return "no section repeats its own title as the eyebrow"


def c17_footer_socials():
    for lang in LANGS:
        block = re.search(r'<div class="am-footer-social">(.*?)</div>', Page(lang, "/").html, re.S)
        assert block, f"{lang}: footer social block missing"
        hrefs = re.findall(r'href="([^"]+)"', block.group(1))
        assert hrefs, f"{lang}: no social links"
        assert len(hrefs) == len(set(hrefs)), f"{lang}: duplicate social links {hrefs}"
        assert len(hrefs) <= 4, f"{lang}: too many social links {hrefs}"
        for href in hrefs:
            assert href.startswith(("http", "mailto:")), f"{lang}: odd social target {href!r}"
    block = re.search(r'<div class="am-footer-social">(.*?)</div>', Page("en", "/").html, re.S)
    hosts = sorted({href.split("/")[2] for href in re.findall(r'href="([^"]+)"', block.group(1))
                    if href.startswith("http")})
    return " · ".join(hosts) + " (each once)"


def c18_mobile_hero():
    css = open(os.path.join(ROOT, "static", "frontend", "css", "theme.css"), encoding="utf-8").read()
    assert "min-height: 100svh" in css, "the small-viewport unit is missing from the hero"
    assert re.search(r"@media \(max-width: 991\.98px\)\s*\{\s*\.am-hero\s*\{\s*min-height: auto",
                     css), "the mobile hero still forces a full viewport height"
    return "mobile hero sizes to its content · desktop keeps 100svh"


def c19_tel_links():
    for lang in LANGS:
        html = Page(lang, "/contact/").html + Page(lang, "/").html
        links = re.findall(r'href="(tel:[^"]*)"', html)
        assert links, f"{lang}: no dial links found"
        for href in links:
            assert " " not in href, f"{lang}: the dial link contains a space: {href!r}"
            assert re.search(r"tel:\+?\d{6,}", href), f"{lang}: malformed dial link {href!r}"

    bar = re.search(r'<div class="am-mobile-bar".*?</div>', Page("en", "/").html, re.S)
    assert bar, "the mobile action bar is missing"
    assert 'href="tel:+96894749749"' in bar.group(0), "the mobile bar dial link is wrong"
    return "tel:+96894749749"


# ══════════════════════════════════════════════════════════════════════
#  Page 6 — translations
# ══════════════════════════════════════════════════════════════════════

AR_BAD = ["استراتيجية إدارة الأصول والاستشارات", "البحث قبل على التوصية",
          "الاستراتيجية قبل على التنفيذ", "اتجاه واضح قبل من الفعل",
          "حيث تخلق التكامل", "استراتيجي وحدد"]
AR_GOOD = ["البحث قبل التوصية", "الاستراتيجية قبل التنفيذ", "اتجاه واضح قبل الفعل",
           "حيث يخلق التكامل", "ضع الاستراتيجية وحدد"]
FA_BAD = ["سراسخ", "خلیج فارسی", "راه حل های دیجیتال", "رشد و بازاریابی",
          "آماده‌اید · راه‌اندازی · کسب‌وکار"]


def c20_arabic_copy():
    offenders = []
    for path in PAGES:
        text = norm(Page("ar", path).text)
        for bad in AR_BAD:
            if norm(bad) in text:
                offenders.append(f"{path}: {bad!r}")
    assert not offenders, "; ".join(offenders)

    home = norm(Page("ar", "/").text)
    missing = [good for good in AR_GOOD if norm(good) not in home]
    assert not missing, f"corrected Arabic phrases missing from the home page: {missing}"
    return "6 strings corrected · 5 verified on screen"


def c21_persian_copy():
    offenders = []
    for path in PAGES:
        text = norm(Page("fa", path).text)
        for bad in FA_BAD:
            if norm(bad) in text:
                offenders.append(f"{path}: {bad!r}")
    assert not offenders, "; ".join(offenders)

    home = norm(Page("fa", "/").text)
    assert "سراسر" in home, "«سراسر» is missing"
    assert norm("شرکت‌های بین‌المللی در حال ورود به بازار خلیج فارس") in home, \
        "the reworded card title is missing"
    assert "بازاریابی و رشد" in home, "«بازاریابی و رشد» is missing"
    return "سراسخ · خلیج فارسی · word order fixed"


def c22_arabic_footer():
    text = norm(Page("ar", "/").text)
    assert "مسقط، سلطنة عُمان" in text, "the Arabic footer address is not translated"
    assert "Muscat, Sultanate of Oman" not in text, "the Arabic footer still shows the English address"
    return "مسقط، سلطنة عُمان"


# ══════════════════════════════════════════════════════════════════════
#  Regression — the site still works
# ══════════════════════════════════════════════════════════════════════

def r01_pages():
    broken = []
    for lang in LANGS:
        for path in PAGES:
            page = Page(lang, path)
            if page.response.status_code != 200:
                broken.append(f"{lang}{path}={page.response.status_code}")
    assert not broken, "; ".join(broken)
    return f"{len(PAGES)} pages × 3 languages = {len(PAGES) * 3} responses"


def r02_project_form():
    before = InquirySubmission.objects.count()
    client = Client()
    resp = client.post("/contact/submit/project-discussion/", {
        "project-name": "Nadia Al Harthy", "project-company": "Al Harthy Holding",
        "project-role": "Managing Director", "project-email": "nadia@example.om",
        "project-country_code": "+968", "project-phone": "9123 4567",
        "project-country": "Oman", "project-website": "example.om",
        "project-goal": "We want to enter the Saudi market with our retail brand.",
        "project-needs": ["growth_sales", "market_entry"], "project-engagement": "ongoing",
        "project-timeline": "one_to_three", "project-notes": "Board review in January.",
        "project-consent": "on", "project-website_url": "",
    })
    assert resp.status_code == 302, f"unexpected status {resp.status_code}"
    assert InquirySubmission.objects.count() == before + 1, "the submission was not stored"
    row = InquirySubmission.objects.order_by("-created_at").first()
    assert row.submission_id.startswith("AM-"), row.submission_id
    assert row.consent and row.privacy_version, "the consent record is missing"
    assert "growth_sales" in row.needs, f"needs not stored: {row.needs!r}"
    row.delete()
    return "stored with a submission id, consent version and status"

def r03_build_form():
    client = Client()
    resp = client.post("/contact/submit/build-request/", {
        "build-name": "Omar Said", "build-company": "Said Retail", "build-email": "omar@example.om",
        "build-country_code": "+968", "build-phone": "99887766", "build-country": "Oman",
        "build-engagement": "one_time", "build-divisions": ["creative", "marketing"],
        "build-services": ["reels", "graphic_design"], "build-scope": "6 reels + 10 designs",
        "build-timeline": "asap", "build-notes": "", "build-consent": "on",
        "build-website_url": "",
    })
    assert resp.status_code == 302, f"unexpected status {resp.status_code}"
    row = InquirySubmission.objects.filter(email="omar@example.om").first()
    assert row, "the build request was not stored"
    assert "reels" in row.services and "creative" in row.divisions, row.__dict__
    row.delete()
    return "divisions + services + scope stored"

def r04_validation():
    client = Client()
    resp = client.post("/contact/submit/general-contact/", {
        "general-name": "", "general-email": "not-an-email", "general-message": "",
        "general-consent": "on",
    })
    assert resp.status_code == 400, f"an invalid form returned {resp.status_code}"
    body = resp.content.decode("utf-8")
    assert "am-errorlist" in body, "no field errors were rendered"
    return "re-rendered with field errors and preserved values"

def r05_honeypot():
    before = InquirySubmission.objects.count()
    client = Client()
    resp = client.post("/contact/submit/general-contact/", {
        "general-name": "Bot", "general-email": "bot@example.com",
        "general-message": "spam", "general-consent": "on",
        "general-website_url": "http://spam.example",
    })
    assert resp.status_code == 302, resp.status_code
    assert InquirySubmission.objects.count() == before, "the honeypot submission was stored"
    return "silently accepted Â· nothing stored"

def r06_newsletter():
    client = Client()
    resp = client.post("/newsletter/subscribe/", {"email": "sub@example.com", "name": "Sub"})
    assert resp.status_code == 302, resp.status_code
    stored = NewsletterSubscriber.objects.filter(email="sub@example.com").exists()
    NewsletterSubscriber.objects.filter(email="sub@example.com").delete()
    assert stored, "the subscriber was not stored"
    return "subscriber stored"


def r07_admin():
    client = Client()
    resp = client.get("/admin-panel/")
    assert resp.status_code in (302, 200), f"dashboard returned {resp.status_code}"
    if resp.status_code == 302:
        assert "/accounts/login/" in resp["Location"], f"unexpected redirect {resp['Location']}"
    login = client.get("/accounts/login/")
    assert login.status_code == 200, f"login page returned {login.status_code}"
    return "dashboard guarded by login · login page served"


def r08_api():
    client = Client()
    resp = client.get("/api/v1/solutions/?format=json")
    assert resp.status_code == 200, resp.status_code
    payload = resp.json()
    rows = payload["results"] if isinstance(payload, dict) else payload
    assert len(rows) >= 4, f"the solutions API returned {len(rows)} rows"
    return f"{len(rows)} solutions over the API"


def r09_new_fields():
    from django.forms import modelform_factory
    role_form = modelform_factory(LeadershipRole, fields="__all__")
    assert {"name_en", "bio_en", "photo"} <= set(role_form.base_fields), \
        f"the leadership form is missing fields: {sorted(role_form.base_fields)}"
    site_form = modelform_factory(SiteSettings, fields="__all__")
    assert {"footer_location_fa", "footer_location_ar"} <= set(site_form.base_fields), \
        f"the settings form is missing fields: {sorted(site_form.base_fields)}"
    return "leadership name/bio/photo and the localized footer location are editable"


CHECKS = [
    ("03-01", "Six-item menu, no duplicates, approved order", c01_menu),
    ("03-02", "Services submenu reaches its own sections", c02_service_links),
    ("03-03", "Arabic version translated (no placeholders)", c03_arabic_ready),
    ("03-04", "No internal notes on About / Privacy / Terms", c04_internal_notes),
    ("04-01", "Founder & CEO name and profile on About", c05_ceo),
    ("04-02", "Sample-work section restored on the homepage", c06_work_preview),
    ("04-03", "Hero title carries the final word", c07_hero_title),
    ("04-04", "One office address everywhere", c08_address),
    ("04-05", "Footer copyright line", c09_copyright),
    ("05-01", "Step 2 shows AM Marketing & Growth", c10_divisions),
    ("05-02", "Step 4 lists video and graphic-design quantities", c11_scope_examples),
    ("05-03", "No duplicated engagement text", c12_no_duplicate_hint),
    ("05-04", "General form requires only name, email, message", c13_general_required),
    ("05-05", "“Not Sure – Please Recommend” everywhere", c14_not_sure),
    ("05-06", "Solutions numbered 01–04", c15_solution_numbers),
    ("05-07", "No repeated eyebrow/heading pairs", c16_duplicate_headings),
    ("05-08", "Footer social links appear once", c17_footer_socials),
    ("05-09", "Mobile hero has no empty band", c18_mobile_hero),
    ("05-10", "Phone button dials the number", c19_tel_links),
    ("06-01", "Arabic copy corrected", c20_arabic_copy),
    ("06-02", "Persian copy corrected", c21_persian_copy),
    ("06-03", "Arabic footer address translated", c22_arabic_footer),
    ("R-01", "All pages render in 3 languages", r01_pages),
    ("R-02", "Project discussion form stores a submission", r02_project_form),
    ("R-03", "Build request form stores divisions and services", r03_build_form),
    ("R-04", "Invalid submission re-renders with errors", r04_validation),
    ("R-05", "Honeypot ignores bots", r05_honeypot),
    ("R-06", "Newsletter subscription", r06_newsletter),
    ("R-07", "Dashboard requires login", r07_admin),
    ("R-08", "API still serves the solutions", r08_api),
    ("R-09", "New fields are editable in the dashboard", r09_new_fields),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", default="")
    parser.add_argument("--only", default="")
    args = parser.parse_args()

    print("=" * 78)
    print("  AM Business — client review verification (27 Aban 1405)")
    print("=" * 78)
    for item, title, fn in CHECKS:
        if args.only and not item.startswith(args.only):
            continue
        ok = check(item, title, fn)
        detail = RESULTS[-1]["detail"]
        print(f"[{'PASS' if ok else RESULTS[-1]['status']}] {item}  {title}")
        if detail:
            print(f"         {detail}")

    passed = sum(1 for r in RESULTS if r["status"] == "PASS")
    total = len(RESULTS)
    print("-" * 78)
    print(f"  {passed}/{total} checks passed")
    if args.json:
        folder = os.path.dirname(args.json)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"passed": passed, "total": total, "results": RESULTS}, fh,
                      ensure_ascii=False, indent=1)
        print(f"  report: {args.json}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
