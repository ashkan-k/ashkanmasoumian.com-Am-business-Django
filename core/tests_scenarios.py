"""Real-world scenario tests for the Rev 1.2 English build.

These cases walk the same paths a visitor, a bot, or the sales owner would
take: language switching, CTA routing, the three forms, validation failures,
spam, duplicate retries, CRM recovery, inbox filters and the demo noindex
gate.  Run with::

    python manage.py test core.tests core.tests_scenarios -v 2
"""

from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from core.models import InquirySubmission, SiteSettings
from core.tests import BASE, LANGS, PAGES, SiteTestBase


class PublicJourneyTests(SiteTestBase):
    def test_every_public_page_renders_in_three_languages(self):
        for lang in LANGS:
            for page in PAGES:
                with self.subTest(lang=lang, page=page):
                    r = self.get(page, lang)
                    self.assertEqual(r.status_code, 200)
                    html = self.text(r)
                    self.assertIn(f'<html lang="{lang}"', html)
                    if lang in ("fa", "ar"):
                        self.assertIn('dir="rtl"', html)
                    else:
                        self.assertIn('dir="ltr"', html)

    def test_language_query_switches_the_same_page_and_persists(self):
        r = self.client.get("/about/?lang=fa")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'lang="fa"')
        self.assertContains(r, 'dir="rtl"')
        follow = self.client.get("/services/")
        self.assertContains(follow, 'lang="fa"')

    def test_hreflang_points_at_the_same_page_not_the_switcher(self):
        r = self.get("frontend_about", "en")
        html = self.text(r)
        self.assertIn('hreflang="en"', html)
        self.assertIn("/about/?lang=fa", html)
        self.assertIn("/about/?lang=ar", html)
        self.assertNotIn("/set-language/fa", html)
        self.assertIn('rel="canonical"', html)

    def test_cta_matrix_carries_stable_identifiers(self):
        home = self.text(self.get("frontend_home", "en"))
        self.assertIn("?cta=home-hero#project-discussion", home)
        self.assertIn("?cta=home-scope#build-request", home)
        self.assertIn("?cta=home-final#project-discussion", home)
        self.assertIn("?cta=header#project-discussion", home)

        services = self.text(self.get("frontend_services", "en"))
        self.assertIn("?cta=services-scope#build-request", services)
        self.assertIn("?cta=services-final#project-discussion", services)

        solutions = self.text(self.get("frontend_solutions", "en"))
        for key in ("launch", "boost", "next", "icon"):
            self.assertIn(f"?cta=solutions-{key}&solution={key}#project-discussion", solutions)
            self.assertIn(f'href="#solution-{key}"', solutions)
        self.assertIn("?cta=solutions-discovery#project-discussion", solutions)
        self.assertIn("?cta=solutions-final#project-discussion", solutions)

        about = self.text(self.get("frontend_about", "en"))
        self.assertIn("?cta=about-final#project-discussion", about)
        work = self.text(self.get("frontend_work", "en"))
        self.assertIn("?cta=work-portfolio#project-discussion", work)

    def test_contact_page_no_longer_says_verified(self):
        html = self.text(self.get("frontend_contact", "en"))
        self.assertNotIn("Verified Company Email", html)
        self.assertNotIn("Verified Phone", html)
        self.assertIn("Email", html)
        self.assertIn("Phone / WhatsApp", html)
        self.assertIn("Based In", html)
        self.assertIn("Connect With Us", html)
        self.assertNotIn(">Location<", html)
        self.assertNotIn(">Social<", html)

    def test_approved_english_markers_are_present(self):
        call_command("seed_handoff", verbosity=0)
        home = self.text(self.get("frontend_home", "en"))
        for marker in (
            "From Vision to Success.",
            "Understand &amp; Diagnose",
            "Strategize &amp; Define",
            "Create, Build &amp; Activate",
            "Measure, Improve &amp; Grow",
            "Oman-Based. GCC-Focused.",
        ):
            self.assertIn(marker, home)
        about = self.text(self.get("frontend_about", "en"))
        self.assertIn("Dr. Ashkan Masoumian", about)
        self.assertIn("Leads the strategic direction, growth, major client relationships", about)
        self.assertNotIn("Creative Director", about)


