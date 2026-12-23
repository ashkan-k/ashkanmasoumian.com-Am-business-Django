"""Seed Rev 1.4 / AM Business Connect content.

Idempotent and safe to re-run.  Updates the approved copy for Solutions,
the two-person leadership team, industry order, official social links,
Connect documents and the honest demo/concept portfolio galleries
(8 strategy / 12 creative / 13 marketing / 11 digital).

Usage::

    python manage.py seed_rev14
"""

from django.conf import settings
from django.core.management.base import BaseCommand

from core.content import get_copy
from core.models import (
    CompanyDocument, Industry, LeadershipRole, Solution, SiteSettings,
    SocialLink, WorkItem,
)

LANGS = ("en", "fa", "ar")
DIVISION_ANCHORS = {"strategy": "strategy", "creative": "creative",
                    "marketing": "marketing", "digital": "digital"}

# (title_en, title_fa, title_ar, category, project_type, output_type)
GALLERY = {
    "strategy": [
        ("GCC Market Entry Framework", "چارچوب ورود به بازار خلیج فارس", "إطار دخول سوق الخليج", "corporate", "concept", "image"),
        ("Oman Expansion Opportunity Map", "نقشه فرصت‌های توسعه در عمان", "خريطة فرص التوسع في عُمان", "corporate", "concept", "image"),
        ("Customer Segment Research Board", "برد پژوهش بخش‌های مشتری", "لوحة بحث شرائح العملاء", "content", "demo", "image"),
        ("Competitor Positioning Matrix", "ماتریس جایگاه‌سازی رقبا", "مصفوفة تموضع المنافسين", "brand", "demo", "image"),
        ("Launch Readiness Checklist", "چک‌لیست آمادگی راه‌اندازی", "قائمة جهوزية الإطلاق", "corporate", "in_house", "image"),
        ("Business Model Canvas Study", "مطالعه بوم مدل کسب‌وکار", "دراسة نموذج العمل التجاري", "content", "concept", "image"),
        ("Market Prioritization Dashboard", "داشبورد اولویت‌بندی بازار", "لوحة أولويات الأسواق", "corporate", "demo", "dashboard"),
        ("Strategic Roadmap Concept", "مفهوم نقشه راه استراتژیک", "مفهوم خارطة الطريق الاستراتيجية", "content", "concept", "image"),
    ],
    "creative": [
        ("Brand Identity Concept — Retail", "مفهوم هویت برند — خرده‌فروشی", "مفهوم هوية العلامة — التجزئة", "brand", "concept", "image"),
        ("Brand Identity Concept — Hospitality", "مفهوم هویت برند — مهمان‌نوازی", "مفهوم هوية العلامة — الضيافة", "brand", "concept", "image"),
        ("Logo Exploration Sheet", "برگ اکتشاف لوگو", "ورقة استكشاف الشعار", "brand", "demo", "image"),
        ("Packaging Concept — Premium Dates", "مفهوم بسته‌بندی — خرمای ممتاز", "مفهوم التغليف — تمور فاخرة", "brand", "concept", "image"),
        ("Social Campaign Art Direction", "هدایت هنری کمپین اجتماعی", "الإدارة الفنية لحملة اجتماعية", "content", "demo", "image"),
        ("Product Photography Moodboard", "موودبورد عکاسی محصول", "لوحة مزاج تصوير المنتجات", "photography", "concept", "image"),
        ("Corporate Video Storyboard", "استوری‌بورد ویدئوی شرکتی", "قصة مصورة لفيديو مؤسسي", "videography", "demo", "video"),
        ("Brand Guidelines Spread", "صفحه‌های راهنمای برند", "صفحات دليل العلامة", "brand", "demo", "image"),
        ("Office Environment Photo Series", "مجموعه عکس فضای اداری", "سلسلة صور بيئة المكتب", "photography", "concept", "image"),
        ("Event Booth Design Concept", "مفهوم طراحی غرفه رویداد", "مفهوم تصميم جناح فعالية", "corporate", "concept", "image"),
        ("Reels Content Storyboard", "استوری‌بورد محتوای ریلز", "قصة مصورة لمحتوى الريلز", "videography", "demo", "video"),
        ("Menu & Print Collateral Concept", "مفهوم منو و اقلام چاپی", "مفهوم القائمة والمطبوعات", "brand", "concept", "image"),
    ],
    "marketing": [
        ("Ramadan Campaign Concept", "مفهوم کمپین رمضان", "مفهوم حملة رمضان", "content", "concept", "image"),
        ("Product Launch Campaign Plan", "طرح کمپین راه‌اندازی محصول", "خطة حملة إطلاق منتج", "content", "demo", "image"),
        ("Social Content Calendar", "تقویم محتوای شبکه‌های اجتماعی", "تقویم محتوى التواصل الاجتماعي", "content", "demo", "image"),
        ("Lead Funnel Mapping Board", "برد نقشه قیف سرنخ", "لوحة خريطة قمع العملاء المحتملين", "corporate", "concept", "image"),
        ("Customer Journey Map", "نقشه سفر مشتری", "خريطة رحلة العميل", "corporate", "demo", "image"),
        ("Local Search Visibility Audit", "بررسی دیده‌شدن در جستجوی محلی", "تدقيق الظهور في البحث المحلي", "content", "in_house", "image"),
        ("Creative Ad Variations Board", "برد نسخه‌های خلاقانه آگهی", "لوحة نسخ الإعلان الإبداعية", "content", "concept", "image"),
        ("Email Nurture Flow Concept", "مفهوم جریان پرورش مشتری با ایمیل", "مفهوم تدفق رعاية العملاء بالبريد", "content", "concept", "image"),
        ("Influencer Brief Template", "قالب بریف اینفلوئنسر", "قالب موجز المؤثرين", "content", "in_house", "image"),
        ("Event Activation Checklist", "چک‌لیست فعال‌سازی رویداد", "قائمة تفعيل الفعالية", "corporate", "demo", "image"),
        ("PR Announcement Draft Concept", "مفهوم پیش‌نویس اطلاعیه رسانه‌ای", "مفهوم مسودة إعلان صحفي", "content", "demo", "image"),
        ("Campaign Performance Snapshot", "خلاصه عملکرد کمپین", "لمحة أداء الحملة", "corporate", "demo", "dashboard"),
        ("Brand Voice & Messaging Guide", "راهنمای لحن و پیام برند", "دليل صوت العلامة والرسائل", "brand", "concept", "image"),
    ],
    "digital": [
        ("Business Dashboard Concept", "مفهوم داشبورد کسب‌وکار", "مفهوم لوحة معلومات الأعمال", "corporate", "concept", "dashboard"),
        ("CRM Pipeline Workflow Demo", "دموی گردش کار قیف CRM", "عرض تدفق مراحل إدارة العملاء", "corporate", "demo", "website"),
        ("WhatsApp Lead Routing Concept", "مفهوم مسیریابی سرنخ واتساپ", "مفهوم توجيه العملاء عبر واتساب", "corporate", "concept", "image"),
        ("Website Landing Page Demo", "دموی صفحه فرود وب‌سایت", "عرض صفحة هبوط الموقع", "brand", "demo", "website"),
        ("Booking Flow Interface Concept", "مفهوم رابط جریان رزرو", "مفهوم واجهة تدفق الحجز", "brand", "concept", "website"),
        ("Sales Report Automation Demo", "دموی اتوماسیون گزارش فروش", "عرض أتمتة تقرير المبيعات", "corporate", "demo", "dashboard"),
        ("AI Assistant Knowledge Base Demo", "دموی پایگاه دانش دستیار هوش مصنوعی", "عرض قاعدة معرفة مساعد الذكاء الاصطناعي", "content", "demo", "website"),
        ("Customer Portal Wireframe", "وایرفریم پورتال مشتری", "إطار بوابة العملاء", "corporate", "concept", "image"),
        ("Data Integration Architecture Sketch", "طرح معماری یکپارچه‌سازی داده", "مخطط هيكلة تكامل البيانات", "corporate", "concept", "image"),
        ("Campaign Tracking Dashboard Demo", "دموی داشبورد پیگیری کمپین", "عرض لوحة تتبع الحملات", "corporate", "demo", "dashboard"),
        ("E-commerce Product Page Concept", "مفهوم صفحه محصول فروشگاه اینترنتی", "مفهوم صفحة منتج المتجر الإلكتروني", "brand", "concept", "website"),
    ],
}

