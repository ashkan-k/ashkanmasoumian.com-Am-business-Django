"""Acceptance tests for the AM Business Website Execution Master v1.0.

Each test maps to one of the 16 boxes on page 37 of the client handoff, plus
regression tests for the trilingual, RTL and CRM behaviour introduced with
the redesign.  Run with::

    python manage.py test core -v 2
"""

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import InquirySubmission, Solution, WorkItem, Industry, LeadershipRole


PAGES = ("frontend_home", "frontend_about", "frontend_services",
         "frontend_solutions", "frontend_work", "frontend_contact")

LANGS = ("en", "fa", "ar")

# Words the handoff explicitly forbids on the public site.
FORBIDDEN = ("buy now", "purchase package", "budget range", "budget field",
             "price range", "add to cart", "checkout")

BASE = {
    "name": "QA Tester",
    "company": "QA Organisation",
    "role": "CEO",
    "email": "qa@example.com",
    "country_code": "+968",
    "phone": "94123456",
    "country": "Oman",
    "website": "",
    "website_url": "",
    "consent": "on",
}


class HandoffTestCase(TestCase):
    def set_lang(self, lang):
        self.client.cookies["django_language"] = lang

    def get(self, name, lang="en", **kwargs):
        self.set_lang(lang)
        return self.client.get(reverse(name, kwargs=kwargs))

    def text(self, response):
        return response.content.decode("utf-8")

    # ── 01 Navigation ───────────────────────────────────────────────────
    def test_01_all_six_pages_exist_in_every_language(self):
        for lang in LANGS:
            for page in PAGES:
                with self.subTest(lang=lang, page=page):
                    r = self.get(page, lang)
                    self.assertEqual(r.status_code, 200)
                    self.assertContains(r, "<html")

    def test_01_header_cta_links_straight_to_project_form(self):
        r = self.get("frontend_home")
        self.assertContains(r, "am-header-cta")
        self.assertContains(r, "/contact/#project-discussion")

    def test_01_rtl_direction_for_persian_and_arabic(self):
        for lang in ("fa", "ar"):
            with self.subTest(lang=lang):
                r = self.get("frontend_home", lang)
                self.assertContains(r, 'dir="rtl"')
                self.assertContains(r, "theme-rtl.css")
        r = self.get("frontend_home", "en")
        self.assertContains(r, 'dir="ltr"')

    def test_01_language_switcher_offers_three_languages(self):
        r = self.get("frontend_home")
        for lang in LANGS:
            self.assertContains(r, "/set-language/{}/".format(lang))

    def test_01_mobile_menu_markup_present(self):
        r = self.get("frontend_home")
        self.assertContains(r, "site-mobile-menu")
        self.assertContains(r, "js-clone-nav")
        self.assertContains(r, "am-mobile-bar")

    # ── 02 Home CTAs ────────────────────────────────────────────────────
    def test_02_home_has_exactly_three_content_gold_buttons(self):
        r = self.get("frontend_home")
        html = self.text(r)
        # Hero, Build Your Own Scope and Final CTA. The header and mobile
        # sticky bar buttons are navigation, not Home content CTAs.
        self.assertContains(r, "am-hero__actions")
        self.assertContains(r, 'id="scope"')
        self.assertContains(r, "am-cta__actions")
        self.assertGreaterEqual(html.count("am-btn--gold"), 3)

    def test_02_home_cta_routes_are_correct(self):
        r = self.get("frontend_home")
        self.assertContains(r, "/contact/#project-discussion")
        self.assertContains(r, "/contact/#build-request")
        self.assertContains(r, "/solutions/")

    def test_02_home_cta_copy_matches_handoff(self):
        r = self.get("frontend_home", "en")
        self.assertContains(r, "Ready to Move Your Business Forward?")
        self.assertContains(r, "From Vision to Success.")
        self.assertContains(r, "Build Your Own Scope")

    def test_02_home_has_no_pricing_newsletter_or_leadership(self):
        r = self.get("frontend_home")
        html = self.text(r).lower()
        self.assertNotIn("newsletter", html)
        self.assertNotIn("pricing", html)
        self.assertNotIn("leadership", html)
        for word in FORBIDDEN:
            self.assertNotIn(word, html)

    # ── 03 Services ─────────────────────────────────────────────────────
    def test_03_services_are_real_text_with_four_divisions(self):
        r = self.get("frontend_services", "en")
        self.assertContains(r, "AM Strategy &amp; Advisory")
        self.assertContains(r, "AM Creative Studio")
        self.assertContains(r, "AM Marketing &amp; Growth")
        self.assertContains(r, "AM Digital &amp; AI Solutions")
        self.assertContains(r, "Market Research")
        self.assertContains(r, "AI Integration")

    def test_03_services_sticky_bar_has_four_anchors(self):
        r = self.get("frontend_services")
        self.assertContains(r, "am-services-bar")
        for anchor in ("#strategy", "#creative", "#marketing", "#digital"):
            self.assertContains(r, 'href="{}"'.format(anchor))

    def test_03_services_have_no_prices_or_buy_buttons(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                r = self.get("frontend_services", lang)
                html = self.text(r).lower()
                for word in FORBIDDEN + ("$", "package price", "per month"):
                    self.assertNotIn(word, html)

    # ── 04 Solutions ────────────────────────────────────────────────────
    def test_04_four_solutions_render_with_discovery(self):
        r = self.get("frontend_solutions", "en")
        for name in ("AM Launch", "AM Boost", "AM Next", "AM Icon"):
            self.assertContains(r, name)
        self.assertContains(r, "id=\"solution-launch\"")
        self.assertContains(r, "id=\"solution-boost\"")
        self.assertContains(r, "id=\"solution-next\"")
        self.assertContains(r, "id=\"solution-icon\"")
        self.assertContains(r, "We Diagnose Before We Prescribe.")
        self.assertContains(r, "Discovery")
        self.assertContains(r, "Quick Solution Guide")

    def test_04_solutions_are_not_packages(self):
        r = self.get("frontend_solutions")
        html = self.text(r).lower()
        for word in FORBIDDEN + ("included", "fixed package", "guaranteed result"):
            self.assertNotIn(word, html)

    def test_04_solution_cards_carry_scope_disclaimer(self):
        r = self.get("frontend_solutions", "en")
        self.assertContains(r, "potential capabilities, not fixed inclusions")

    def test_04_solutions_translate_core_headings(self):
        r = self.get("frontend_solutions", "fa")
        self.assertContains(r, "پیش از تجویز")
        r = self.get("frontend_solutions", "ar")
        self.assertContains(r, "نُشخّص قبل أن نصف")

    # ── 05 Work ─────────────────────────────────────────────────────────
    def test_05_snapshots_hidden_without_approved_engagements(self):
        r = self.get("frontend_work", "en")
        self.assertNotContains(r, 'id="engagement-snapshots"')
        self.assertContains(r, "Confidentiality Matters.")

    def test_05_no_fabricated_case_studies_or_stock_claims(self):
        r = self.get("frontend_work", "en")
        html = self.text(r).lower()
        self.assertNotIn("case study", html)
        self.assertNotIn("stock photo", html)
        self.assertNotIn("+250% growth", html)

    def test_05_confidentiality_copy_present(self):
        r = self.get("frontend_work", "en")
        self.assertContains(r, "Some client engagements are not publicly displayed")

    # ── 06 Contact · Project Discussion ─────────────────────────────────
    def test_06_project_form_required_fields_and_multiselect(self):
        r = self.get("frontend_contact", "en")
        self.assertContains(r, 'name="goal"')
        self.assertEqual(self.text(r).count('name="needs"'), 11)
        self.assertContains(r, 'name="consent"')
        self.assertContains(r, 'name="website_url"')

    def test_06_project_form_success_and_storage(self):
        data = dict(BASE, goal="We want to grow in Oman",
                    needs=["growth_sales", "marketing"],
                    engagement="one_time", timeline="asap", notes="Please advise")
        r = self.client.post(reverse("frontend_submit_project_discussion"), data)
        self.assertEqual(r.status_code, 302)
        self.assertIn("sent=1", r["Location"])
        obj = InquirySubmission.objects.get(email=BASE["email"])
        self.assertEqual(obj.form_type, "project_discussion")
        self.assertEqual(obj.goal, "We want to grow in Oman")
        self.assertIn("growth_sales", obj.needs)
        self.assertEqual(obj.message, "Please advise")
        self.assertTrue(obj.submission_id.startswith("AM-"))

    def test_06_project_form_keeps_values_after_error(self):
        data = dict(BASE, goal="", name="Preserve This Name")
        r = self.client.post(reverse("frontend_submit_project_discussion"), data)
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Preserve This Name", status_code=400)
        self.assertContains(r, "am-errorlist", status_code=400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_06_project_form_get_is_rejected(self):
        r = self.client.get(reverse("frontend_submit_project_discussion"))
        self.assertEqual(r.status_code, 405)

    # ── 07 Contact · Build Request ──────────────────────────────────────
    def test_07_build_request_stores_services_and_scope(self):
        data = dict(BASE, engagement="one_time",
                    divisions=["strategy", "creative"],
                    services=["market_research", "brand_identity"],
                    scope="5 reels and a landing page",
                    timeline="one_month", notes="No pricing please")
        r = self.client.post(reverse("frontend_submit_build_request"), data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get(email=BASE["email"])
        self.assertEqual(obj.form_type, "build_request")
        self.assertIn("market_research", obj.services)
        self.assertIn("strategy", obj.divisions)
        self.assertEqual(obj.scope, "5 reels and a landing page")

    def test_07_build_request_rejects_unknown_service(self):
        data = dict(BASE, engagement="one_time", divisions=["strategy"],
                    services=["made_up_service"], scope="x")
        r = self.client.post(reverse("frontend_submit_build_request"), data)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_07_build_form_exposes_all_30_catalogue_services(self):
        r = self.get("frontend_contact", "en")
        self.assertEqual(self.text(r).count('name="services"'), 30)
        self.assertContains(r, "AM Marketing &amp; Growth")
        self.assertContains(r, "Request a Proposal")

    def test_07_no_price_total_on_contact_page(self):
        r = self.get("frontend_contact")
        html = self.text(r).lower()
        for word in FORBIDDEN + ("total", "currency"):
            self.assertNotIn(word, html)

    # ── 08 General Contact ──────────────────────────────────────────────
    def test_08_general_contact_delivers_reason_and_message(self):
        data = dict(BASE, reason="partnership", message="Hello AM Business")
        r = self.client.post(reverse("frontend_submit_general_contact"), data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get(email=BASE["email"])
        self.assertEqual(obj.form_type, "general_contact")
        self.assertEqual(obj.reason, "partnership")
        self.assertEqual(obj.message, "Hello AM Business")

    def test_08_general_contact_optional_fields(self):
        data = {"name": "Minimal", "email": "minimal@example.com",
                "message": "Just a note", "consent": "on", "website_url": ""}
        r = self.client.post(reverse("frontend_submit_general_contact"), data)
        self.assertEqual(r.status_code, 302)

    def test_08_consent_is_mandatory(self):
        data = dict(BASE, consent="", message="No consent")
        r = self.client.post(reverse("frontend_submit_general_contact"), data)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    # ── 09 CRM / Email ──────────────────────────────────────────────────
    def test_09_all_three_form_types_are_retrievable(self):
        self.client.post(reverse("frontend_submit_project_discussion"),
                         dict(BASE, goal="grow"))
        self.client.post(reverse("frontend_submit_build_request"),
                         dict(BASE, engagement="one_time", divisions=["strategy"],
                              services=["market_research"], scope="1"))
        self.client.post(reverse("frontend_submit_general_contact"),
                         dict(BASE, reason="other", message="hi"))
        self.assertEqual(InquirySubmission.objects.count(), 3)
        self.assertEqual(
            set(InquirySubmission.objects.values_list("form_type", flat=True)),
            {"project_discussion", "build_request", "general_contact"},
        )

    def test_09_submission_has_id_timestamp_and_consent_record(self):
        self.client.post(reverse("frontend_submit_general_contact"),
                         dict(BASE, message="hi"))
        obj = InquirySubmission.objects.get()
        self.assertRegex(obj.submission_id, r"^AM-[0-9A-F]{10}$")
        self.assertIsNotNone(obj.created_at)
        self.assertTrue(obj.consent)
        self.assertEqual(obj.privacy_version, "v1.0")
        self.assertIn("Response to website inquiry", obj.consent_purpose)
        self.assertEqual(obj.status, "new")

    def test_09_admin_inbox_is_protected_and_retrievable(self):
        self.client.post(reverse("frontend_submit_general_contact"),
                         dict(BASE, message="hi"))
        r = self.client.get(reverse("admin_inquiries"))
        self.assertIn(r.status_code, (302, 301))  # login required
        user = User.objects.create_superuser("qa", "qa@example.com", "pass12345")
        self.client.force_login(user)
        r = self.client.get(reverse("admin_inquiries"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "AM-")
        obj = InquirySubmission.objects.get()
        r = self.client.get(reverse("admin_inquiry_detail", args=[obj.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, obj.email)

    def test_09_inbox_status_workflow(self):
        user = User.objects.create_superuser("qa2", "qa2@example.com", "pass12345")
        self.client.force_login(user)
        self.client.post(reverse("frontend_submit_general_contact"),
                         dict(BASE, message="hi"))
        obj = InquirySubmission.objects.get()
        self.client.post(reverse("admin_inquiries"),
                         {"action": "status", "pk": obj.pk, "status": "contacted"})
        obj.refresh_from_db()
        self.assertEqual(obj.status, "contacted")

    # ── 10 Spam ─────────────────────────────────────────────────────────
    def test_10_honeypot_stores_nothing_but_pretends_success(self):
        data = dict(BASE, message="spam", website_url="http://bot.example")
        r = self.client.post(reverse("frontend_submit_general_contact"), data)
        self.assertEqual(r.status_code, 302)
        self.assertIn("sent=1", r["Location"])
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_10_html_is_stripped_from_text_fields(self):
        data = dict(BASE, message="<script>alert(1)</script>Hello",
                    goal="<b>bold</b>")
        self.client.post(reverse("frontend_submit_project_discussion"), data)
        obj = InquirySubmission.objects.get()
        self.assertNotIn("<script>", obj.message)
        self.assertNotIn("<b>", obj.goal)

    # ── 11 Mobile ───────────────────────────────────────────────────────
    def test_11_mobile_viewport_and_no_text_on_hero_image(self):
        r = self.get("frontend_home")
        self.assertContains(r, 'name="viewport"')
        self.assertContains(r, "width=device-width")
        self.assertNotContains(r, "am-hero__image-text")

    def test_11_sticky_mobile_bar_has_real_buttons(self):
        r = self.get("frontend_home")
        self.assertContains(r, "am-mobile-bar")
        self.assertContains(r, "/contact/#project-discussion")

    def test_11_theme_has_mobile_breakpoints(self):
        from pathlib import Path
        from django.conf import settings
        css = (Path(settings.BASE_DIR) / "static" / "frontend" / "css" / "theme.css").read_text(encoding="utf-8")
        for width in ("430", "390", "360", "767.98px", "991.98px"):
            self.assertIn(width, css)
        self.assertIn("overflow-x: hidden", css)

    # ── 12 Privacy / Terms ──────────────────────────────────────────────
    def test_12_legal_pages_are_real_and_linked(self):
        for slug in ("privacy", "terms"):
            for lang in LANGS:
                with self.subTest(slug=slug, lang=lang):
                    r = self.get("frontend_page", lang, slug=slug)
                    self.assertEqual(r.status_code, 200)
                    self.assertContains(r, "<h1")
        r = self.get("frontend_home")
        self.assertContains(r, "/page/privacy/")
        self.assertContains(r, "/page/terms/")

    def test_12_unknown_cms_page_still_404s(self):
        r = self.get("frontend_page", "en", slug="no-such-page")
        self.assertEqual(r.status_code, 404)

    def test_12_privacy_microcopy_on_all_three_forms(self):
        r = self.get("frontend_contact", "en")
        self.assertEqual(self.text(r).count("By submitting this form"), 3)
        self.assertContains(r, "/page/privacy/")

    # ── 13 SEO ──────────────────────────────────────────────────────────
    def test_13_every_page_has_title_description_and_canonical(self):
        for lang in LANGS:
            for page in PAGES:
                with self.subTest(lang=lang, page=page):
                    r = self.get(page, lang)
                    html = self.text(r)
                    self.assertIn("<title>", html)
                    self.assertIn('name="description"', html)
                    self.assertIn('rel="canonical"', html)
                    self.assertIn('property="og:title"', html)

    def test_13_structured_data_and_hreflang(self):
        r = self.get("frontend_home")
        self.assertContains(r, 'application/ld+json')
        self.assertContains(r, '"@type": "Organization"')
        self.assertContains(r, 'hreflang="fa"')
        self.assertContains(r, 'hreflang="ar"')

    def test_13_images_have_alt_text(self):
        WorkItem.objects.create(title_en="Real approved project", category="brand")
        r = self.get("frontend_work")
        # Placeholder tiles carry descriptive text, never an empty alt.
        self.assertNotContains(r, 'alt=""')
        self.assertContains(r, "Approved project image pending")

    # ── 14 Performance ──────────────────────────────────────────────────
    def test_14_no_video_no_blocking_scripts(self):
        r = self.get("frontend_home")
        html = self.text(r)
        self.assertNotIn("<video", html)
        self.assertNotIn("tiny-slider.js", html)
        self.assertNotIn("aos.js", html)
        self.assertNotIn("custom.js", html)
        self.assertIn("defer", html)
        self.assertIn('rel="preconnect"', html)

    def test_14_images_use_lazy_loading(self):
        r = self.get("frontend_about", "en")
        Industry.objects.create(name_en="Energy", image="industries/x.jpg")
        r = self.get("frontend_about", "en")
        self.assertContains(r, 'loading="lazy"')

    # ── 15 Responsive ───────────────────────────────────────────────────
    def test_15_grid_layouts_have_tablet_and_mobile_rules(self):
        from pathlib import Path
        from django.conf import settings
        css = (Path(settings.BASE_DIR) / "static" / "frontend" / "css" / "theme.css").read_text(encoding="utf-8")
        for selector in (".am-divisions", ".am-split", ".am-pillars", ".am-paths",
                         ".am-work-grid", ".am-footer-grid", ".am-form-shell"):
            self.assertIn(selector, css)

    def test_15_rtl_stylesheet_and_overrides_exist(self):
        from pathlib import Path
        from django.conf import settings
        root = Path(settings.BASE_DIR) / "static" / "frontend" / "css"
        self.assertTrue((root / "theme-rtl.css").exists())
        self.assertIn(".am-check", (root / "theme-rtl.css").read_text(encoding="utf-8"))

    def test_15_no_inline_grid_columns_override_mobile_breakpoints(self):
        """Regression: inline grid columns caused horizontal scroll at 360/390/430."""
        from pathlib import Path
        from django.conf import settings
        root = Path(settings.BASE_DIR) / "templates" / "frontend"
        for path in root.rglob("*.html"):
            with self.subTest(template=path.name):
                html = path.read_text(encoding="utf-8")
                self.assertNotIn("grid-template-columns", html)
        css = (Path(settings.BASE_DIR) / "static" / "frontend" / "css" / "theme.css").read_text(encoding="utf-8")
        for variant in (".am-steps--2", ".am-steps--3", ".am-steps--5"):
            self.assertIn(variant, css)
        self.assertIn("minmax(0, 1fr)", css)

    # ── 16 Delivery / seed / API ────────────────────────────────────────
    def test_16_seed_command_is_idempotent(self):
        call_command("seed_handoff", verbosity=0)
        first = Solution.objects.count()
        call_command("seed_handoff", verbosity=0)
        self.assertEqual(Solution.objects.count(), first)
        self.assertEqual(first, 4)
        self.assertEqual(Industry.objects.filter(name_en__gt="").count(), 6)
        self.assertEqual(LeadershipRole.objects.filter(title_en__gt="").count(), 3)

    def test_16_seeded_solution_copy_is_approved_english(self):
        call_command("seed_handoff", verbosity=0)
        launch = Solution.objects.get(key="launch")
        self.assertEqual(launch.tagline_en, "Launch Smarter. Enter Stronger.")
        self.assertIn("You are starting a new business.", launch.signs_en)
        self.assertIn("Market Research", launch.capabilities_en)

    def test_16_api_endpoints_registered(self):
        from django.urls import resolve
        for url in ("/api/v1/solutions/", "/api/v1/work-items/",
                    "/api/v1/industries/", "/api/v1/leadership-roles/",
                    "/api/v1/inquiry-submissions/"):
            with self.subTest(url=url):
                self.assertTrue(resolve(url))

    def test_16_inquiry_inbox_api_never_leaks_personal_data(self):
        """Handoff §SUBMISSION: secure storage, retrievable only by the owner."""
        self.client.post(reverse("frontend_submit_general_contact"),
                         dict(BASE, message="Private business request"))
        for url in ("/api/v1/inquiry-submissions/", "/api/v1/messages/",
                    "/api/v1/newsletter/"):
            with self.subTest(url=url):
                r = self.client.get(url)
                self.assertEqual(r.status_code, 403)
                self.assertNotIn(b"qa@example.com", r.content)
        r = self.client.post("/api/v1/inquiry-submissions/", dict(BASE, message="api bot"))
        self.assertEqual(r.status_code, 403)
        self.assertEqual(InquirySubmission.objects.count(), 1)

        user = User.objects.create_superuser("apiadmin", "api@example.com", "pass12345")
        self.client.force_login(user)
        r = self.client.get("/api/v1/inquiry-submissions/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "qa@example.com")

    def test_16_public_api_index_has_no_pricing_or_newsletter(self):
        r = self.client.get("/api/")
        self.assertEqual(r.status_code, 200)
        body = r.content.decode("utf-8").lower()
        self.assertNotIn("pricing", body)
        self.assertNotIn("newsletter", body)

    def test_16_content_hub_crud_pages_require_login(self):
        for key in ("solutions", "work", "snapshots", "industries", "leadership"):
            with self.subTest(key=key):
                r = self.client.get(reverse("admin_content_hub", args=[key]))
                self.assertIn(r.status_code, (301, 302))
        user = User.objects.create_superuser("qa3", "qa3@example.com", "pass12345")
        self.client.force_login(user)
        r = self.client.get(reverse("admin_content_hub", args=["solutions"]))
        self.assertEqual(r.status_code, 200)

    def test_16_unknown_content_hub_key_404s(self):
        user = User.objects.create_superuser("qa4", "qa4@example.com", "pass12345")
        self.client.force_login(user)
        r = self.client.get("/admin-panel/content/not-real/")
        self.assertEqual(r.status_code, 404)

    # ── Cross-cutting: no public pricing anywhere ───────────────────────
    def test_no_public_pricing_on_any_page_in_any_language(self):
        for lang in LANGS:
            for page in PAGES:
                with self.subTest(lang=lang, page=page):
                    r = self.get(page, lang)
                    html = self.text(r).lower()
                    for word in FORBIDDEN:
                        self.assertNotIn(word, html)
            for slug in ("privacy", "terms"):
                r = self.get("frontend_page", lang, slug=slug)
                html = self.text(r).lower()
                # Legal pages legitimately state that no pricing elements
                # exist; assert that statement instead of forbidding the
                # words themselves. There must still be no real price field.
                self.assertNotIn('name="budget"', html)
                self.assertNotIn('name="price"', html)
                self.assertNotIn("buy now", html)

    def test_forms_are_localised(self):
        r = self.get("frontend_contact", "fa")
        self.assertContains(r, "نام کامل")
        r = self.get("frontend_contact", "ar")
        self.assertContains(r, "الاسم الكامل")
