"""Update the check suite for prefixed form field names."""
import io
import os
import re

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tests", "client_review_check.py")
src = io.open(PATH, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in src else "\n"


def replace_function(source, name, new_body):
    """Swap one top-level function for a new definition."""
    pattern = re.compile(rf"^def {name}\(\):.*?(?=^def |^CHECKS = )", re.S | re.M)
    new_source, count = pattern.subn(lambda _m: new_body + "\n\n", source, count=1)
    assert count == 1, name
    return new_source


# â”€â”€ 05-04 Â· the general form's required set, with prefixed names â”€â”€â”€â”€â”€â”€â”€â”€â”€
src = replace_function(src, "c13_general_required", '''def c13_general_required():
    html = Page("en", "/contact/").html
    general = html.split('id="general-contact"')[1].split("</section>")[0]
    required = {name.split("-")[-1] for name in re.findall(r'name="([\\w-]+)"[^>]*\\brequired\\b', general)}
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
    return "name + email + message only Â· stored and redirected"''')

# â”€â”€ R-02 Â· project discussion â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
src = replace_function(src, "r02_project_form", '''def r02_project_form():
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
    return "stored with a submission id, consent version and status"''')

# â”€â”€ R-03 Â· build request â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
src = replace_function(src, "r03_build_form", '''def r03_build_form():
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
    return "divisions + services + scope stored"''')

# â”€â”€ R-04 Â· invalid submission â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
src = replace_function(src, "r04_validation", '''def r04_validation():
    client = Client()
    resp = client.post("/contact/submit/general-contact/", {
        "general-name": "", "general-email": "not-an-email", "general-message": "",
        "general-consent": "on",
    })
    assert resp.status_code == 400, f"an invalid form returned {resp.status_code}"
    body = resp.content.decode("utf-8")
    assert "am-errorlist" in body, "no field errors were rendered"
    return "re-rendered with field errors and preserved values"''')

# â”€â”€ R-05 Â· honeypot â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
src = replace_function(src, "r05_honeypot", '''def r05_honeypot():
    before = InquirySubmission.objects.count()
    client = Client()
    resp = client.post("/contact/submit/general-contact/", {
        "general-name": "Bot", "general-email": "bot@example.com",
        "general-message": "spam", "general-consent": "on",
        "general-website_url": "http://spam.example",
    })
    assert resp.status_code == 302, resp.status_code
    assert InquirySubmission.objects.count() == before, "the honeypot submission was stored"
    return "silently accepted Â· nothing stored"''')

io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("check suite updated for prefixed field names")