DIVISION_DESCRIPTIONS = {
    "strategy": {
        "en": "Concept or demo exploration for planning purposes — not a client engagement or published result.",
        "fa": "بررسی مفهومی یا نمایشی برای برنامه‌ریزی — نه همکاری مشتری یا نتیجه منتشرشده.",
        "ar": "استكشاف تصوري أو تجريبي لأغراض التخطيط — وليس تعاقداً مع عميل أو نتيجة منشورة.",
    },
    "creative": {
        "en": "Internal concept or demo cover prepared for portfolio demonstration. No client work is implied.",
        "fa": "کاور مفهومی یا نمایشی داخلی برای معرفی نمونه‌کار. هیچ کار مشتری القا نمی‌شود.",
        "ar": "غلاف تصوري أو تجريبي داخلي لعرض الأعمال. لا يُقصد به عمل أي عميل.",
    },
    "marketing": {
        "en": "Demo or internal planning artefact shown to illustrate capability — not live campaign data.",
        "fa": "نمونه نمایشی یا سند برنامه‌ریزی داخلی برای نشان دادن توانمندی — بدون داده کمپین واقعی.",
        "ar": "نموذج تجريبي أو مستند تخطيط داخلي لتوضيح القدرة — دون بيانات حملات حقيقية.",
    },
    "digital": {
        "en": "Interface or workflow concept/demo for illustration only — no live client system is represented.",
        "fa": "مفهوم یا دموی رابط/گردش کار تنها برای نمایش — هیچ سامانه واقعی مشتری نمایش داده نمی‌شود.",
        "ar": "مفهوم أو عرض تجريبي لواجهة أو سير عمل للتوضيح فقط — دون تمثيل أي نظام عميل حقيقي.",
    },
}

