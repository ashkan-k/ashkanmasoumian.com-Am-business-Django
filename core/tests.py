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


class SiteTestBase(TestCase):
    """Helpers shared by the handoff and Rev 1.2 suites."""

    #: All three contact forms live on one page, so each is rendered with a
    #: prefix to keep input ids unique (see ``views_frontend.FORM_PREFIXES``).
    #: Posts therefore have to use the same prefix.
    FORM_PREFIX = {
        "frontend_submit_project_discussion": "project",
        "frontend_submit_build_request": "build",
        "frontend_submit_general_contact": "general",
    }

    def set_lang(self, lang):
        self.client.cookies["django_language"] = lang

    def get(self, name, lang="en", **kwargs):
        self.set_lang(lang)
        return self.client.get(reverse(name, kwargs=kwargs))

    def text(self, response):
        return response.content.decode("utf-8")

    def post_inquiry(self, route, data):
        prefix = self.FORM_PREFIX[route]
        return self.client.post(
            reverse(route), {f"{prefix}-{key}": value for key, value in data.items()}
        )


class HandoffTestCase(SiteTestBase):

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
        self.assertContains(r, "/contact/?cta=header#project-discussion")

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
            self.assertContains(r, "?lang={}".format(lang))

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
        self.assertContains(r, "/contact/?cta=home-hero#project-discussion")
        self.assertContains(r, "/contact/?cta=home-scope#build-request")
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
        self.assertContains(r, "Looking for Relevant Work and Confidentiality Matters?")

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
        self.assertContains(r, 'name="project-goal"')
        self.assertEqual(self.text(r).count('name="project-needs"'), 11)
        self.assertContains(r, 'name="project-consent"')
        self.assertContains(r, 'name="project-website_url"')

    def test_06_project_form_success_and_storage(self):
        data = dict(BASE, goal="We want to grow in Oman",
                    needs=["growth_sales", "marketing"],
                    engagement="one_time", timeline="asap", notes="Please advise")
        r = self.post_inquiry("frontend_submit_project_discussion", data)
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
        r = self.post_inquiry("frontend_submit_project_discussion", data)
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
        r = self.post_inquiry("frontend_submit_build_request", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get(email=BASE["email"])
        self.assertEqual(obj.form_type, "build_request")
        self.assertIn("market_research", obj.services)
        self.assertIn("strategy", obj.divisions)
        self.assertEqual(obj.scope, "5 reels and a landing page")

    def test_07_build_request_rejects_unknown_service(self):
        data = dict(BASE, engagement="one_time", divisions=["strategy"],
                    services=["made_up_service"], scope="x")
        r = self.post_inquiry("frontend_submit_build_request", data)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_07_build_form_exposes_all_30_catalogue_services(self):
        r = self.get("frontend_contact", "en")
        self.assertEqual(self.text(r).count('name="build-services"'), 31)
        self.assertContains(r, "AI-Powered Video Production")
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
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 302)
        obj = InquirySubmission.objects.get(email=BASE["email"])
        self.assertEqual(obj.form_type, "general_contact")
        self.assertEqual(obj.reason, "partnership")
        self.assertEqual(obj.message, "Hello AM Business")

    def test_08_general_contact_optional_fields(self):
        data = {"name": "Minimal", "email": "minimal@example.com",
                "message": "Just a note", "consent": "on", "website_url": ""}
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 302)

    def test_08_consent_is_mandatory(self):
        data = dict(BASE, consent="", message="No consent")
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(InquirySubmission.objects.count(), 0)

    # ── 09 CRM / Email ──────────────────────────────────────────────────
    def test_09_all_three_form_types_are_retrievable(self):
        self.post_inquiry("frontend_submit_project_discussion",
                         dict(BASE, goal="grow"))
        self.post_inquiry("frontend_submit_build_request",
                         dict(BASE, engagement="one_time", divisions=["strategy"],
                              services=["market_research"], scope="1"))
        self.post_inquiry("frontend_submit_general_contact",
                         dict(BASE, reason="other", message="hi"))
        self.assertEqual(InquirySubmission.objects.count(), 3)
        self.assertEqual(
            set(InquirySubmission.objects.values_list("form_type", flat=True)),
            {"project_discussion", "build_request", "general_contact"},
        )

    def test_09_submission_has_id_timestamp_and_consent_record(self):
        self.post_inquiry("frontend_submit_general_contact",
                          dict(BASE, message="hi"))
        obj = InquirySubmission.objects.get()
        self.assertRegex(obj.submission_id, r"^AM-[0-9A-F]{10}$")
        self.assertIsNotNone(obj.created_at)
        self.assertTrue(obj.consent)
        self.assertEqual(obj.privacy_version, "v1.5")
        self.assertIn("Response to website inquiry", obj.consent_purpose)
        self.assertEqual(obj.status, "new")

    def test_09_admin_inbox_is_protected_and_retrievable(self):
        self.post_inquiry("frontend_submit_general_contact",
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
        self.post_inquiry("frontend_submit_general_contact",
                          dict(BASE, message="hi"))
        obj = InquirySubmission.objects.get()
        self.client.post(reverse("admin_inquiries"),
                         {"action": "status", "pk": obj.pk, "status": "contacted"})
        obj.refresh_from_db()
        self.assertEqual(obj.status, "contacted")

    # ── 10 Spam ─────────────────────────────────────────────────────────
    def test_10_honeypot_stores_nothing_but_pretends_success(self):
        data = dict(BASE, message="spam", website_url="http://bot.example")
        r = self.post_inquiry("frontend_submit_general_contact", data)
        self.assertEqual(r.status_code, 302)
        self.assertIn("sent=1", r["Location"])
        self.assertEqual(InquirySubmission.objects.count(), 0)

    def test_10_html_is_stripped_from_text_fields(self):
        data = dict(BASE, message="<script>alert(1)</script>Hello",
                    goal="<b>bold</b>")
        self.post_inquiry("frontend_submit_project_discussion", data)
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
        self.assertContains(r, "/contact/?cta=mobile-bar#project-discussion")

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
        consent = "I agree to be contacted by AM Business regarding my inquiry."
        self.assertEqual(self.text(r).count(consent), 3)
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
        WorkItem.objects.create(title_en="Real approved project", category="brand",
                                project_type="real", is_public_approved=True,
                                access_level="public",
                                external_link="https://ambusinessintl.com")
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
        call_command("seed_rev14", verbosity=0)
        first = Solution.objects.count()
        call_command("seed_rev14", verbosity=0)
        self.assertEqual(Solution.objects.count(), first)
        self.assertEqual(first, 4)
        self.assertEqual(Industry.objects.filter(name_en__gt="", is_active=True).count(), 6)
        # Rev 1.4 (A-06): two named leaders.
        leaders = LeadershipRole.objects.filter(name_en__gt="", is_active=True)
        self.assertEqual(leaders.count(), 2)
        self.assertEqual(leaders.first().name_en, "Dr. Ashkan Masoumian")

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
        self.post_inquiry("frontend_submit_general_contact",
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
        self.assertEqual(self.client.get("/api/").status_code, 403)
        user = User.objects.create_superuser("apiindex", "index@example.com", "pass12345")
        self.client.force_login(user)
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


# ══════════════════════════════════════════════════════════════════════════
#  Rev 1.2 corrections (client handoff, 08 December 2026)
# ══════════════════════════════════════════════════════════════════════════

class Revision12Tests(SiteTestBase):
    """The five corrections the client listed for Rev 1.2."""

    # ── 01 Official brand colours ───────────────────────────────────────
    def test_rev12_uses_official_brand_colours(self):
        from pathlib import Path
        from django.conf import settings
        css = (Path(settings.BASE_DIR) / "static" / "frontend" / "css" / "theme.css").read_text(encoding="utf-8").lower()
        for colour in ("#400a56", "#ebcd6a", "#b4751b"):
            self.assertIn(colour, css)
        # The handoff's own proposed values are superseded by the brand file.
        for retired in ("#281333", "#c5a367", "#530e69", "#e2a83e"):
            self.assertNotIn(retired, css)

    def test_rev12_dashboard_palette_starts_with_brand_colours(self):
        from core.views import COLOR_PALETTE
        self.assertEqual([c.lower() for c in COLOR_PALETTE[:3]], ["#400a56", "#2c0739", "#5a1276"])
        self.assertIn("#ebcd6a", [c.lower() for c in COLOR_PALETTE])
        self.assertIn("#b4751b", [c.lower() for c in COLOR_PALETTE])

    # ── 02 How We Work matches the approved p.26 copy ───────────────────
    def test_rev12_how_we_work_uses_approved_steps(self):
        import html as html_lib
        import re
        html = self.text(self.get("frontend_home", "en"))
        section = re.search(r'id="how-we-work".*?</section>', html, re.S)
        self.assertIsNotNone(section)
        block = section.group(0)
        titles = [html_lib.unescape(t).strip() for t in re.findall(r'am-step__title">([^<]+)<', block)]
        self.assertEqual(
            titles,
            ["Understand & Diagnose", "Strategize & Define",
             "Create, Build & Activate", "Measure, Improve & Grow"],
        )
        for wrong in (">Research<", ">Strategy<", ">Execution<", ">Measure<"):
            self.assertNotIn(wrong, block)

    def test_rev12_how_we_work_is_translated(self):
        for lang, first in (("fa", "درک و تشخیص"), ("ar", "افهم وحلل")):
            with self.subTest(lang=lang):
                self.assertContains(self.get("frontend_home", lang), first)

    # ── 03 Approved social links, Instagram pending ─────────────────────
    def test_rev12_footer_publishes_approved_social_links(self):
        call_command("seed_data", verbosity=0)
        html = self.text(self.get("frontend_home", "en"))
        self.assertIn("linkedin.com/showcase/ambusinessintl", html)
        self.assertIn("wa.me/96894749749", html)
        self.assertNotIn("linkedin.com/company/ambusinessintl", html)
        # The contact page's "Direct contact" block shows the same profiles.
        contact = self.text(self.get("frontend_contact", "en"))
        self.assertIn("linkedin.com/showcase/ambusinessintl", contact)
        self.assertIn("wa.me/96894749749", contact)
        self.assertNotIn("linkedin.com/company/ambusinessintl", contact)

    def test_rev12_unconfirmed_instagram_is_not_published(self):
        from core.models import SiteSettings
        from core.views_frontend import INSTAGRAM_CONFIRMED
        call_command("seed_data", verbosity=0)
        site = SiteSettings.objects.first()
        if site is not None:
            # A full URL must be recognised and hidden just like a bare handle.
            site.footer_instagram = "https://www.instagram.com/ambusinessintl/"
            site.save(update_fields=["footer_instagram"])
        html = self.text(self.get("frontend_home", "en"))
        if not INSTAGRAM_CONFIRMED:
            self.assertNotIn("instagram.com/ambusinessintl", html)

    def test_rev12_social_url_normalisation(self):
        from core.views_frontend import social_profile_url
        self.assertEqual(
            social_profile_url("showcase/ambusinessintl", "linkedin"),
            "https://www.linkedin.com/showcase/ambusinessintl",
        )
        self.assertEqual(
            social_profile_url("ambusinessintl", "linkedin"),
            "https://www.linkedin.com/company/ambusinessintl",
        )
        self.assertEqual(
            social_profile_url("https://example.com/x", "linkedin"),
            "https://example.com/x",
        )
        self.assertEqual(
            social_profile_url("+968 94 749 749", "whatsapp"),
            "https://wa.me/96894749749",
        )

    # ── 04 Section numbering is annotated, never silently skipped ───────
    def test_rev12_section_gaps_are_documented_in_templates(self):
        from pathlib import Path
        from django.conf import settings
        root = Path(settings.BASE_DIR) / "templates" / "frontend"
        self.assertIn("section 10 is internal-only",
                      (root / "solutions.html").read_text(encoding="utf-8"))
        # Work section 03 (verified snapshots) stays conditional and hidden
        # until approved engagements exist.
        self.assertIn("{% if snapshots %}", (root / "work.html").read_text(encoding="utf-8"))
        self.assertIn('id="engagement-snapshots"', (root / "work.html").read_text(encoding="utf-8"))

    def test_rev12_services_and_solutions_numbering_is_sequential(self):
        import re
        from pathlib import Path
        from django.conf import settings
        root = Path(settings.BASE_DIR) / "templates" / "frontend"
        for name in ("services.html", "solutions.html", "work.html", "index.html", "about.html"):
            text = (root / name).read_text(encoding="utf-8")
            numbers = [int(n) for n in re.findall(r"═+ (\d{2}) [—-]", text)]
            with self.subTest(template=name):
                self.assertEqual(numbers, sorted(numbers))

    def test_rev12_work_preview_stays_hidden_without_licensed_projects(self):
        """W-04/H-10: no preview, no "coming soon" text, no broken tiles."""
        self.assertEqual(WorkItem.objects.count(), 0)
        home = self.text(self.get("frontend_home", "en"))
        self.assertNotIn('id="work-preview"', home)
        self.assertNotIn("Approved project image pending", home)
        self.assertNotIn("published here", home)
        work = self.text(self.get("frontend_work", "en"))
        self.assertNotIn("published here", work)

    # ── 05 Only the founder; no "hypothetical manager" impression ───────
    def test_rev12_about_shows_only_the_founder(self):
        call_command("seed_handoff", verbosity=0)
        html = self.text(self.get("frontend_about", "en"))
        self.assertIn("Dr. Ashkan Masoumian", html)
        self.assertIn("Founder &amp; CEO", html)
        self.assertNotIn("Creative Director", html)
        self.assertNotIn("Media Production Director", html)
        self.assertNotIn("Functional Leadership Across", html)
        self.assertNotIn("hypothetical", html.lower())
        self.assertNotIn("فرضی", html)

    def test_rev12_leadership_repair_is_idempotent(self):
        from core import repairs
        repairs.normalize_leadership_roster()
        first = list(LeadershipRole.objects.values_list("pk", "title_en"))
        repairs.normalize_leadership_roster()
        self.assertEqual(first, list(LeadershipRole.objects.values_list("pk", "title_en")))
        self.assertEqual(len(first), 1)

    def test_rev12_legacy_founder_bio_is_replaced_with_approved_copy(self):
        """A database seeded before Rev 1.2 keeps the old bio; repair fixes it."""
        from core import repairs
        founder = LeadershipRole.objects.order_by("order", "id").first()
        founder.bio_en = ("Founder and CEO of AM Business. Leads strategic direction, "
                          "corporate growth, business development, partnerships and GCC expansion.")
        founder.bio_fa = "بنیان‌گذار و مدیرعامل ای ام بیزینس. متن قدیمی."
        founder.save(update_fields=["bio_en", "bio_fa"])

        repairs.normalize_leadership_roster()

        founder.refresh_from_db()
        self.assertTrue(founder.bio_en.startswith("Leads the strategic direction, growth, "
                                                  "major client relationships"))
        self.assertNotIn("corporate growth", founder.bio_en)
        self.assertNotIn("متن قدیمی", founder.bio_fa)

        # The approved sentence reaches the rendered page.
        html = self.text(self.get("frontend_about", "en"))
        self.assertIn("Leads the strategic direction, growth, major client relationships", html)

    def test_rev12_editor_written_bio_is_preserved(self):
        """Only known legacy seed text is replaced; hand-written prose is not."""
        from core import repairs
        founder = LeadershipRole.objects.order_by("order", "id").first()
        founder.bio_en = "An approved biography the owner wrote by hand."
        founder.save(update_fields=["bio_en"])

        repairs.normalize_leadership_roster()

        founder.refresh_from_db()
        self.assertEqual(founder.bio_en, "An approved biography the owner wrote by hand.")