class InquiryScenarioTests(SiteTestBase):
    def _project(self, **extra):
        data = dict(BASE, goal="We are preparing to enter the Oman market.",
                    needs=["market_entry"], engagement="one_time",
                    timeline="one_month")
        data.update(extra)
        return data

    def test_leq01_project_form_from_solution_cta_is_stored(self):
        self.client.get("/solutions/?utm_source=linkedin&utm_medium=social&utm_campaign=am_launch")
        landing = self.client.get("/contact/?cta=solutions-launch&solution=launch")
        self.assertContains(landing, 'name="project-cta_id"')
        self.assertContains(landing, 'value="solutions-launch"')
        self.assertContains(landing, 'value="launch"')

        data = self._project(**{
            "cta_id": "solutions-launch",
            "selected_solution": "launch",
            "source_page": "/solutions/",
        })
        r = self.post_inquiry("frontend_submit_project_discussion", data)
        self.assertEqual(r.status_code, 302)
        self.assertIn("ref=AM-", r["Location"])
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.form_type, "project_discussion")
        self.assertEqual(obj.cta_id, "solutions-launch")
        self.assertEqual(obj.selected_solution, "launch")
        self.assertEqual(obj.language, "en")
        self.assertEqual(obj.utm_source, "linkedin")
        self.assertEqual(obj.utm_campaign, "am_launch")
        self.assertEqual(obj.source_page, "/solutions/")
        self.assertTrue(obj.consent)
        self.assertEqual(obj.status, "new")
        self.assertTrue(obj.submission_id.startswith("AM-"))

        success = self.client.get(r["Location"])
        self.assertContains(success, obj.submission_id)
        self.assertContains(success, "Your request has been received")

    def test_leq02_build_request_single_page_path_stores_scope(self):
        data = dict(BASE, engagement="one_time",
                    divisions=["creative", "digital"],
                    services=["videography", "website"],
                    scope="Photography: Half Day · Website: Landing Page",
                    timeline="flexible")
        r = self.post_inquiry("frontend_submit_build_request", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.form_type, "build_request")
        self.assertIn("creative", obj.divisions)
        self.assertIn("videography", obj.services)
        self.assertIn("website", obj.services)
        self.assertIn("Landing Page", obj.scope)
        html = self.text(self.get("frontend_contact"))
        self.assertNotIn("budget", html.lower())
        self.assertNotIn("price", html.lower())

    def test_leq03_general_contact_optional_fields_may_be_empty(self):
        data = {"name": "Walk-in", "email": "walkin@example.com",
                "message": "Please send the company profile.",
                "consent": "on", "website_url": ""}
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertEqual(obj.form_type, "general_contact")
        self.assertEqual(obj.company, "")
        self.assertEqual(obj.country, "")

    def test_leq04_invalid_email_empty_required_and_missing_consent(self):
        bad_email = self._project(email="not-an-email")
        r = self.post_inquiry("frontend_submit_project_discussion", bad_email)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

        missing = self._project(name="", goal="")
        r = self.post_inquiry("frontend_submit_project_discussion", missing)
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Please review the highlighted fields", status_code=400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

        no_consent = self._project(consent="")
        r = self.post_inquiry("frontend_submit_project_discussion", no_consent)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_leq04_duplicate_click_does_not_create_a_second_row(self):
        data = self._project()
        first = self.post_inquiry("frontend_submit_project_discussion", data)
        self.assertEqual(first.status_code, 302)
        second = self.post_inquiry("frontend_submit_project_discussion", data)
        self.assertEqual(second.status_code, 302)
        self.assertEqual(InquirySubmission.objects.count(), 1)
        follow = self.client.get(second["Location"])
        self.assertContains(follow, "already received")

    def test_leq04_storage_failure_shows_no_fake_success(self):
        data = self._project()
        with patch("core.views_frontend.InquirySubmission.save",
                   side_effect=__import__("django.db", fromlist=["DatabaseError"]).DatabaseError("disk full")):
            r = self.post_inquiry("frontend_submit_project_discussion", data)
        self.assertEqual(r.status_code, 503)
        self.assertContains(r, "submit your request", status_code=503)
        self.assertContains(r, BASE["name"], status_code=503)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_honeypot_and_xss_do_not_leak_or_store_spam(self):
        spam = dict(BASE, message="spam", website_url="http://bot.example")
        r = self.post_inquiry("frontend_submit_general_contact", spam)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(InquirySubmission.objects.count(), 0)

        dirty = self._project(goal="<script>alert(1)</script>Need a market study")
        self.post_inquiry("frontend_submit_project_discussion", dirty)
        obj = InquirySubmission.objects.get()
        self.assertNotIn("<script>", obj.goal)

    def test_notification_is_sent_to_configured_owner_and_marked_sent(self):
        site = SiteSettings.objects.first() or SiteSettings.objects.create()
        site.notify_email = "info@ambusinessintl.com"
        site.save()
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            mail.outbox.clear()
            r = self.post_inquiry("frontend_submit_project_discussion", self._project())
            self.assertEqual(r.status_code, 302)
            self.assertEqual(len(mail.outbox), 1)
            message = mail.outbox[0]
            self.assertIn("info@ambusinessintl.com", message.to)
            self.assertIn("New website inquiry", message.subject)
            self.assertIn("Reference / Lead ID:", message.body)
        obj = InquirySubmission.objects.get()
        self.assertTrue(obj.notification_sent)
        self.assertEqual(obj.notification_error, "")

    def test_notification_failure_is_recorded_and_lead_survives(self):
        site = SiteSettings.objects.first() or SiteSettings.objects.create()
        site.notify_email = "owner@example.com"
        site.save()
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            with patch("django.core.mail.EmailMessage.send", side_effect=RuntimeError("smtp down")):
                r = self.post_inquiry("frontend_submit_project_discussion", self._project())
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get()
        self.assertFalse(obj.notification_sent)
        self.assertIn("smtp down", obj.notification_error)

    def test_source_page_ignores_the_submit_endpoint_after_a_retry(self):
        landing = self.client.get(
            "/contact/?cta=solutions-launch&solution=launch",
            HTTP_REFERER="http://testserver/solutions/",
        )
        self.assertContains(landing, 'value="/solutions/"')
        bad = self.post_inquiry("frontend_submit_general_contact", {
            "name": "", "email": "bad", "message": "", "consent": "",
            "website_url": "", "source_page": "/contact/submit/general-contact/",
            "cta_id": "solutions-launch", "selected_solution": "launch",
        })
        self.assertEqual(bad.status_code, 400)
        good = self.client.post(
            reverse("frontend_submit_general_contact"),
            {
                "general-name": "Retry Lead",
                "general-email": "retry.lead@example.com",
                "general-message": "Please follow up.",
                "general-consent": "on",
                "general-website_url": "",
                "general-source_page": "/contact/submit/general-contact/",
                "general-cta_id": "solutions-launch",
                "general-selected_solution": "launch",
            },
            HTTP_REFERER="http://testserver/contact/submit/general-contact/",
        )
        self.assertEqual(good.status_code, 302)
        obj = InquirySubmission.objects.get(email="retry.lead@example.com")
        self.assertEqual(obj.source_page, "/contact/")
        self.assertEqual(obj.cta_id, "solutions-launch")
        self.assertEqual(obj.selected_solution, "launch")

    def test_forms_work_in_persian_and_arabic(self):
        for lang, marker in (("fa", "نام کامل"), ("ar", "الاسم الكامل")):
            with self.subTest(lang=lang):
                self.set_lang(lang)
                page = self.client.get("/contact/")
                self.assertContains(page, marker)
                data = self._project(email=f"{lang}@example.com",
                                     goal="Need a launch plan")
                r = self.post_inquiry("frontend_submit_project_discussion", data)
                self.assertEqual(r.status_code, 302)
                obj = InquirySubmission.objects.get(email=f"{lang}@example.com")
                self.assertEqual(obj.language, lang)