DOCS = [
    {
        "slug": "company-profile-en", "doc_type": "profile", "language": "en", "order": 1,
        "title_en": "AM Business Company Profile", "title_fa": "پروفایل شرکت ای ام بیزینس",
        "title_ar": "ملف شركة إي إم بيزنس",
        "description_en": "Company overview, integrated divisions, capabilities and how AM Business works.",
        "description_fa": "معرفی شرکت، بخش‌های یکپارچه، قابلیت‌ها و روش کار ای ام بیزینس.",
        "description_ar": "نبذة عن الشركة وأقسامها المتكاملة وقدراتها وطريقة عملها.",
        "file": "connect/company-profile-en.pdf",
        "download_filename": "AM-Business-Company-Profile-EN.pdf",
    },
    {
        "slug": "company-profile-ar", "doc_type": "profile", "language": "ar", "order": 2,
        "title_en": "AM Business Company Profile (Arabic)", "title_fa": "پروفایل شرکت ای ام بیزینس (عربی)",
        "title_ar": "ملف شركة إي إم بيزنس",
        "description_en": "Arabic edition of the company overview, divisions, capabilities and approach.",
        "description_fa": "نسخه عربی معرفی شرکت، بخش‌ها، قابلیت‌ها و رویکرد.",
        "description_ar": "النسخة العربية من نبذة الشركة وأقسامها وقدراتها ومنهجها.",
        "file": "connect/company-profile-ar.pdf",
        "download_filename": "AM-Business-Company-Profile-AR.pdf",
    },
    {
        "slug": "one-pager-en", "doc_type": "one_pager", "language": "en", "order": 3,
        "title_en": "AM Business Integrated One-Pager", "title_fa": "وان‌پیجر یکپارچه ای ام بیزینس",
        "title_ar": "الملف المختصر المتكامل لإي إم بيزنس",
        "description_en": "A concise single-page overview of the four integrated divisions and engagement models.",
        "description_fa": "مرور مختصر یک‌صفحه‌ای از چهار بخش یکپارچه و مدل‌های همکاری.",
        "description_ar": "نظرة موجزة في صفحة واحدة على الأقسام الأربعة المتكاملة ونماذج التعاون.",
        "file": "connect/one-pager-en.pdf",
        "download_filename": "AM-Business-Integrated-One-Pager-EN.pdf",
    },
    {
        "slug": "one-pager-ar", "doc_type": "one_pager", "language": "ar", "order": 4,
        "title_en": "AM Business Integrated One-Pager (Arabic)", "title_fa": "وان‌پیجر یکپارچه ای ام بیزینس (عربی)",
        "title_ar": "الملف المختصر المتكامل لإي إم بيزنس",
        "description_en": "Arabic edition of the single-page overview of divisions and engagement models.",
        "description_fa": "نسخه عربی مرور یک‌صفحه‌ای بخش‌ها و مدل‌های همکاری.",
        "description_ar": "النسخة العربية للنظرة الموجزة على الأقسام ونماذج التعاون.",
        "file": "connect/one-pager-ar.pdf",
        "download_filename": "AM-Business-Integrated-One-Pager-AR.pdf",
    },
]

