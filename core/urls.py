from django.contrib.sitemaps.views import sitemap
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from . import views_frontend
from . import api
from .sitemaps import SITEMAPS

router = DefaultRouter()
router.register(r"site-settings", api.SiteSettingsViewSet, basename="api-site-settings")
router.register(r"social-links", api.SocialLinkViewSet, basename="api-social-links")
router.register(r"navigation", api.NavigationViewSet, basename="api-navigation")
router.register(r"hero-sections", api.HeroSectionViewSet, basename="api-hero-sections")
router.register(r"services", api.ServiceViewSet, basename="api-services")
router.register(r"about", api.AboutSectionViewSet, basename="api-about")
router.register(r"stat-counters", api.StatCounterViewSet, basename="api-stat-counters")
router.register(r"features", api.FeatureViewSet, basename="api-features")
router.register(r"pricing-plans", api.PricingPlanViewSet, basename="api-pricing-plans")
router.register(r"testimonials", api.TestimonialViewSet, basename="api-testimonials")
router.register(r"team-members", api.TeamMemberViewSet, basename="api-team-members")
router.register(r"messages", api.ContactMessageViewSet, basename="api-messages")
router.register(r"newsletter", api.NewsletterViewSet, basename="api-newsletter")
router.register(r"event-countdown", api.EventCountdownViewSet, basename="api-event-countdown")
router.register(r"pages", api.PageViewSet, basename="api-pages")
router.register(r"home-sections", api.HomeSectionViewSet, basename="api-home-sections")
router.register(r"solutions", api.SolutionViewSet, basename="api-solutions")
router.register(r"work-items", api.WorkItemViewSet, basename="api-work-items")
router.register(r"engagement-snapshots", api.EngagementSnapshotViewSet, basename="api-engagement-snapshots")
router.register(r"industries", api.IndustryViewSet, basename="api-industries")
router.register(r"leadership-roles", api.LeadershipRoleViewSet, basename="api-leadership-roles")
router.register(r"inquiry-submissions", api.InquirySubmissionViewSet, basename="api-inquiry-submissions")

urlpatterns = [
    # API
    path("api/", api.api_overview, name="api-overview"),
    path("api/v1/", include(router.urls)),

    # Admin Panel
    path("admin-panel/", views.dashboard, name="admin_dashboard"),
    path("admin-panel/settings/", views.site_settings_view, name="admin_site_settings"),
    path("admin-panel/social-links/", views.social_links_view, name="admin_social_links"),
    path("admin-panel/navigation/", views.navigation_view, name="admin_navigation"),
    path("admin-panel/hero/", views.hero_sections_view, name="admin_hero_sections"),
    path("admin-panel/services/", views.services_view, name="admin_services"),
    path("admin-panel/about/", views.about_view, name="admin_about"),
    path("admin-panel/counters/", views.stat_counters_view, name="admin_stat_counters"),
    path("admin-panel/features/", views.features_view, name="admin_features"),
    path("admin-panel/pricing/", views.pricing_view, name="admin_pricing"),
    path("admin-panel/testimonials/", views.testimonials_view, name="admin_testimonials"),
    path("admin-panel/team/", views.team_view, name="admin_team"),
    path("admin-panel/event-countdown/", views.event_countdown_view, name="admin_event_countdown"),
    path("admin-panel/home-sections/", views.home_sections_view, name="admin_home_sections"),
    path("admin-panel/sections/", views.sections_view, name="admin_sections"),
    path("admin-panel/messages/", views.messages_view, name="admin_messages"),
    path("admin-panel/messages/<int:pk>/", views.message_detail_view, name="admin_message_detail"),
    path("admin-panel/newsletter/", views.newsletter_view, name="admin_newsletter"),
    path("admin-panel/pages/", views.pages_view, name="admin_pages"),
    path("admin-panel/seo/", views.seo_view, name="admin_seo"),
    path("admin-panel/inquiries/", views.inquiries_view, name="admin_inquiries"),
    path("admin-panel/inquiries/<int:pk>/", views.inquiry_detail_view, name="admin_inquiry_detail"),
    path("admin-panel/content/<str:key>/", views.content_hub_view, name="admin_content_hub"),

    # Frontend Pages
    # SEO
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS},
         name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", views_frontend.robots_txt, name="robots_txt"),

    path("", views_frontend.frontend_home, name="frontend_home"),
    path("about/", views_frontend.frontend_about, name="frontend_about"),
    path("services/", views_frontend.frontend_services, name="frontend_services"),
    path("solutions/", views_frontend.frontend_solutions, name="frontend_solutions"),
    path("work/", views_frontend.frontend_work, name="frontend_work"),
    path("contact/", views_frontend.frontend_contact, name="frontend_contact"),
    path("connect/", views_frontend.frontend_connect, name="frontend_connect"),
    path("connect/documents/<slug:slug>/view/", views_frontend.frontend_connect_document_view,
         name="frontend_connect_document_view"),
    path("connect/documents/<slug:slug>/download/", views_frontend.frontend_connect_document_download,
         name="frontend_connect_document_download"),
    path("page/<slug:slug>/", views_frontend.frontend_page, name="frontend_page"),
    path("newsletter/subscribe/", views_frontend.frontend_newsletter_subscribe, name="frontend_newsletter_subscribe"),

    # Inquiry submissions — one endpoint per contact route
    path("contact/submit/project-discussion/", views_frontend.frontend_submit_inquiry,
         {"form_type": "project_discussion"}, name="frontend_submit_project_discussion"),
    path("contact/submit/build-request/", views_frontend.frontend_submit_inquiry,
         {"form_type": "build_request"}, name="frontend_submit_build_request"),
    path("contact/submit/general-contact/", views_frontend.frontend_submit_inquiry,
         {"form_type": "general_contact"}, name="frontend_submit_general_contact"),
]