class InboxAndAccessTests(SiteTestBase):
    def setUp(self):
        super().setUp()
        self.owner = User.objects.create_superuser("owner", "owner@example.com", "pass12345")

    def _store(self, email="lead@example.com"):
        self.post_inquiry("frontend_submit_general_contact",
                          dict(BASE, email=email, message="Need a conversation"))
        return InquirySubmission.objects.get(email=email)

    def test_anonymous_cannot_open_inbox_or_api(self):
        self._store()
        r = self.client.get(reverse("admin_inquiries"))
        self.assertIn(r.status_code, (301, 302))
        r = self.client.get("/api/v1/inquiry-submissions/")
        self.assertEqual(r.status_code, 403)

    def test_owner_can_filter_export_and_advance_the_pipeline(self):
        obj = self._store()
        obj.owner = "Sales Lead"
        obj.save(update_fields=["owner"])
        self.client.force_login(self.owner)

        inbox = self.client.get(reverse("admin_inquiries"))
        self.assertEqual(inbox.status_code, 200)
        self.assertContains(inbox, obj.submission_id)

        filtered = self.client.get(reverse("admin_inquiries"),
                                   {"form": "general_contact", "owner": "Sales"})
        self.assertContains(filtered, obj.submission_id)
        missed = self.client.get(reverse("admin_inquiries"), {"form": "build_request"})
        self.assertNotContains(missed, obj.submission_id)

        csv_response = self.client.get(reverse("admin_inquiries"), {"export": "csv"})
        self.assertEqual(csv_response.status_code, 200)
        self.assertIn("text/csv", csv_response["Content-Type"])
        self.assertIn(obj.submission_id, csv_response.content.decode("utf-8"))

        detail = self.client.get(reverse("admin_inquiry_detail", args=[obj.pk]))
        self.assertContains(detail, "Notification")
        for status in ("in_review", "contacted", "discovery_scope", "proposal", "won"):
            self.client.post(reverse("admin_inquiry_detail", args=[obj.pk]), {
                "status": status, "owner": "Sales Lead", "notes": f"moved to {status}",
                "is_read": "on",
            })
            obj.refresh_from_db()
            self.assertEqual(obj.status, status)

    def test_old_duplicate_outside_the_window_is_accepted(self):
        first = self._store("repeat@example.com")
        InquirySubmission.objects.filter(pk=first.pk).update(
            created_at=timezone.now() - timedelta(minutes=30)
        )
        self.post_inquiry("frontend_submit_general_contact",
                          dict(BASE, email="repeat@example.com",
                               message="Need a conversation"))
        self.assertEqual(InquirySubmission.objects.filter(email="repeat@example.com").count(), 2)


