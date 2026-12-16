"""See whether smoke_check left local CMS rows inactive."""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from core.models import (
    HeroSection, SectionStyle, HomeSection, Service, Feature, SocialLink, SiteSettings,
)

print("heroes", list(HeroSection.objects.values_list("page", "is_active")))
print("inactive section styles", SectionStyle.objects.filter(is_active=False).count(),
      "of", SectionStyle.objects.count())
print("inactive services", Service.objects.filter(is_active=False).count())
print("inactive features", Feature.objects.filter(is_active=False).count())
print("home sections", HomeSection.objects.count(),
      "inactive", HomeSection.objects.filter(is_active=False).count())
print("social", list(SocialLink.objects.values_list("platform", "is_active", "url")))
site = SiteSettings.objects.first()
print("notify_email", getattr(site, "notify_email", None))
print("instagram", getattr(site, "footer_instagram", None))
print("inquiries", __import__("core.models", fromlist=["InquirySubmission"]).InquirySubmission.objects.count())
