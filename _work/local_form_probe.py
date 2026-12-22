"""Live local HTTP probe of the three contact routes."""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")

import django
django.setup()

from django.test import Client
from core.models import InquirySubmission

BASE = "http://127.0.0.1:8000"


def csrf(client, path):
    r = client.get(path)
    token = client.cookies.get("csrftoken")
    return r, token.value if token else ""


def main():
    client = Client(enforce_csrf_checks=True)
    results = []

    # Invalid general contact
    page, token = csrf(client, "/contact/?lang=en")
    r = client.post("/contact/submit/general-contact/", {
        "csrfmiddlewaretoken": token,
        "general-name": "",
        "general-email": "bad",
        "general-message": "",
        "general-consent": "",
        "general-website_url": "",
    })
    results.append(("invalid general", r.status_code, InquirySubmission.objects.count()))

    # Valid project discussion from a solution CTA
    client.get("/solutions/?utm_source=linkedin&utm_medium=social&utm_campaign=am_launch")
    page, token = csrf(client, "/contact/?cta=solutions-launch&solution=launch")
    r = client.post("/contact/submit/project-discussion/", {
        "csrfmiddlewaretoken": token,
        "project-name": "Launch Lead",
        "project-company": "Launch Co",
        "project-email": "launch.lead@example.com",
        "project-country_code": "+968",
        "project-phone": "94111222",
        "project-country": "Oman",
        "project-goal": "We want to launch in Oman.",
        "project-needs": "market_entry",
        "project-consent": "on",
        "project-website_url": "",
        "project-cta_id": "solutions-launch",
        "project-selected_solution": "launch",
        "project-source_page": "/solutions/",
    })
    obj = InquirySubmission.objects.filter(email="launch.lead@example.com").first()
    results.append(("project store", r.status_code, getattr(obj, "submission_id", None),
                    getattr(obj, "cta_id", None), getattr(obj, "selected_solution", None),
                    getattr(obj, "utm_source", None), getattr(obj, "language", None)))

    # Duplicate
    page, token = csrf(client, "/contact/")
    r = client.post("/contact/submit/project-discussion/", {
        "csrfmiddlewaretoken": token,
        "project-name": "Launch Lead",
        "project-company": "Launch Co",
        "project-email": "launch.lead@example.com",
        "project-country_code": "+968",
        "project-phone": "94111222",
        "project-country": "Oman",
        "project-goal": "We want to launch in Oman.",
        "project-needs": "market_entry",
        "project-consent": "on",
        "project-website_url": "",
    })
    results.append(("duplicate", r.status_code,
                    InquirySubmission.objects.filter(email="launch.lead@example.com").count()))

    # Build request
    page, token = csrf(client, "/contact/")
    r = client.post("/contact/submit/build-request/", {
        "csrfmiddlewaretoken": token,
        "build-engagement": "one_time",
        "build-divisions": ["creative", "digital"],
        "build-services": ["ai_video", "website"],
        "build-scope": "AI video x1, landing page",
        "build-name": "Build Lead",
        "build-company": "Build Co",
        "build-email": "build.lead@example.com",
        "build-country_code": "+968",
        "build-phone": "94333444",
        "build-country": "Oman",
        "build-consent": "on",
        "build-website_url": "",
    })
    obj = InquirySubmission.objects.filter(email="build.lead@example.com").first()
    results.append(("build store", r.status_code, getattr(obj, "services", None),
                    getattr(obj, "scope", None)))

    # General valid
    page, token = csrf(client, "/contact/")
    r = client.post("/contact/submit/general-contact/", {
        "csrfmiddlewaretoken": token,
        "general-name": "General Lead",
        "general-email": "general.lead@example.com",
        "general-message": "Please send the profile.",
        "general-consent": "on",
        "general-website_url": "",
    })
    obj = InquirySubmission.objects.filter(email="general.lead@example.com").first()
    results.append(("general store", r.status_code, getattr(obj, "form_type", None),
                    getattr(obj, "company", None)))

    # Honeypot
    page, token = csrf(client, "/contact/")
    before = InquirySubmission.objects.count()
    r = client.post("/contact/submit/general-contact/", {
        "csrfmiddlewaretoken": token,
        "general-name": "Bot",
        "general-email": "bot@example.com",
        "general-message": "spam",
        "general-consent": "on",
        "general-website_url": "http://spam.example",
    })
    results.append(("honeypot", r.status_code, InquirySubmission.objects.count() - before))

    for row in results:
        print(row)

    # cleanup probe rows
    InquirySubmission.objects.filter(email__in=[
        "launch.lead@example.com", "build.lead@example.com",
        "general.lead@example.com", "bot@example.com",
    ]).delete()
    print("cleaned")


if __name__ == "__main__":
    main()
