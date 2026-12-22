from rest_framework import viewsets, status, generics
from rest_framework.decorators import api_view, action, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from .models import (
    SiteSettings, SocialLink, Navigation, HeroSection, Service,
    AboutSection, StatCounter, Feature, PricingPlan, Testimonial,
    TeamMember, ContactMessage, NewsletterSubscriber, EventCountdown,
    Page, HomeSection, Solution, WorkItem, EngagementSnapshot,
    Industry, LeadershipRole, InquirySubmission
)
from .serializers import (
    SiteSettingsSerializer, SocialLinkSerializer, NavigationSerializer,
    HeroSectionSerializer, ServiceSerializer, AboutSectionSerializer,
    StatCounterSerializer, FeatureSerializer, PricingPlanSerializer,
    TestimonialSerializer, TeamMemberSerializer, ContactMessageSerializer,
    NewsletterSubscriberSerializer, NewsletterSubscribeSerializer,
    EventCountdownSerializer, PageSerializer, HomeSectionSerializer,
    SolutionSerializer, WorkItemSerializer, EngagementSnapshotSerializer,
    IndustrySerializer, LeadershipRoleSerializer, InquirySubmissionSerializer
)


class OwnerOnlyInboxMixin:
    """Keep stored personal data out of anonymous API responses.

    The handoff requires a real, retrievable and securely stored inquiry
    inbox for the site owner.  Visitors may still submit through the public
    form endpoints, but listing, retrieving, editing or deleting stored
    submissions (names, emails, phone numbers) is staff-only.  ``PUBLIC_ACTIONS``
    lists the only actions an unauthenticated visitor may call.
    """

    PUBLIC_ACTIONS = frozenset()

    def get_permissions(self):
        if getattr(self, "action", None) in self.PUBLIC_ACTIONS:
            return [AllowAny()]
        return [IsAdminUser()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = getattr(self.request, "user", None)
        if user and user.is_authenticated and user.is_staff:
            return queryset
        return queryset.none()


class PublicReadStaffWriteMixin:
    """Public visitors may read published CMS rows; writes stay staff-only.

    The previous ``AllowAny`` ModelViewSets accepted anonymous POST/PUT/PATCH
    and DELETE.  QA-04 requires restricted access to site data, so content
    APIs keep a public read surface and reject unauthenticated writes.
    """

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsAdminUser()]


class SiteSettingsViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for site settings"""
    queryset = SiteSettings.objects.all()
    serializer_class = SiteSettingsSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        obj = SiteSettings.objects.first()
        if obj:
            serializer = self.get_serializer(obj)
            return Response(serializer.data)
        return Response({})


class SocialLinkViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for social links"""
    queryset = SocialLink.objects.filter(is_active=True)
    serializer_class = SocialLinkSerializer


class NavigationViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for navigation menu items"""
    queryset = Navigation.objects.filter(is_active=True, parent=None)
    serializer_class = NavigationSerializer


class HeroSectionViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for hero sections"""
    queryset = HeroSection.objects.filter(is_active=True)
    serializer_class = HeroSectionSerializer

    @action(detail=False, methods=["get"])
    def by_page(self, request):
        page = request.query_params.get("page", "home")
        hero = HeroSection.objects.filter(page=page, is_active=True).first()
        if hero:
            serializer = self.get_serializer(hero)
            return Response(serializer.data)
        return Response({})


class ServiceViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for services"""
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer


class AboutSectionViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for about section"""
    queryset = AboutSection.objects.filter(is_active=True)
    serializer_class = AboutSectionSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        obj = AboutSection.objects.filter(is_active=True).first()
        if obj:
            serializer = self.get_serializer(obj)
            return Response(serializer.data)
        return Response({})


class StatCounterViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for stat counters"""
    queryset = StatCounter.objects.filter(is_active=True)
    serializer_class = StatCounterSerializer


class FeatureViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for features"""
    queryset = Feature.objects.filter(is_active=True)
    serializer_class = FeatureSerializer


class PricingPlanViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for pricing plans"""
    queryset = PricingPlan.objects.filter(is_active=True)
    serializer_class = PricingPlanSerializer


class TestimonialViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for testimonials"""
    queryset = Testimonial.objects.filter(is_active=True)
    serializer_class = TestimonialSerializer


class TeamMemberViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for team members"""
    queryset = TeamMember.objects.filter(is_active=True)
    serializer_class = TeamMemberSerializer


class ContactMessageViewSet(OwnerOnlyInboxMixin, viewsets.ModelViewSet):
    """Legacy contact messages: public write, staff-only read."""
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    PUBLIC_ACTIONS = frozenset({"create"})

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Message sent successfully!"},
            status=status.HTTP_201_CREATED
        )


class NewsletterViewSet(OwnerOnlyInboxMixin, viewsets.ModelViewSet):
    """Legacy newsletter subscribers: public subscribe, staff-only read."""
    queryset = NewsletterSubscriber.objects.all()
    serializer_class = NewsletterSubscriberSerializer
    PUBLIC_ACTIONS = frozenset({"create", "subscribe"})

    @action(detail=False, methods=["post"])
    def subscribe(self, request):
        serializer = NewsletterSubscribeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj, created = NewsletterSubscriber.objects.get_or_create(
            email=serializer.validated_data["email"],
            defaults={"name": serializer.validated_data["name"]}
        )
        if created:
            return Response({"detail": "Subscribed successfully!"}, status=status.HTTP_201_CREATED)
        return Response({"detail": "Already subscribed."}, status=status.HTTP_200_OK)


class EventCountdownViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for event countdown"""
    queryset = EventCountdown.objects.filter(is_active=True)
    serializer_class = EventCountdownSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        obj = EventCountdown.objects.filter(is_active=True).first()
        if obj:
            serializer = self.get_serializer(obj)
            return Response(serializer.data)
        return Response({})


class PageViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for CMS pages"""
    queryset = Page.objects.filter(is_active=True)
    serializer_class = PageSerializer
    lookup_field = "slug"

    @action(detail=False, methods=["get"])
    def by_slug(self, request):
        slug = request.query_params.get("slug", "")
        page = Page.objects.filter(slug=slug, is_active=True).first()
        if page:
            serializer = self.get_serializer(page)
            return Response(serializer.data)
        return Response({"detail": "Page not found."}, status=status.HTTP_404_NOT_FOUND)


class HomeSectionViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for homepage sections"""
    queryset = HomeSection.objects.filter(is_active=True)
    serializer_class = HomeSectionSerializer

    @action(detail=False, methods=["get"])
    def by_type(self, request):
        section_type = request.query_params.get("type", "")
        section = HomeSection.objects.filter(section_type=section_type, is_active=True).first()
        if section:
            serializer = self.get_serializer(section)
            return Response(serializer.data)
        return Response({})


class SolutionViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for the four business solutions"""
    queryset = Solution.objects.filter(is_active=True)
    serializer_class = SolutionSerializer


class WorkItemViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for selected creative work"""
    queryset = WorkItem.objects.filter(is_active=True)
    serializer_class = WorkItemSerializer


class EngagementSnapshotViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for approved engagement snapshots"""
    queryset = EngagementSnapshot.objects.filter(is_active=True)
    serializer_class = EngagementSnapshotSerializer


class IndustryViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for industries"""
    queryset = Industry.objects.filter(is_active=True)
    serializer_class = IndustrySerializer


class LeadershipRoleViewSet(PublicReadStaffWriteMixin, viewsets.ModelViewSet):
    """API endpoint for leadership roles"""
    queryset = LeadershipRole.objects.filter(is_active=True)
    serializer_class = LeadershipRoleSerializer


class InquirySubmissionViewSet(OwnerOnlyInboxMixin, viewsets.ModelViewSet):
    """Staff-only API for the CRM inquiry inbox.

    The three public forms use their own validated endpoints (honeypot,
    consent, notification, status "new").  This endpoint exists only so the
    owner can retrieve and manage stored submissions; anonymous callers must
    never be able to read another visitor's name, email or phone number.
    Administrative fields stay read-only in the serializer as well.
    """
    queryset = InquirySubmission.objects.all()
    serializer_class = InquirySubmissionSerializer
    PUBLIC_ACTIONS = frozenset()

    def perform_create(self, serializer):
        serializer.save(status="new")


@api_view(["GET"])
@permission_classes([IsAdminUser])
def api_overview(request):
    """API overview - list all available endpoints"""
    api_urls = {
        "Site Settings": "/api/v1/site-settings/",
        "Social Links": "/api/v1/social-links/",
        "Navigation": "/api/v1/navigation/",
        "Hero Sections": "/api/v1/hero-sections/",
        "Hero by Page": "/api/v1/hero-sections/by_page/?page=home",
        "Services": "/api/v1/services/",
        "About Section": "/api/v1/about/",
        "Stat Counters": "/api/v1/stat-counters/",
        "Features": "/api/v1/features/",
        # The handoff forbids public pricing and a newsletter; those legacy
        # models/routes are not advertised as part of the six-page site.
        "Testimonials": "/api/v1/testimonials/",
        "Team Members": "/api/v1/team-members/",
        "Contact Messages (submit)": "/api/v1/messages/",
        "Event Countdown": "/api/v1/event-countdown/",
        "CMS Pages": "/api/v1/pages/",
        "Home Sections": "/api/v1/home-sections/",
        "Solutions": "/api/v1/solutions/",
        "Work Items": "/api/v1/work-items/",
        "Engagement Snapshots": "/api/v1/engagement-snapshots/",
        "Industries": "/api/v1/industries/",
        "Leadership Roles": "/api/v1/leadership-roles/",
        "Inquiry Submissions (staff only)": "/api/v1/inquiry-submissions/",
    }
    return Response(api_urls)
