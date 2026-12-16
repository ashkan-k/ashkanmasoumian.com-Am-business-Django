import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
django.setup()
from core.models import Page, HeroSection, InquirySubmission, NewsletterSubscriber
print("pages", list(Page.objects.values_list("slug", "title_en", "is_published") if hasattr(Page, "is_published") else Page.objects.values_list("slug", "title_en")))
print("heroes", list(HeroSection.objects.values_list("page", "is_active")))
print("inquiries:")
for row in InquirySubmission.objects.all().order_by("id"):
    print(row.submission_id, row.form_type, row.email, row.source_page, row.cta_id, row.selected_solution, row.language, row.utm_source, row.status)
print("newsletter", NewsletterSubscriber.objects.count())