class SeoAndDemoGateTests(SiteTestBase):
    def test_local_host_stays_indexable(self):
        robots = self.client.get("/robots.txt")
        self.assertContains(robots, "Sitemap:")
        home = self.get("frontend_home")
        self.assertContains(home, 'content="index, follow"')

    def test_demo_host_is_excluded_from_indexing(self):
        robots = self.client.get("/robots.txt", HTTP_HOST="am-business-demo.ashkanmasoumian.com")
        self.assertContains(robots, "Disallow: /")
        self.assertNotContains(robots, "Sitemap:")
        home = self.client.get("/", HTTP_HOST="am-business-demo.ashkanmasoumian.com")
        self.assertContains(home, 'content="noindex, nofollow"')

    def test_sitemap_lists_the_eight_public_routes(self):
        xml = self.client.get("/sitemap.xml").content.decode("utf-8")
        for path in ("/", "/about/", "/services/", "/solutions/", "/work/",
                     "/contact/", "/page/privacy/", "/page/terms/"):
            self.assertIn(path, xml)

    def test_unknown_page_is_404_and_admin_is_closed(self):
        self.assertEqual(self.client.get("/this-page-does-not-exist/").status_code, 404)
        r = self.client.get("/admin-panel/")
        self.assertIn(r.status_code, (301, 302))


