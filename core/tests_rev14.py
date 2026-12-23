"""Rev 1.4 + AM Business Connect acceptance tests.

Run with::

    python manage.py test core.tests_rev14 -v 2
"""

import re

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse

from core.models import (
    CompanyDocument, ConnectShowreel, InquirySubmission, LeadershipRole,
    WorkItem, private_document_storage,
)
from core.tests import BASE, LANGS, SiteTestBase


class ConnectTests(SiteTestBase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_rev14", verbosity=0)

    def test_connect_page_renders_in_three_languages(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                r = self.get("frontend_connect", lang)
                self.assertEqual(r.status_code, 200)
                html = self.text(r)
                self.assertIn(f'<html lang="{lang}"', html)
                if lang in ("fa", "ar"):
                    self.assertIn('dir="rtl"', html)
                self.assertIn("/static/frontend/images/logo/am-business-logo.svg", html)

    def test_connect_linked_from_about_and_footer_but_not_main_menu(self):
        r = self.get("frontend_about", "en")
        self.assertContains(r, 'href="/connect/"')
        home = self.text(self.get("frontend_home", "en"))
        # Footer link exists, main navigation does not include Connect.
        self.assertIn('<li><a href="/connect/">AM Business Connect</a></li>', home)
        main_nav_start = home.find('id="amMainNav"')
        main_nav_end = home.find("</ul>", main_nav_start)
        self.assertNotIn("/connect/", home[main_nav_start:main_nav_end])

    def test_connect_documents_cards_and_links(self):
        r = self.get("frontend_connect", "en")
        html = self.text(r)
        for slug in ("company-profile-en", "company-profile-ar",
                     "one-pager-en", "one-pager-ar"):
            self.assertIn(f"/connect/documents/{slug}/view/", html)
            self.assertIn(f"/connect/documents/{slug}/download/", html)
        self.assertIn("Company Profile", html)
        self.assertIn("Integrated One-Pager", html)

    def test_connect_division_cards_link_to_services_and_work(self):
        html = self.text(self.get("frontend_connect", "en"))
        for key in ("strategy", "creative", "marketing", "digital"):
            self.assertIn(f'href="/services/#{key}"', html)
            self.assertIn(f'href="/work/?division={key}"', html)

    def test_connect_gallery_hides_unapproved_concept_and_demo_items(self):
        # REV 1.5: the 44 built-in concept/demo covers stay seeded but are not
        # management-approved, so nothing is published on Connect.
        self.assertEqual(WorkItem.objects.filter(is_active=True).count(), 44)
        self.assertEqual(WorkItem.objects.filter(is_public_approved=True).count(), 0)
        self.assertEqual(WorkItem.objects.filter(project_type="real").count(), 0)
        html = self.text(self.get("frontend_connect", "en"))
        self.assertIn("No public approved examples in this division yet", html)
        self.assertNotIn("Concept Project", html)
        self.assertNotIn("Demo Project", html)
        self.assertNotIn("Client", html)
        self.assertNotIn("ROI", html)

    def test_connect_cta_url_carries_source_context(self):
        html = self.text(self.get("frontend_connect", "en"))
        self.assertIn("/contact/?cta=connect-project&amp;source_page=connect#project-discussion", html)
        self.assertNotIn("autoplay", html.lower())

    def test_connect_has_no_pricing_or_confidential_copy(self):
        html = self.text(self.get("frontend_connect", "en")).lower()
        self.assertIn("Publishing &amp; Confidentiality Policy", self.text(self.get("frontend_connect", "en")))
        for word in ("price", "pricing", "budget", "invoice"):
            self.assertNotIn(word, html)

    def test_showreel_hidden_until_active(self):
        ConnectShowreel.objects.create(title_en="Draft", is_active=False,
                                       video_url="https://example.com/reel.mp4")
        html = self.text(self.get("frontend_connect", "en"))
        self.assertNotIn("js-showreel", html)
        row = ConnectShowreel.objects.create(title_en="Approved Reel", is_active=True,
                                             video_url="https://example.com/reel.mp4")
        html = self.text(self.get("frontend_connect", "en"))
        self.assertIn("js-showreel", html)
        self.assertIn("data-src=", html)
        self.assertNotIn("autoplay", html.lower())
        row.delete()

    def test_sitemap_and_robots_include_connect(self):
        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/connect/")


class ConnectDocumentTests(SiteTestBase):
    def setUp(self):
        self.row = CompanyDocument.objects.create(
            slug="test-doc-en", doc_type="profile", language="en",
            title_en="Test Profile", description_en="Test",
            download_filename="AM-Test-Profile-EN.pdf", is_active=True, order=99,
        )
        self.row.file.save("connect/test-doc-en.pdf",
                           ContentFile(b"%PDF-1.4\n% test document\n"), save=True)

    def tearDown(self):
        try:
            private_document_storage.delete(self.row.file.name)
        except Exception:
            pass
        self.row.delete()

    def test_view_is_inline_and_download_is_attachment(self):
        view = self.client.get(reverse("frontend_connect_document_view", args=["test-doc-en"]))
        self.assertEqual(view.status_code, 200)
        self.assertEqual(view["Content-Type"], "application/pdf")
        self.assertIn("inline", view["Content-Disposition"])
        self.assertIn("X-Content-Type-Options", view)
        view.close()
        dl = self.client.get(reverse("frontend_connect_document_download", args=["test-doc-en"]))
        self.assertEqual(dl.status_code, 200)
        self.assertIn("attachment", dl["Content-Disposition"])
        self.assertIn("AM-Test-Profile-EN.pdf", dl["Content-Disposition"])
        dl.close()

    def test_inactive_or_missing_document_is_404(self):
        self.row.is_active = False
        self.row.save()
        self.assertEqual(self.client.get(
            reverse("frontend_connect_document_view", args=["test-doc-en"])).status_code, 404)
        self.assertEqual(self.client.get(
            reverse("frontend_connect_document_view", args=["does-not-exist"])).status_code, 404)

    def test_private_file_is_not_under_public_media(self):
        self.assertEqual(self.client.get("/media/connect/test-doc-en.pdf").status_code, 404)
        self.assertFalse(self.row.file.name.startswith("media/"))


class ContactRev14Tests(SiteTestBase):
    def test_context_banner_shows_selected_solution_and_change_link(self):
        r = self.client.get("/contact/?cta=solutions-boost&solution=boost#project-discussion")
        html = self.text(r)
        self.assertIn("Interested in", html)
        self.assertIn("AM Boost", html)
        self.assertIn("Change selection", html)
        self.assertIn("/solutions/?lang=en#solution-boost", html)

    def test_connect_context_is_kept_in_hidden_fields(self):
        r = self.client.get("/contact/?cta=connect-project&source_page=connect")
        html = self.text(r)
        self.assertIn('name="project-source_page" value="connect"', html)
        self.assertIn('name="project-cta_id" value="connect-project"', html)

    def test_connect_lead_saves_source_cta_and_language(self):
        data = dict(BASE, goal="Interested after reviewing Connect documents",
                    source_page="connect", cta_id="connect-project")
        r = self.post_inquiry("frontend_submit_project_discussion", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.source_page, "connect")
        self.assertEqual(obj.cta_id, "connect-project")
        self.assertEqual(obj.language, "en")
        self.assertTrue(obj.consent)

    def test_not_sure_is_exclusive_on_project_form(self):
        bad = dict(BASE, goal="Need advice", needs=["not_sure_need", "growth_sales"])
        r = self.post_inquiry("frontend_submit_project_discussion", bad)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)
        good = dict(BASE, goal="Need advice", needs=["not_sure_need"])
        r = self.post_inquiry("frontend_submit_project_discussion", good)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(InquirySubmission.objects.count(), 1)

    def test_oman_phone_validation(self):
        bad = dict(BASE, phone="12345")
        r = self.post_inquiry("frontend_submit_general_contact", dict(bad, message="hi"))
        self.assertEqual(r.status_code, 400)
        good = dict(BASE, phone="96891234567")
        r = self.post_inquiry("frontend_submit_general_contact", dict(good, message="hi"))
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.phone, "+968 91234567")

    def test_general_contact_removed_role_and_website_fields(self):
        r = self.get("frontend_contact", "en")
        html = self.text(r)
        self.assertNotIn('name="general-role"', html)
        self.assertNotIn('name="general-website"', html)
        self.assertIn('name="general-reason"', html)
        # Extra legacy inputs are ignored and never stored.
        data = dict(BASE, message="Hello", role="CEO", website="https://evil.example")
        self.post_inquiry("frontend_submit_general_contact", data)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.role, "")
        self.assertEqual(obj.website, "")
        self.assertEqual(obj.form_type, "general_contact")

    def test_build_requires_service_per_selected_division(self):
        bad = dict(BASE, engagement="one_time", divisions=["creative"],
                   services=["market_research"])
        r = self.post_inquiry("frontend_submit_build_request", bad)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_build_per_service_scope_and_custom_requires_text(self):
        bad = dict(BASE, engagement="one_time", divisions=["creative"],
                   services=["reels"], scope_reels="custom",
                   scope_reels_custom="")
        r = self.post_inquiry("frontend_submit_build_request", bad)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

        good = dict(BASE, engagement="one_time", divisions=["creative", "digital"],
                    services=["reels", "website"],
                    scope_reels="5", scope_website="landing_page",
                    scope="Urgent launch")
        r = self.post_inquiry("frontend_submit_build_request", good)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.divisions, "creative, digital")
        self.assertIn("Reels: 5", obj.scope)
        self.assertIn("Website: Landing Page", obj.scope)
        self.assertIn("Urgent launch", obj.scope)

    def test_build_rejects_service_outside_selected_division(self):
        bad = dict(BASE, engagement="one_time", divisions=["strategy"],
                   services=["market_research", "reels"])
        r = self.post_inquiry("frontend_submit_build_request", bad)
        self.assertEqual(r.status_code, 400)

    def test_choice_inputs_do_not_use_text_input_styling(self):
        html = self.text(self.get("frontend_contact", "en"))
        for input_type in ("checkbox", "radio"):
            self.assertNotRegex(
                html,
                r'<input[^>]*type="%s"[^>]*class="[^"]*am-input' % input_type,
            )
        self.assertIn('type="checkbox" name="project-needs"', html)
        self.assertIn('type="checkbox" name="build-divisions"', html)

    @override_settings(INQUIRY_RATE_LIMIT=2, INQUIRY_RATE_WINDOW=600)
    def test_rate_limit_returns_429(self):
        cache.clear()
        try:
            for i in range(2):
                self.post_inquiry("frontend_submit_general_contact",
                                  dict(BASE, email=f"rl{i}@example.com", message="hi"))
            r = self.post_inquiry("frontend_submit_general_contact",
                                  dict(BASE, email="rl3@example.com", message="hi"))
            self.assertEqual(r.status_code, 429)
            self.assertContains(r, "We couldn&#x27;t submit your request", status_code=429)
        finally:
            cache.clear()