SVG_COLORS = [
    ("#24082f", "#400A56", "#EBCD6A"),
    ("#2b1233", "#5a1276", "#F3DC8C"),
    ("#17121A", "#400A56", "#B4751B"),
    ("#400A56", "#24082f", "#EBCD6A"),
]


def translated(path, lang):
    return get_copy(path, lang, "")


def write_cover(path, title, division, index):
    import html
    bg1, bg2, accent = SVG_COLORS[index % len(SVG_COLORS)]
    safe_title = html.escape(title[:42])
    label = f"{division.upper()} · CONCEPT / DEMO"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" role="img" aria-label="{html.escape(title)}">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient>
</defs>
<rect width="1200" height="675" fill="url(#g)"/>
<circle cx="1010" cy="140" r="230" fill="none" stroke="{accent}" stroke-opacity=".28" stroke-width="2"/>
<circle cx="1010" cy="140" r="150" fill="none" stroke="{accent}" stroke-opacity=".22" stroke-width="2"/>
<circle cx="1010" cy="140" r="70" fill="{accent}" fill-opacity=".12"/>
<rect x="70" y="70" width="64" height="4" fill="{accent}"/>
<text x="70" y="116" fill="{accent}" font-family="Montserrat, Arial, sans-serif" font-size="22" font-weight="700" letter-spacing="5">{label}</text>
<text x="70" y="390" fill="#F8F5F0" font-family="Montserrat, Arial, sans-serif" font-size="54" font-weight="800">{safe_title}</text>
<text x="70" y="452" fill="#E4DCE6" font-family="Montserrat, Arial, sans-serif" font-size="24" font-weight="500">AM Business — {division.title()} capability illustration</text>
<rect x="70" y="560" width="230" height="54" rx="27" fill="none" stroke="{accent}" stroke-width="2"/>
<text x="185" y="595" text-anchor="middle" fill="{accent}" font-family="Montserrat, Arial, sans-serif" font-size="20" font-weight="700">Illustrative only</text>
<text x="1130" y="620" text-anchor="end" fill="#E4DCE6" font-family="Montserrat, Arial, sans-serif" font-size="18">{index:02d} / 44</text>
</svg>'''
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")


class Command(BaseCommand):
    help = "Seed Rev 1.4 solutions, leadership, industries, Connect documents, social links and demo/concept galleries"

    def handle(self, *args, **options):
        report = {}

        # 1. Solutions copy (approved content.py is the single source)
        sol_count = 0
        for order, key in enumerate(("launch", "boost", "next", "icon"), start=1):
            base = f"solutions.solutions.{order - 1}"
            row = {"name_en": f"AM {key.title()}"}
            for lang in LANGS:
                suffix = f"_{lang}"
                row[f"name{suffix}"] = translated(f"{base}.name", lang) or row["name_en"]
                row[f"tagline{suffix}"] = translated(f"{base}.tagline", lang)
                row[f"intro{suffix}"] = translated(f"{base}.intro", lang)
                row[f"signs{suffix}"] = "\n".join(translated(f"{base}.signals", lang) or [])
                row[f"why{suffix}"] = translated(f"{base}.why", lang)
                row[f"without{suffix}"] = translated(f"{base}.without", lang)
                row[f"approach{suffix}"] = " → ".join(translated(f"{base}.flow", lang) or [])
                row[f"capabilities{suffix}"] = "; ".join(translated(f"{base}.caps", lang) or [])
                situation = get_copy("solutions.situations", lang)
                entry = situation[order - 1] if order - 1 < len(situation) else {}
                row[f"situation{suffix}"] = entry.get("line", "")
                row[f"situation_tags{suffix}"] = entry.get("detail", "")
            row.update({"order": order, "is_active": True})
            Solution.objects.update_or_create(key=key, defaults=row)
            sol_count += 1
        report["solutions"] = sol_count

        # 2. Industries — exact six, exact order
        ind_count = 0
        seen = []
        for order in range(6):
            names = {lang: translated(f"about.industries_items.{order}.name", lang) for lang in LANGS}
            if not names["en"]:
                continue
            obj, _ = Industry.objects.update_or_create(
                name_en=names["en"],
                defaults={"name_fa": names["fa"], "name_ar": names["ar"],
                          "order": order, "is_active": True},
            )
            seen.append(obj.pk)
            ind_count += 1
        Industry.objects.exclude(pk__in=seen).update(is_active=False)
        report["industries"] = ind_count

        # 3. Leadership — exactly two named people
        roles = get_copy("about.leadership_roles", "en") or []
        leader_names = []
        for order, entry in enumerate(roles):
            en = get_copy("about.leadership_roles", "en")[order]
            fa = get_copy("about.leadership_roles", "fa")[order]
            ar = get_copy("about.leadership_roles", "ar")[order]
            match = {"name_en": en["name"]}
            defaults = {
                "role": "executive", "order": order, "is_active": True,
                "title_en": en["role_title"], "title_fa": fa["role_title"], "title_ar": ar["role_title"],
                "name_fa": fa["name"], "name_ar": ar["name"],
                "bio_en": en["bio"], "bio_fa": fa["bio"], "bio_ar": ar["bio"],
                "responsibilities_en": en["text"], "responsibilities_fa": fa["text"],
                "responsibilities_ar": ar["text"],
            }
            # avoid duplicate rows if an older seed used a different title
            existing = LeadershipRole.objects.filter(name_en=en["name"]).order_by("id").first()
            if existing:
                for k, v in defaults.items():
                    setattr(existing, k, v)
                existing.save()
                obj = existing
            else:
                obj = LeadershipRole.objects.create(name_en=en["name"], **defaults)
            leader_names.append(obj.pk)
        LeadershipRole.objects.exclude(pk__in=leader_names).update(is_active=False)
        report["leadership"] = len(leader_names)

        # 4. Site settings + official social links
        site = SiteSettings.objects.first() or SiteSettings.objects.create()
        site.footer_phone = site.footer_phone or "+968 94 749 749"
        site.footer_email = "info@ambusinessintl.com"
        site.footer_instagram = "ambusinessintl"
        site.footer_linkedin = site.footer_linkedin or "showcase/ambusinessintl"
        site.notify_email = site.notify_email or "info@ambusinessintl.com"
        if not site.official_website:
            site.official_website = "https://ambusinessintl.com"
        site.save()
        socials = [
            ("linkedin", "https://www.linkedin.com/showcase/ambusinessintl/", 1),
            ("instagram", "https://www.instagram.com/ambusinessintl/", 2),
            ("whatsapp", "https://wa.me/96894749749", 3),
            ("email", "mailto:info@ambusinessintl.com", 4),
        ]
        for platform, url, order in socials:
            row = SocialLink.objects.filter(platform=platform).order_by("id").first()
            if row:
                row.url, row.is_active, row.order = url, True, order
                row.save()
            else:
                SocialLink.objects.create(platform=platform, url=url, is_active=True, order=order)
        report["socials"] = len(socials)

        # 5. Connect documents (metadata + stable private file path)
        doc_count = 0
        for data in DOCS:
            file_name = data["file"]
            defaults = {k: v for k, v in data.items() if k not in ("slug", "file")}
            defaults.update({"file": file_name, "is_active": True})
            CompanyDocument.objects.update_or_create(slug=data["slug"], defaults=defaults)
            doc_count += 1
        report["documents"] = doc_count

        # 6. Honest demo/concept portfolio galleries (8/12/13/11)
        from pathlib import Path
        media_work = Path(settings.MEDIA_ROOT) / "work"
        gallery_count = 0
        global_index = 0
        for division, items in GALLERY.items():
            for i, (title_en, title_fa, title_ar, category, ptype, output) in enumerate(items, start=1):
                global_index += 1
                slug = f"concept-{division}-{i:02d}"
                cover_name = f"{slug}.svg"
                write_cover(media_work / cover_name, title_en, division, global_index)
                desc = DIVISION_DESCRIPTIONS[division]
                defaults = {
                    "title_en": title_en, "title_fa": title_fa, "title_ar": title_ar,
                    "description_en": desc["en"], "description_fa": desc["fa"], "description_ar": desc["ar"],
                    "alt_en": f"{title_en} — illustrative concept cover",
                    "alt_fa": f"{title_fa} — کاور مفهومی نمایشی",
                    "alt_ar": f"{title_ar} — غلاف تصوري توضيحي",
                    "category": category,
                    "category_label_en": dict(WorkItem.CATEGORY_CHOICES).get(category, category),
                    "category_label_fa": {"videography": "ویدئو", "photography": "عکاسی", "brand": "برند و طراحی", "content": "تولید محتوا", "corporate": "خلاقیت شرکتی"}.get(category, ""),
                    "category_label_ar": {"videography": "فيديو", "photography": "تصوير", "brand": "العلامة والتصميم", "content": "إنتاج المحتوى", "corporate": "إبداع مؤسسي"}.get(category, ""),
                    "image": f"work/{cover_name}",
                    "division": division,
                    "project_type": ptype,
                    "access_level": "public",
                    "output_type": output,
                    "external_link": "",
                    "video_url": "",
                    "is_featured": i <= 2,
                    "is_active": True,
                    "is_public_approved": False,
                    "order": global_index,
                }
                match = {"title_en": title_en}
                existing = WorkItem.objects.filter(**match).order_by("id").first()
                if existing:
                    # Built-in concept/demo covers stay hidden; never overwrite a
                    # management approval or real deliverables on a re-run.
                    for k, v in defaults.items():
                        if k in ("is_public_approved", "year", "deliverables_en", "deliverables_fa", "deliverables_ar"):
                            continue
                        setattr(existing, k, v)
                    existing.save()
                else:
                    WorkItem.objects.create(**defaults)
                gallery_count += 1
        report["gallery_items_hidden"] = gallery_count

        # 7. Navigation canonical order (Connect stays out of the main menu)
        from core.repairs import normalize_navigation
        normalize_navigation()

        self.stdout.write(self.style.SUCCESS(
            "Rev 1.4 seed complete — " + ", ".join(f"{k}: {v}" for k, v in report.items())
        ))