class ArabicSolutionCopyTests(SiteTestBase):
    def test_arabic_solutions_do_not_show_unfinished_or_menu_leftovers(self):
        call_command("seed_handoff", verbosity=0)
        from core.models import Solution
        launch = Solution.objects.get(key="launch")
        boost = Solution.objects.get(key="boost")
        launch.tagline_ar = "الاستراتيجية والاستشارات"
        launch.signs_ar = (
            "البحث قبل التوصية\nالاستراتيجية قبل التنفيذ\n"
            "اتجاه واضح قبل الفعل\nحيث يخلق التكامل\nضع الاستراتيجية وحدد"
        )
        boost.tagline_ar = "هذه الصفحة قيد الترجمة"
        launch.save(update_fields=["tagline_ar", "signs_ar"])
        boost.save(update_fields=["tagline_ar"])

        from core import repairs
        repairs.normalize_solution_copy()

        launch.refresh_from_db()
        boost.refresh_from_db()
        self.assertEqual(launch.tagline_ar, "أطلق بذكاء. ادخل بقوة.")
        self.assertIn("تبدأ عملاً جديداً.", launch.signs_ar)
        self.assertEqual(boost.tagline_ar, "اعثر على المشكلة. أطلق النمو.")

        home = self.client.get("/?lang=ar")
        solutions = self.client.get("/solutions/?lang=ar")
        for response in (home, solutions):
            self.assertNotContains(response, "هذه الصفحة قيد الترجمة")
            self.assertContains(response, "أطلق بذكاء. ادخل بقوة.")
            self.assertContains(response, "اعثر على المشكلة. أطلق النمو.")
        self.assertContains(solutions, "تبدأ عملاً جديداً.")
        self.assertContains(solutions, "بحوث السوق")
        self.assertNotContains(solutions, "Market Research")
        fa_solutions = self.client.get("/solutions/?lang=fa")
        self.assertContains(fa_solutions, "پژوهش بازار")
        self.assertNotContains(fa_solutions, "Market Research")

    def test_english_capability_leftovers_are_translated_on_repair(self):
        call_command("seed_handoff", verbosity=0)
        from core.models import Solution
        from core import repairs
        launch = Solution.objects.get(key="launch")
        launch.capabilities_fa = launch.capabilities_en
        launch.capabilities_ar = launch.capabilities_en
        launch.save(update_fields=["capabilities_fa", "capabilities_ar"])
        repairs.normalize_solution_copy()
        launch.refresh_from_db()
        self.assertIn("پژوهش بازار", launch.capabilities_fa)
        self.assertIn("بحوث السوق", launch.capabilities_ar)
        self.assertNotIn("Market Research", launch.capabilities_fa)

    def test_editor_written_capability_translation_is_preserved(self):
        call_command("seed_handoff", verbosity=0)
        from core.models import Solution
        from core import repairs
        launch = Solution.objects.get(key="launch")
        launch.capabilities_ar = "ترجمة اعتمدها المالك يدوياً."
        launch.save(update_fields=["capabilities_ar"])
        repairs.normalize_solution_copy()
        launch.refresh_from_db()
        self.assertEqual(launch.capabilities_ar, "ترجمة اعتمدها المالك يدوياً.")

    def test_public_api_docs_are_staff_only(self):
        for path in ("/swagger/", "/redoc/", "/swagger.json", "/api/"):
            response = self.client.get(path)
            self.assertIn(response.status_code, (302, 401, 403), path)
        staff = User.objects.create_user("docs-staff", password="x", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get("/swagger/").status_code, 200)
        self.assertEqual(self.client.get("/api/").status_code, 200)

    def test_language_switch_without_referer_returns_home(self):
        response = self.client.get("/set-language/ar/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")
        self.assertEqual(response.cookies["django_language"].value, "ar")

    def test_anonymous_cms_api_writes_are_rejected(self):
        response = self.client.post("/api/v1/navigation/", {
            "title_en": "Hacked", "title_fa": "Hacked", "url": "/hacked/",
        })
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.get("/api/v1/navigation/").status_code, 200)
        self.assertEqual(self.client.post("/api/v1/solutions/", {"key": "launch"}).status_code, 403)
        self.assertEqual(self.client.get("/api/v1/solutions/").status_code, 200)

    def test_editor_written_arabic_solution_tagline_is_preserved(self):
        call_command("seed_handoff", verbosity=0)
        from core.models import Solution
        from core import repairs
        boost = Solution.objects.get(key="boost")
        boost.tagline_ar = "ترجمة اعتمدها المالك يدوياً."
        boost.save(update_fields=["tagline_ar"])
        repairs.normalize_solution_copy()
        boost.refresh_from_db()
        self.assertEqual(boost.tagline_ar, "ترجمة اعتمدها المالك يدوياً.")