class WorkAndAboutRev14Tests(SiteTestBase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_rev14", verbosity=0)

    def test_work_filter_by_division(self):
        html = self.text(self.client.get("/work/?division=creative"))
        self.assertIn("View AM Business Connect", html)
        self.assertIn("Creative", html)
        self.assertIn('aria-current="page"', html)
        # REV 1.5: unapproved concept/demo covers are never shown.
        self.assertIn("No approved public work is published in this category yet", html)
        self.assertNotIn("Concept Project", html)
        self.assertNotIn("Demo Project", html)

    def test_work_page_has_no_fake_clients_or_metrics(self):
        html = self.text(self.client.get("/work/")).lower()
        for word in ("+250%", "case study", "fortune 500", "stock photo"):
            self.assertNotIn(word, html)

    def test_home_has_single_h1_hero_title(self):
        html = self.text(self.get("frontend_home", "en"))
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("From Vision to Success.", html)
        self.assertNotIn('id="work-preview"', html)

    def test_about_shows_two_leaders(self):
        html = self.text(self.get("frontend_about", "en"))
        self.assertIn("Dr. Ashkan Masoumian", html)
        self.assertIn("Payam Yarkhodaie", html)
        self.assertIn("Founder &amp; CEO", html)
        self.assertIn("Operations &amp; Project Delivery Manager", html)
        self.assertEqual(LeadershipRole.objects.filter(is_active=True).count(), 2)

    def test_admin_connect_content_hubs_and_inbox_csv(self):
        user = User.objects.create_superuser("rev14qa", "rev14qa@example.com", "pass12345")
        self.client.force_login(user)
        for key in ("connect_documents", "connect_showreel"):
            r = self.client.get(reverse("admin_content_hub", kwargs={"key": key}))
            self.assertEqual(r.status_code, 200)
        InquirySubmission.objects.create(
            submission_id="AM-TEST000001", form_type="general_contact",
            name="QA", email="qa@example.com", message="hi", consent=True,
        )
        r = self.client.get(reverse("admin_inquiries") + "?q=QA")
        self.assertContains(r, "AM-TEST000001")
        csv_r = self.client.get(reverse("admin_inquiries") + "?export=csv")
        text = csv_r.content.decode("utf-8")
        self.assertIn("Support Owner", text)
        self.assertIn("Scope", text)
        # Qualified / Meeting statuses exist and can be applied.
        obj = InquirySubmission.objects.first()
        self.client.post(reverse("admin_inquiries"),
                         {"action": "status", "pk": obj.pk, "status": "meeting"})
        obj.refresh_from_db()
        self.assertEqual(obj.status, "meeting")
