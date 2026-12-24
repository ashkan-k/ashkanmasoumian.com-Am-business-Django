"""REV 1.5 pre-launch audit acceptance tests.

Run with::

    python manage.py test core.tests_rev15 -v 2
"""

import re
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse

from core.models import (
    CompanyDocument, InquirySubmission, SiteSettings, WorkItem,
    private_document_storage,
)
from core.tests import BASE, LANGS, SiteTestBase


def build_base(**extra):
    data = dict(BASE, engagement="one_time", divisions=["creative"],
                services=["reels"], scope_reels="5", scope="Launch campaign",
                timeline="one_month")
    data.update(extra)
    return data


class Rev15SeedTests(SiteTestBase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_rev14", verbosity=0)

    def test_seed_sets_official_channels_and_retires_gallery(self):
        site = SiteSettings.objects.first()
        self.assertEqual(site.notify_email, "info@ambusinessintl.com")
        self.assertEqual(site.official_website, "https://ambusinessintl.com")
        self.assertEqual(WorkItem.objects.count(), 0)
        self.assertEqual(WorkItem.objects.filter(is_public_approved=True).count(), 0)

    def test_seed_removes_legacy_concept_covers_but_keeps_real_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            work.mkdir()
            (work / "concept-strategy-01.svg").write_text("<svg/>", encoding="utf-8")
            (work / "real-project.jpg").write_bytes(b"jpg")
            WorkItem.objects.create(
                title_en="GCC Market Entry Framework", project_type="concept",
                division="strategy", image="work/concept-strategy-01.svg",
            )
            real = WorkItem.objects.create(
                title_en="Real Approved Project", project_type="real",
                division="creative", image="work/real-project.jpg",
                is_public_approved=True, year=2026,
            )
            with override_settings(MEDIA_ROOT=tmp):
                call_command("seed_rev14", verbosity=0)
            self.assertFalse((work / "concept-strategy-01.svg").exists())
            self.assertTrue((work / "real-project.jpg").exists())
            self.assertFalse(WorkItem.objects.filter(title_en="GCC Market Entry Framework").exists())
            real.refresh_from_db()
            self.assertTrue(real.is_public_approved)
            self.assertEqual(real.year, 2026)

    def test_seed_does_not_overwrite_management_verdicts(self):
        row = WorkItem.objects.create(
            title_en="Real Approved Project", project_type="real",
            division="creative", image="work/real-approved.jpg",
            is_public_approved=True, year=2026,
        )
        call_command("seed_rev14", verbosity=0)
        row.refresh_from_db()
        self.assertTrue(row.is_public_approved)
        self.assertEqual(row.year, 2026)

    def test_connect_shows_official_channels(self):
        html = self.text(self.get("frontend_connect", "en"))
        self.assertIn("info@ambusinessintl.com", html)
        self.assertIn("https://ambusinessintl.com", html)
        self.assertIn("wa.me", html)
        self.assertIn("instagram.com/ambusinessintl", html)
        self.assertIn("linkedin.com/showcase/ambusinessintl", html)


class Rev15ContactTests(SiteTestBase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_rev14", verbosity=0)

    def test_iran_country_code_accepted(self):
        data = dict(BASE, country_code="+98", phone="9123456789",
                    message="Hello from Tehran")
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.phone, "+98 9123456789")

    def test_invalid_phone_and_email_create_no_record(self):
        bad_phone = dict(BASE, phone="12ab", message="hi")
        self.assertEqual(self.post_inquiry(
            "frontend_submit_general_contact", bad_phone).status_code, 400)
        bad_email = dict(BASE, email="not-an-email", message="hi")
        self.assertEqual(self.post_inquiry(
            "frontend_submit_general_contact", bad_email).status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_general_lead_saves_privacy_version_language_context(self):
        data = dict(BASE, message="Question", reason="partnership",
                    source_page="connect", cta_id="connect-project")
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.privacy_version, "v1.5")
        self.assertEqual(obj.language, "en")
        self.assertEqual(obj.source_page, "connect")

    def test_build_lead_saves_structured_scope_and_selected_division(self):
        data = build_base(divisions=["creative", "digital"],
                          services=["reels", "website"],
                          scope_reels="5", scope_website="landing_page",
                          selected_division="creative")
        r = self.post_inquiry("frontend_submit_build_request", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.selected_division, "creative")
        self.assertEqual(len(obj.scope_items), 2)
        self.assertEqual(obj.scope_items[0]["display"], "5")
        self.assertEqual(obj.scope_items[1]["display"], "Landing Page")
        self.assertIn("Reels: 5", obj.scope)
        self.assertTrue(obj.notification_sent or obj.notification_error != "")

    def test_build_custom_scope_is_stored_as_text(self):
        data = build_base(services=["reels"], scope_reels="custom",
                          scope_reels_custom="  12 short vertical clips  ")
        r = self.post_inquiry("frontend_submit_build_request", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.scope_items[0]["display"], "12 short vertical clips")
        self.assertIn("Reels: 12 short vertical clips", obj.scope)

    def test_project_lead_in_persian_stores_language(self):
        self.set_lang("fa")
        data = dict(BASE, goal="ورود به بازار عمان", needs=["market_entry"],
                    engagement="one_time", timeline="one_month")
        r = self.post_inquiry("frontend_submit_project_discussion", data)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(InquirySubmission.objects.get().language, "fa")

    def test_localized_validation_errors_render_in_persian(self):
        self.set_lang("fa")
        data = dict(BASE, goal="", needs=[])
        r = self.post_inquiry("frontend_submit_project_discussion", data)
        self.assertEqual(r.status_code, 400)
        html = self.text(r)
        self.assertTrue(any(ch in html for ch in "این لطفاً الزامی"))
        self.assertNotIn("This field is required", html)

    def test_duplicate_submit_creates_one_record(self):
        data = dict(BASE, message="Same message")
        self.post_inquiry("frontend_submit_general_contact", data)
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 302)
        self.assertIn("sent=1", r["Location"])
        self.assertEqual(InquirySubmission.objects.count(), 1)
        self.assertEqual(InquirySubmission.objects.get().submission_id,
                         r["Location"].split("ref=")[1])

    def test_honeypot_silently_drops_without_record(self):
        r = self.post_inquiry("frontend_submit_general_contact",
                              dict(BASE, message="spam", website_url="http://bot"))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_notification_goes_to_owner_managers_and_includes_scope(self):
        with override_settings(INQUIRY_MANAGER_EMAILS="ops@example.com"):
            mail.outbox.clear()
            r = self.post_inquiry("frontend_submit_build_request", build_base())
        self.assertEqual(r.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertIn("info@ambusinessintl.com", msg.to)
        self.assertIn("ops@example.com", msg.to)
        self.assertEqual(msg.reply_to, ["qa@example.com"])
        self.assertIn("Reels: 5", msg.body)
        self.assertIn("Reference / Lead ID:", msg.body)
        obj = InquirySubmission.objects.get()
        self.assertTrue(obj.notification_sent)

    def test_notification_failure_keeps_lead_and_banner_reports_it(self):
        with patch("django.core.mail.EmailMessage.send", side_effect=RuntimeError("smtp down")):
            r = self.post_inquiry("frontend_submit_general_contact",
                                  dict(BASE, message="Need help"))
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertFalse(obj.notification_sent)
        self.assertIn("smtp down", obj.notification_error)
        page = self.client.get(r["Location"])
        html = self.text(page)
        self.assertIn(obj.submission_id, html)
        self.assertNotIn("qa@example.com", html)
        self.assertNotIn("qa@example.com", r["Location"])

    def test_success_banner_masks_email_and_shows_lead_id(self):
        r = self.post_inquiry("frontend_submit_general_contact",
                              dict(BASE, message="Hello"))
        obj = InquirySubmission.objects.get()
        page = self.client.get(r["Location"])
        html = self.text(page)
        self.assertIn(obj.submission_id, html)
        self.assertIn("q***@example.com", html)
        self.assertNotIn("qa@example.com", r["Location"])

    def test_admin_detail_csv_and_resend(self):
        user = User.objects.create_superuser("rev15qa", "r15@example.com", "pass12345")
        self.client.force_login(user)
        self.post_inquiry("frontend_submit_build_request", build_base())
        obj = InquirySubmission.objects.get()
        detail = self.client.get(reverse("admin_inquiry_detail", args=[obj.pk]))
        self.assertContains(detail, "Reels: 5")
        csv_r = self.client.get(reverse("admin_inquiries") + "?export=csv")
        text = csv_r.content.decode("utf-8")
        self.assertIn("Reels: 5", text)
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            mail.outbox.clear()
            r = self.client.post(reverse("admin_inquiry_detail", args=[obj.pk]),
                                 {"action": "resend_notification"})
            self.assertEqual(r.status_code, 302)
            self.assertEqual(len(mail.outbox), 1)
        obj.refresh_from_db()
        self.assertTrue(obj.notification_sent)
        self.assertEqual(obj.notification_error, "")

    def test_division_query_preselects_build_form(self):
        html = self.text(self.client.get("/services/"))
        self.assertIn("/contact/?cta=services-creative&amp;division=creative#build-request", html)
        page = self.text(self.client.get("/contact/?division=creative#build-request"))
        self.assertRegex(page, r'value="creative"[^>]*checked|checked[^>]*value="creative"')
        self.assertIn("Creative", page)


class Rev15VisibilityTests(SiteTestBase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_rev14", verbosity=0)

    def _approved(self, **extra):
        data = dict(
            title_en="Real Approved Project",
            description_en="Approved real engagement",
            division="creative",
            category="brand",
            project_type="real",
            access_level="public",
            output_type="image",
            image="frontend/images/work/gallery-01-cover.jpg",
            is_active=True,
            is_public_approved=True,
            year=2026,
            order=10,
        )
        data.update(extra)
        return WorkItem.objects.create(**data)

    def test_approved_public_item_appears_on_home_work_connect(self):
        row = self._approved()
        row.deliverables_en = "Launch plan, Media kit"
        row.save()
        for url in ("/", "/work/", "/work/?division=%s" % row.division, "/connect/"):
            html = self.text(self.client.get(url))
            self.assertIn(row.title_en, html, url)
            self.assertNotIn("Concept Project", html)
        home = self.text(self.client.get("/"))
        self.assertIn("2026", home)
        work = self.text(self.client.get("/work/"))
        self.assertIn("Launch plan, Media kit", work)

    def test_private_or_outputless_items_stay_hidden(self):
        self._approved(access_level="private")
        for url in ("/", "/work/", "/connect/"):
            self.assertNotIn("Concept Project", self.text(self.client.get(url)))
        row = WorkItem.objects.filter(is_public_approved=True).first()
        row.access_level = "public"
        row.image = ""
        row.save()
        for url in ("/", "/work/", "/connect/"):
            self.assertNotIn(row.title_en, self.text(self.client.get(url)))

    def test_inactive_item_stays_hidden(self):
        row = self._approved(is_active=False)
        self.assertNotIn(row.title_en, self.text(self.client.get("/work/")))
        self.assertNotIn(row.title_en, self.text(self.client.get("/connect/")))

    def test_admin_can_toggle_approval(self):
        row = self._approved()
        user = User.objects.create_superuser("rev15adm", "a@example.com", "pass12345")
        self.client.force_login(user)
        r = self.client.get(reverse("admin_content_hub", kwargs={"key": "work"}))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "is_public_approved")
        adm = self.client.get("/admin/core/workitem/")
        self.assertEqual(adm.status_code, 200)
        self.assertContains(adm, 'name="form-0-is_public_approved"')


class Rev15ContentTests(SiteTestBase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_rev14", verbosity=0)

    def test_all_pages_render_trilingual_with_rev15_assets(self):
        for lang in LANGS:
            for name in ("frontend_home", "frontend_about", "frontend_services",
                         "frontend_solutions", "frontend_work", "frontend_connect",
                         "frontend_contact"):
                with self.subTest(lang=lang, page=name):
                    html = self.text(self.get(name, lang))
                    self.assertIn("rev15.css", html)
                    self.assertIn("favicon.svg", html)
                    if lang in ("fa", "ar"):
                        self.assertIn('dir="rtl"', html)
                    for key in ("connect.docs_title", "contact.lead_success"):
                        self.assertNotIn(key, html)

    def test_home_visual_family_and_readable_hero_meta(self):
        html = self.text(self.get("frontend_home", "en"))
        for image in ("as01.webp", "as02.webp", "as03.webp", "as04.webp",
                      "as05.webp", "as06.webp", "as07.webp", "as08.webp",
                      "as09.webp", "as10.webp"):
            self.assertIn(f"frontend/images/rev14/{image}", html)
        self.assertNotIn("am-split__media--placeholder", html)
        css = (Path(settings.BASE_DIR) / "static" / "frontend" / "css" / "rev15.css").read_text(encoding="utf-8")
        self.assertIn(".am-hero .am-hero__meta-item", css)
        self.assertIn("color: #F3EEE5", css)
        self.assertIn("Montserrat", (Path(settings.BASE_DIR) / "static" / "frontend" / "css" / "theme.css").read_text(encoding="utf-8"))

    def test_about_has_no_monogram_letters_and_has_placeholder(self):
        html = self.text(self.get("frontend_about", "en"))
        self.assertNotIn("am-leader__monogram", html.split("</style>")[-1])
        self.assertIn("am-leader__placeholder", html)

    def test_gcc_map_shows_oman_and_muscat(self):
        html = self.text(self.get("frontend_about", "en"))
        self.assertIn("Sultanate of Oman", html)
        self.assertIn("Muscat", html)
        self.assertIn("Stylised GCC map", html)
        fa = self.text(self.get("frontend_about", "fa"))
        self.assertIn("مسقط", fa)

    def test_solutions_compare_ctas(self):
        html = self.text(self.get("frontend_solutions", "en"))
        self.assertIn("/contact/?cta=solutions-compare&source_page=solutions#build-request", html)
        self.assertIn("/contact/?cta=solutions-compare&source_page=solutions#project-discussion", html)
        self.assertIn("am-compare__action", html)

    def test_contact_has_wave_5_and_mobile_flexible_form(self):
        html = self.text(self.get("frontend_contact", "en"))
        self.assertIn('id="projectForm"', html)
        self.assertIn('data-msg-required=', html)
        self.assertIn("rev15.css", html)

    def test_forms_js_localized_messages_and_drafts(self):
        r = self.client.get("/contact/")
        self.assertContains(r, "forms.js?v=2")
        fa = self.client.get("/contact/?lang=fa")
        html = self.text(fa)
        self.assertIn("data-msg-required=", html)
        self.assertNotIn('data-msg-required="This field is required."', html)


class Rev15DocumentsTests(SiteTestBase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_rev14", verbosity=0)

    def test_seeded_connect_documents_exist_and_are_private(self):
        rows = CompanyDocument.objects.filter(is_active=True)
        self.assertEqual(rows.count(), 4)
        for row in rows:
            self.assertTrue(row.file.name.startswith("connect/"))
        self.assertEqual(self.client.get("/media/connect/company-profile-en.pdf").status_code, 404)

    def test_document_headers_and_languages(self):
        row = CompanyDocument.objects.filter(slug="company-profile-ar").first()
        v = self.client.get(reverse("frontend_connect_document_view", args=[row.slug]))
        self.assertEqual(v.status_code, 200)
        self.assertEqual(v["Content-Type"], "application/pdf")
        self.assertIn("inline", v["Content-Disposition"])
        v.close()
        d = self.client.get(reverse("frontend_connect_document_download", args=[row.slug]))
        self.assertIn("attachment", d["Content-Disposition"])
        d.close()

    def test_document_generation_command_produces_pdf_pages(self):
        try:
            call_command("make_connect_docs", verbosity=0)
        except Exception as exc:  # pragma: no cover - checked in deploy
            self.fail(f"make_connect_docs failed: {exc}")
        import os
        from django.conf import settings
        base = os.path.join(str(settings.BASE_DIR), "private_documents", "connect")
        expected = {"company-profile-en.pdf": 16, "company-profile-ar.pdf": 16,
                    "one-pager-en.pdf": 1, "one-pager-ar.pdf": 1}
        for name, pages in expected.items():
            with open(os.path.join(base, name), "rb") as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b"%PDF"))
            count = len(re.findall(rb"/Type\s*/Page[^s]", data))
            self.assertEqual(count, pages, name)
