"""Approved website copy for AM Business.

The English strings below are transcribed from the client handoff
``AM_Business_Website_FINAL_Designer_Handoff_2027_REV1.2_FA_EN.pdf``
(Rev 1.2, 08 December 2026), which supersedes the earlier v1.0 document.
The handoff states that the approved English copy is authoritative and must
not be edited or expanded by the implementer.

Where Rev 1.2 itself is internally inconsistent (for example the p.19 "How We
Work" mockup, which contradicts the p.26 approved copy), the approved copy
wins and the deviation is noted at the point of use.

Persian and Arabic are translations of that approved copy.  When a
translation is omitted the English string is used as the fallback, so the
site never renders an empty label.

Usage from a template::

    {% txt "about.hero.title" %}
    {% txt_list "about.standards.items" as standards %}
"""

from core.models import SUPPORTED_LANGUAGES, DEFAULT_LANGUAGE


def t(en, fa="", ar=""):
    """One trilingual string with an English fallback."""
    return {"en": en, "fa": fa or en, "ar": ar or en}


def obj(**kwargs):
    """A small structured object (title/text, name/items, …)."""
    return dict(kwargs)


# ────────────────────────────────────────────────────────────────────────
#  Shared strings
# ────────────────────────────────────────────────────────────────────────
COMMON = {
    "btn_discuss": t("Discuss Your Project", "گفتگوی پروژه", "ناقش مشروعك"),
    "btn_discuss_my_project": t("Discuss My Project", "درباره پروژهام گفتگو کنید", "ناقش مشروعي"),
    "btn_build": t("Build Your Request", "درخواست خود را بسازید", "أنشئ طلبك"),
    "btn_request_proposal": t("Request a Proposal", "درخواست پیشنهاد", "اطلب عرضاً"),
    "btn_find_solution": t("Find the Right Solution", "راهکار مناسب را پیدا کنید", "اعثر على الحل المناسب"),
    "btn_explore_solutions": t("Explore Business Solutions", "مشاهده راهکارهای کسبوکار", "استكشف حلول الأعمال"),
    "btn_view_work": t("View Work", "مشاهده نمونهکارها", "عرض الأعمال"),
    "btn_learn_more": t("Learn More", "بیشتر بدانید", "اعرف المزيد"),
    "btn_explore": t("Explore", "مشاهده", "استكشف"),
    "btn_send_message": t("Send Message", "ارسال پیام", "إرسال الرسالة"),
    "brand_signature": t("From Vision to Success.", "از چشمانداز تا موفقیت.", "من الرؤية إلى النجاح."),
    "scope_disclaimer": t(
        "The services listed above are potential capabilities, not fixed inclusions or promised outcomes. "
        "The actual scope is defined during Discovery / Diagnosis.",
        "خدمات فهرستشده در بالا قابلیتهای بالقوه هستند، نه اقلام ثابت یا نتایج تضمینشده. "
        "دامنه واقعی کار در مرحله کشف و تشخیص تعیین میشود.",
        "الخدمات المذكورة أعلاه قدرات محتملة وليست عناصر ثابتة أو نتائج موعودة. "
        "يُحدد النطاق الفعلي خلال مرحلة الاكتشاف والتشخيص.",
    ),
    "privacy_microcopy": t(
        "By submitting this form, you agree to be contacted by AM Business regarding your inquiry. "
        "Your information will be handled in accordance with our Privacy Policy.",
        "با ارسال این فرم، موافقت میکنید که ای ام بیزینس درباره درخواستتان با شما تماس بگیرد. "
        "اطلاعات شما مطابق با سیاست حفظ حریم خصوصی ما پردازش خواهد شد.",
        "بإرسال هذا النموذج، توافق على أن يتواصل معك إي إم بيزنس بخصوص استفسارك. "
        "ستُعامل بياناتك وفقاً لسياسة الخصوصية لدينا.",
    ),
    "label_potential_capabilities": t("Potential Capabilities", "قابلیتهای بالقوه", "القدرات المحتملة"),
    "label_you_may_need": t("You May Need This If", "ممکن است به این راهکار نیاز داشته باشید اگر", "قد تحتاج هذا الحل إذا"),
    "label_why_solution": t("Why This Solution?", "چرا این راهکار؟", "لماذا هذا الحل؟"),
    "label_risk": t("What Can Happen Without a Clear Approach?", "بدون رویکردی روشن چه رخ میدهد؟", "ما الذي قد يحدث دون نهج واضح؟"),
    "label_approach": t("How AM Business Approaches It", "رویکرد ای ام بیزینس", "كيف يتعامل إي إم بيزنس مع ذلك"),
    "consent_label": t(
        "I agree to be contacted by AM Business regarding my inquiry. My information will be handled in accordance with the Privacy Policy.",
        "موافقم که ای ام بیزینس درباره درخواستم با من تماس بگیرد. اطلاعات من مطابق سیاست حفظ حریم خصوصی پردازش خواهد شد.",
        "أوافق على أن يتواصل معي إي إم بيزنس بخصوص استفساري. ستُعامل معلوماتي وفقاً لسياسة الخصوصية.",
    ),
    "sending": t("Sending...", "در حال ارسال...", "جارٍ الإرسال..."),
    "view": t("View", "مشاهده", "عرض"),
    "download": t("Download", "دانلود", "تنزيل"),
    "all": t("All", "همه", "الكل"),
    "change_selection": t("Change selection", "تغییر انتخاب", "تغيير الاختيار"),
    "interested_in": t("Interested in", "علاقه‌مند به", "مهتم بـ"),
}

# ────────────────────────────────────────────────────────────────────────
#  HOME — final CTA (page 13)
# ────────────────────────────────────────────────────────────────────────
HOME_CTA = {
    "eyebrow": t("Let's Start", "آغاز کنیم", "لنبدأ"),
    "title": t("Ready to Move Your Business Forward?", "آمادهاید کسبوکارتان را به جلو ببرید؟", "هل أنت مستعد للمضي بأعمالك قدماً؟"),
    "text": t(
        "Tell us where your business is today and where you want it to go. We'll help you identify the right next step.",
        "بگویید کسبوکارتان امروز کجاست و میخواهید به کجا برسد. ما به شما کمک میکنیم قدم بعدی درست را پیدا کنید.",
        "أخبرنا أين تقف أعمالك اليوم وإلى أين تريد أن تصل. سنساعدك على تحديد الخطوة التالية الصحيحة.",
    ),
    "button": t("Discuss Your Project", "گفتگوی پروژه", "ناقش مشروعك"),
}

# ────────────────────────────────────────────────────────────────────────
#  ABOUT (pages 15–17)
# ────────────────────────────────────────────────────────────────────────
ABOUT = {
    "hero_eyebrow": t("ABOUT AM BUSINESS", "درباره ای ام بیزینس", "عن إي إم بيزنس"),
    "hero_title": t("Built for Better Business.", "ساختهشده برای کسبوکاری بهتر.", "بُنيت لأعمال أفضل."),
    "hero_p1": t(
        "AM Business is an integrated business growth and transformation company based in the Sultanate of Oman, "
        "serving businesses, founders, organizations, and institutions across the GCC.",
        "ای ام بیزینس یک شرکت یکپارچه رشد و تحول کسبوکار مستقر در سلطنت عمان است که به کسبوکارها، "
        "بنیانگذاران، سازمانها و نهادها در سراسر کشورهای خلیج فارس خدمات ارائه میدهد.",
        "إي إم بيزنس شركة متكاملة لنمو الأعمال وتحويلها مقرها سلطنة عُمان، تخدم الشركات والمؤسسين "
        "والمنظمات والمؤسسات في مختلف دول مجلس التعاون الخليجي.",
    ),
    "hero_p2": t(
        "We operate as a strategic growth partner, bringing together research, strategy, creativity, marketing, "
        "digital capabilities, and AI within one connected business model.",
        "ما بهعنوان شریک رشد استراتژیک فعالیت میکنیم و پژوهش، استراتژی، خلاقیت، بازاریابی، "
        "قابلیتهای دیجیتال و هوش مصنوعی را در قالب یک مدل کسبوکار پیوسته کنار هم قرار میدهیم.",
        "نعمل كشريك نمو استراتيجي، نجمع بين البحث والاستراتيجية والإبداع والتسويق والقدرات الرقمية "
        "والذكاء الاصطناعي ضمن نموذج أعمال واحد متكامل.",
    ),
    "hero_tagline": t("From Vision to Success.", "از چشم‌انداز تا موفقیت.", "من الرؤية إلى النجاح."),
    "hero_line": t("Oman-Based. GCC-Focused.", "مستقر در عمان. متمرکز بر خلیج فارس.", "قاعدة في عُمان. تركيز على الخليج."),
    "profile_link": t("Download Company Profile", "دانلود پروفایل شرکت", "تنزيل ملف الشركة"),
    "connect_link": t("AM Business Connect", "ای ام بیزینس کانکت", "إي إم بيزنس كونكت"),
    "connect_intro": t("Company documents and selected work examples in one shareable page.",
                       "اسناد شرکت و نمونه‌های منتخب کار در یک صفحه قابل اشتراک‌گذاری.",
                       "وثائق الشركة وأمثلة مختارة من الأعمال في صفحة واحدة قابلة للمشاركة."),

    "who_title": t("Who We Are", "ما کیستیم", "من نحن"),
    "model_eyebrow": t("Our Business Model", "مدل کسب‌وکار ما", "نموذج أعمالنا"),
    "who_p1": t(
        "AM Business helps ambitious businesses and organizations make better decisions, build stronger brands, "
        "strengthen their market position, develop smarter capabilities, and accelerate sustainable growth.",
        "ای ام بیزینس به کسبوکارها و سازمانهای بلندپرواز کمک میکند تصمیمات بهتری بگیرند، برندهای قویتری "
        "بسازند، جایگاه بازار خود را تقویت کنند، قابلیتهای هوشمندانهتری پرورش دهند و رشد پایدار را شتاب دهند.",
        "يساعد إي إم بيزنس الشركات والمنظمات الطموحة على اتخاذ قرارات أفضل وبناء علامات أقوى وتعزيز "
        "موقعها في السوق وتطوير قدرات أذكى وتسريع النمو المستدام.",
    ),
    "who_p2": t(
        "Clients may engage AM Business through focused specialized services or through integrated business "
        "solutions, depending on the nature of their needs and business challenges.",
        "مشتریان میتوانند بسته به ماهیت نیازها و چالشهای کسبوکارشان، از خدمات تخصصی متمرکز یا "
        "راهکارهای یکپارچه کسبوکار ای ام بیزینس بهرهمند شوند.",
        "يمكن للعملاء التعامل مع إي إم بيزنس عبر خدمات متخصصة مركزة أو عبر حلول أعمال متكاملة، "
        "بحسب طبيعة احتياجاتهم وتحدياتهم.",
    ),
    "who_p3": t(
        "Our role goes beyond delivering isolated activities. We look at the broader business context and connect "
        "the capabilities that can create the greatest value for each engagement.",
        "نقش ما فراتر از انجام فعالیتهای پراکنده است. ما به بستر گستردهتر کسبوکار نگاه میکنیم "
        "و قابلیتهایی را به هم پیوند میدهیم که بیشترین ارزش را برای هر همکاری ایجاد میکنند.",
        "دورنا يتجاوز تنفيذ أنشطة معزولة. ننظر إلى السياق الأوسع للأعمال ونربط القدرات القادرة على "
        "تحقيق أكبر قيمة لكل تعاقد.",
    ),

    "role_eyebrow": t("OUR ROLE", "نقش ما", "دورنا"),
    "role_title": t("One Integrated Strategic Growth Partner.", "یک شریک یکپارچه رشد استراتژیک.", "شريك نمو استراتيجي متكامل واحد."),
    "role_p1": t(
        "AM Business connects business intelligence and strategic direction with creative execution, marketing, "
        "growth, digital solutions, and AI.",
        "ای ام بیزینس هوش کسبوکار و جهتگیری استراتژیک را با اجرای خلاقانه، بازاریابی، رشد، "
        "راهکارهای دیجیتال و هوش مصنوعی پیوند میدهد.",
        "يربط إي إم بيزنس بين ذكاء الأعمال والتوجه الاستراتيجي من جهة، والتنفيذ الإبداعي والتسويق "
        "والنمو والحلول الرقمية والذكاء الاصطناعي من جهة أخرى.",
    ),
    "role_p2": t(
        "Rather than treating consulting, creativity, marketing, and technology as disconnected disciplines, we "
        "bring the relevant capabilities together when integration creates greater value for the client.",
        "ما مشاوره، خلاقیت، بازاریابی و فناوری را بهعنوان حوزههای جدا از هم در نظر نمیگیریم؛ "
        "بلکه هنگامی که یکپارچگی ارزش بیشتری برای مشتری میآفریند، قابلیتهای مرتبط را کنار هم میگذاریم.",
        "بدلاً من التعامل مع الاستشارات والإبداع والتسويق والتقنية كتخصصات منفصلة، نجمع القدرات "
        "ذات الصلة عندما يخلق التكامل قيمة أكبر للعميل.",
    ),

    "vm_vision_label": t("OUR VISION", "چشمانداز ما", "رؤيتنا"),
    "vm_vision": t(
        "To become the GCC's most trusted and leading business growth partner, combining strategy, research, "
        "creativity, marketing, digital capabilities, and AI to help organizations grow, innovate, and lead their markets.",
        "تبدیل شدن به معتمدترین و پیشروترین شریک رشد کسبوکار در منطقه خلیج فارس؛ با تلفیق استراتژی، "
        "پژوهش، خلاقیت، بازاریابی، قابلیتهای دیجیتال و هوش مصنوعی برای کمک به سازمانها در رشد، "
        "نوآوری و پیشتازی در بازارهایشان.",
        "أن نصبح شريك النمو الأكثر ثقة وريادة في دول الخليج، من خلال الجمع بين الاستراتيجية والبحث "
        "والإبداع والتسويق والقدرات الرقمية والذكاء الاصطناعي لمساعدة المؤسسات على النمو والابتكار "
        "وقيادة أسواقها.",
    ),
    "vm_mission_label": t("OUR MISSION", "مأموریت ما", "مهمتنا"),
    "vm_mission": t(
        "To help businesses, founders, organizations, and institutions across the GCC make better decisions, build "
        "stronger brands, accelerate sustainable growth, and achieve measurable business results through integrated "
        "research, strategy, creative, marketing, digital, and AI solutions.",
        "کمک به کسبوکارها، بنیانگذاران، سازمانها و نهادهای سراسر خلیج فارس برای گرفتن تصمیمات بهتر، "
        "ساختن برندهای قویتر، شتاب دادن به رشد پایدار و دستیابی به نتایج قابلسنجش، از طریق راهکارهای "
        "یکپارچه پژوهش، استراتژی، خلاقیت، بازاریابی، دیجیتال و هوش مصنوعی.",
        "مساعدة الشركات والمؤسسين والمنظمات والمؤسسات في دول الخليج على اتخاذ قرارات أفضل وبناء علامات "
        "أقوى وتسريع النمو المستدام وتحقيق نتائج أعمال قابلة للقياس، من خلال حلول متكاملة في البحث "
        "والاستراتيجية والإبداع والتسويق والرقمنة والذكاء الاصطناعي.",
    ),

    "org_title": t("One Company. Multiple Specialist Functions.", "یک شرکت. چندین کارکرد تخصصی.", "شركة واحدة. وظائف تخصصية متعددة."),
    "org_intro": t(
        "AM Business is structured around integrated business functions that work together according to the needs "
        "of each engagement.",
        "ساختار ای ام بیزینس حول کارکردهای یکپارچهای شکل گرفته که بسته به نیاز هر همکاری در کنار هم کار میکنند.",
        "يُبنى هيكل إي إم بيزنس حول وظائف أعمال متكاملة تعمل معاً وفقاً لاحتياجات كل تعاقد.",
    ),
    "org_head_label": t("AM BUSINESS — Executive Leadership", "ای ام بیزینس — رهبری اجرایی", "إي إم بيزنس — القيادة التنفيذية"),
    "org_head_desc": t("Vision / Governance / Strategy / Growth / Partnerships",
                       "چشمانداز / حاکمیت / استراتژی / رشد / مشارکتها",
                       "الرؤية / الحوكمة / الاستراتيجية / النمو / الشراكات"),
    "org_divisions": [
        obj(
            name=t("AM Strategy & Advisory", "استراتژی و مشاوره ای ام", "إي إم للاستراتيجية والاستشارات"),
            items=[
                t("Research & Intelligence", "پژوهش و هوش کسبوکار", "البحث وذكاء الأعمال"),
                t("Business & Growth Strategy", "استراتژی کسبوکار و رشد", "استراتيجية الأعمال والنمو"),
                t("Market Entry & Expansion", "ورود به بازار و گسترش", "دخول السوق والتوسع"),
                t("Strategic Advisory", "مشاوره استراتژیک", "الاستشارات الاستراتيجية"),
            ],
        ),
        obj(
            name=t("AM Creative Studio", "استودیو خلاقیت ای ام", "إي إم للاستوديو الإبداعي"),
            items=[
                t("Brand & Identity", "برند و هویت", "العلامة والهوية"),
                t("Design", "طراحی", "التصميم"),
                t("Creative Direction", "جهتدهی خلاقانه", "التوجيه الإبداعي"),
                t("Photography", "عکاسی", "التصوير الفوتوغرافي"),
                t("Video & Production", "ویدئو و تولید", "الفيديو والإنتاج"),
            ],
        ),
        obj(
            name=t("AM Marketing & Growth", "بازاریابی و رشد ای ام", "إي إم للتسويق والنمو"),
            items=[
                t("Marketing Strategy & Planning", "استراتژی و برنامه ریزی بازاریابی", "استراتيجية التسويق والتخطيط"),
                t("Digital Marketing & Growth", "بازاریابی دیجیتال و رشد", "التسويق الرقمي والنمو"),
                t("Social Media & Content", "شبکههای اجتماعی و محتوا", "وسائل التواصل والمحتوى"),
                t("Communications & PR", "ارتباطات و روابط عمومی", "الاتصالات والعلاقات العامة"),
                t("Events & Activation", "رویدادها و فعالسازی", "الفعاليات والتفعيل"),
            ],
        ),
        obj(
            name=t("AM Digital & AI Solutions", "راهکارهای دیجیتال و هوش مصنوعی ای ام", "إي إم للحلول الرقمية والذكاء الاصطناعي"),
            items=[
                t("Digital Products & Platforms", "محصولات و بسترهای دیجیتال", "المنتجات والمنصات الرقمية"),
                t("CRM & Business Automation", "CRM و اتوماسیون کسبوکار", "إدارة علاقات العملاء والأتمتة"),
                t("AI & Intelligent Solutions", "هوش مصنوعی و راهکارهای هوشمند", "الذكاء الاصطناعي والحلول الذكية"),
                t("Data & Business Intelligence", "داده و هوش کسبوکار", "البيانات وذكاء الأعمال"),
                t("Systems & Digital Optimization", "سامانهها و بهینهسازی دیجیتال", "الأنظمة والتحسين الرقمي"),
            ],
        ),
    ],

    "delivery_title": t("Integrated Delivery. One Business Direction.", "اجرای یکپارچه. یک جهت کسبوکاری.", "تنفيذ متكامل. اتجاه أعمال واحد."),
    "delivery_p1": t(
        "AM Business leads each engagement through a coordinated delivery model, aligning strategy, creative "
        "execution, marketing, digital capabilities, and technology around the client's business objective.",
        "ای ام بیزینس هر همکاری را از طریق مدل اجرای هماهنگ هدایت میکند و استراتژی، اجرای خلاقانه، "
        "بازاریابی، قابلیتهای دیجیتال و فناوری را حول هدف کسبوکاری مشتری همسو میسازد.",
        "يقود إي إم بيزنس كل تعاقد عبر نموذج تنفيذ منسّق يوجّه الاستراتيجية والتنفيذ الإبداعي والتسويق "
        "والقدرات الرقمية والتقنية حول هدف العميل.",
    ),
    "delivery_p2": t(
        "Depending on the scope, projects may involve core internal functions, cross-functional teams, and selected "
        "specialist expertise — while AM Business maintains the overall direction, integration, and quality of the engagement.",
        "بسته به دامنه کار، پروژهها میتوانند شامل کارکردهای درونسازمانی، تیمهای میانرشتهای و تخصصهای "
        "منتخب باشند — در حالی که ای ام بیزینس مسئولیت جهتگیری کلی، یکپارچگی و کیفیت همکاری را حفظ میکند.",
        "بحسب النطاق، قد تشمل المشاريع وظائف داخلية أساسية وفرقاً متعددة التخصصات وخبرات متخصصة "
        "مختارة — مع احتفاظ إي إم بيزنس بالتوجيه العام والتكامل والجودة.",
    ),
    "delivery_flow": [
        t("Direction", "جهتدهی", "التوجيه"),
        t("Coordination", "هماهنگی", "التنسيق"),
        t("Delivery", "اجرا", "التنفيذ"),
        t("Quality", "کیفیت", "الجودة"),
    ],
    "delivery_note": t("The right expertise, configured around the engagement.",
                       "تخصص درست، پیکربندیشده حول هر همکاری.",
                       "الخبرة المناسبة، مُهيّأة حول كل تعاقد."),

    "industries_title": t("Selected Industry Focus", "حوزههای منتخب صنعت", "قطاعات مختارة"),
    "industries_items": [
        obj(name=t("Energy, Oil & Gas", "انرژی، نفت و گاز", "الطاقة والنفط والغاز")),
        obj(name=t("Real Estate & Property Development", "املاک و توسعه املاک", "العقارات والتطوير العقاري")),
        obj(name=t("Healthcare & Wellness", "سلامت و تندرستی", "الرعاية الصحية والعافية")),
        obj(name=t("Hospitality, Tourism & Lifestyle", "مهماننوازی، گردشگری و سبک زندگی", "الضيافة والسياحة وأسلوب الحياة")),
        obj(name=t("Premium & Luxury Consumer Businesses", "کسبوکارهای مصرفی ممتاز و لوکس", "الأعمال الاستهلاكية الفاخرة")),
        obj(name=t("Government & Public Sector", "دولت و بخش عمومی", "القطاع الحكومي والعام")),
    ],
    "industries_note": t(
        "AM Business also works with qualified clients in other sectors where there is a strong fit between client "
        "needs and our capabilities.",
        "ای ام بیزینس همچنین با مشتریان واجد شرایط در سایر بخشها، در جایی که تناسب قوی میان نیازهای "
        "مشتری و قابلیتهای ما وجود داشته باشد، همکاری میکند.",
        "يتعامل إي إم بيزنس أيضاً مع عملاء مؤهلين في قطاعات أخرى حيث يوجد توافق قوي بين احتياجاتهم "
        "وقدراتنا.",
    ),

    "gcc_title": t("Oman-Based. GCC-Focused.", "مستقر در عمان. متمرکز بر خلیج فارس.", "قاعدة في عُمان. تركيز على الخليج."),
    "gcc_p1": t("Based in Muscat, Sultanate of Oman, AM Business operates with a strategic focus on the GCC.",
                "ای ام بیزینس با استقرار در مسقط، سلطنت عمان، با تمرکز استراتژیک بر کشورهای خلیج فارس فعالیت میکند.",
                "يقع مقر إي إم بيزنس في مسقط بسلطنة عُمان، ويعمل بتركيز استراتيجي على دول مجلس التعاون الخليجي."),
    "gcc_p2": t(
        "Our regional perspective allows us to combine local market understanding with broader Gulf business thinking, "
        "cultural awareness, and growth opportunities.",
        "نگاه منطقهای ما امکان تلفیق شناخت بازار محلی با تفکر گستردهتر کسبوکاری خلیج، آگاهی فرهنگی "
        "و فرصتهای رشد را فراهم میکند.",
        "يتيح لنا منظورنا الإقليمي الجمع بين فهم السوق المحلي والتفكير الأوسع لأعمال الخليج "
        "والوعي الثقافي وفرص النمو.",
    ),

    # ── 09 — FOUNDER & CEO ──────────────────────────────────────────────
    # Rev 1.2, A-06: only the founder is presented on the site. The former
    # "Creative Director" / "Media Production Director" / "Functional
    # Leadership Across" cards were removed because they implied a management
    # roster the client never approved. That is a *scope* decision, not a
    # statement that other roles are illustrative or fictitious: Mr. Payam is
    # a real person with an official portrait in the Company Profile, he is
    # simply not introduced in this section.
    "leadership_title": t("Leadership", "رهبری", "القيادة"),
    "leadership_note": t(
        "AM Business is led by its founder and supported by specialist expertise configured around each engagement.",
        "ای ام بیزینس توسط بنیان‌گذار خود رهبری می‌شود و تخصص‌های تخصصی متناسب با هر پروژه پیرامون آن گرد می‌آیند.",
        "يقود إي إم بيزنس مؤسسها، بدعم من خبرات متخصصة تُهيَّأ حول كل ارتباط.",
    ),
    "leadership_roles": [
        obj(
            role_title=t("Founder & CEO", "بنیان‌گذار و مدیرعامل", "المؤسس والرئيس التنفيذي"),
            name=t("Dr. Ashkan Masoumian", "دکتر اشکان معصومیان", "د. أشكان معصوميان"),
            focus_label=t("Focus", "تمرکز", "التركيز"),
            text=t(
                "Business Strategy · Strategic Advisory · Business Development · Strategic Partnerships · GCC Growth",
                "استراتژی کسب‌وکار · مشاوره استراتژیک · توسعه کسب‌وکار · مشارکت‌های استراتژیک · رشد در خلیج فارس",
                "استراتيجية الأعمال · الاستشارات الاستراتيجية · تطوير الأعمال · الشراكات الاستراتيجية · النمو الخليجي",
            ),
            bio=t(
                "Leads the strategic direction, growth, major client relationships, and overall development of AM Business.",
                "رهبری جهت‌گیری استراتژیک، رشد، روابط با مشتریان کلیدی و توسعه کلی ای ام بیزینس.",
                "يقود التوجه الاستراتيجي والنمو وعلاقات العملاء الرئيسيين والتطوير الشامل لإي إم بيزنس.",
            ),
        ),
        obj(
            role_title=t("Operations & Project Delivery Manager", "مدیر عملیات و تحویل پروژه‌ها", "مدير العمليات وتسليم المشاريع"),
            name=t("Payam Yarkhodaie", "پیام یارخدایی", "بيام يارخدايي"),
            focus_label=t("Focus", "تمرکز", "التركيز"),
            text=t(
                "Operations Management · Project Coordination · Execution Follow-Up · Service Delivery · Workflow Organization",
                "مدیریت عملیات · هماهنگی پروژه‌ها · پیگیری اجرا · تحویل خدمات · سازمان‌دهی گردش کار",
                "إدارة العمليات · تنسيق المشاريع · متابعة التنفيذ · تسليم الخدمات · تنظيم سير العمل",
            ),
            bio=t(
                "Oversees internal operations, project coordination, execution flow, and service delivery across selected AM Business engagements.",
                "نظارت بر عملیات داخلی، هماهنگی پروژه‌ها، جریان اجرا و تحویل خدمات در همکاری‌های منتخب ای ام بیزینس.",
                "يشرف على العمليات الداخلية وتنسيق المشاريع وسير التنفيذ وتسليم الخدمات في تعاقدات مختارة لإي إم بيزنس.",
            ),
        ),
    ],

    "standards_title": t("The Standard We Work By.", "استانداردی که با آن کار میکنیم.", "المعيار الذي نعمل به."),
    "standards_items": [
        t("Clarity in thinking.", "وضوح در اندیشه.", "وضوح في التفكير."),
        t("Purpose in creativity.", "هدفمندی در خلاقیت.", "قصدية في الإبداع."),
        t("Discipline in execution.", "انضباط در اجرا.", "انضباط في التنفيذ."),
        t("Relevance in technology.", "مرتبط بودن فناوری.", "ملاءمة في التقنية."),
        t("Focus on meaningful business value.", "تمرکز بر ارزش معنادار کسبوکار.", "التركيز على قيمة أعمال حقيقية."),
    ],
    "standards_note": t(
        "Our objective is not simply to deliver more activity — it is to help create stronger business outcomes.",
        "هدف ما صرفاً انجام فعالیت بیشتر نیست — بلکه کمک به خلق نتایج کسبوکاری قویتر است.",
        "هدفنا ليس مجرد تنفيذ مزيد من الأنشطة — بل المساعدة في تحقيق نتائج أعمال أقوى.",
    ),

    "closing_p1": t("Different businesses need different combinations of expertise.",
                    "هر کسبوکاری به ترکیب متفاوتی از تخصصها نیاز دارد.",
                    "تحتاج الأعمال المختلفة إلى تركيبات مختلفة من الخبرات."),
    "closing_p2": t(
        "Our role is to bring the right thinking, capabilities, and execution together around the business outcome that matters.",
        "نقش ما کنار هم گذاشتن تفکر، قابلیتها و اجرای درست حول نتیجهای است که برای کسبوکار اهمیت دارد.",
        "دورنا هو جمع التفكير والقدرات والتنفيذ المناسب حول نتيجة الأعمال التي تهمّ فعلاً.",
    ),

    "cta_title": t("Have a Business Challenge or Growth Opportunity?", "چالش کسبوکاری یا فرصت رشدی دارید؟", "لديك تحدٍّ في أعمالك أو فرصة نمو؟"),
    "cta_text": t("Let's start with a conversation.", "بیایید با یک گفتگو آغاز کنیم.", "لنبدأ بمحادثة."),
}

# ────────────────────────────────────────────────────────────────────────
#  HOME (pages 25–27)
# ────────────────────────────────────────────────────────────────────────

HOME = {
    "hero_eyebrow": t("INTEGRATED BUSINESS GROWTH & TRANSFORMATION COMPANY",
                      "شرکت یکپارچه رشد و تحول کسب‌وکار",
                      "شركة متكاملة لنمو الأعمال وتحولها"),
    "hero_title": t("From Vision to Success.", "از چشم‌انداز تا موفقیت.", "من الرؤية إلى النجاح."),
    "hero_services": t("Strategy · Creative · Marketing & Growth · Digital & AI",
                       "استراتژی · خلاقیت · بازاریابی و رشد · دیجیتال و هوش مصنوعی",
                       "الاستراتيجية · الإبداع · التسويق والنمو · الرقمنة والذكاء الاصطناعي"),
    "hero_strip": t("Oman-Based · GCC-Focused · Four Integrated Divisions",
                    "مستقر در عمان · متمرکز بر خلیج فارس · چهار بخش یکپارچه",
                    "قاعدة في عُمان · تركيز على الخليج · أربعة أقسام متكاملة"),
    "about_title": t("About AM Business", "درباره ای ام بیزینس", "عن إي إم بيزنس"),
    "divisions_title": t("Four Integrated Divisions.", "چهار بخش یکپارچه.", "أربعة أقسام متكاملة."),
    "divisions_intro": t("Strategy, creativity, marketing and digital capability — connected around your business objective.",
                         "استراتژی، خلاقیت، بازاریابی و قابلیت دیجیتال — پیوسته حول هدف کسب‌وکار شما.",
                         "الاستراتيجية والإبداع والتسويق والقدرة الرقمية — مترابطة حول هدف أعمالك."),
    "solutions_eyebrow": t("BUSINESS SOLUTIONS", "راهکارهای کسب‌وکار", "حلول الأعمال"),
    "scope_title": t("Build Your Own Scope.", "دامنه خود را بسازید.", "ابنِ نطاقك الخاص."),
    "scope_eyebrow": t("Need a Specific Service?", "به یک خدمت مشخص نیاز دارید؟", "تحتاج خدمة محددة؟"),
    "scope_text": t("Know which services you need? Choose the relevant divisions and services and tell us the approximate scope.",
                    "می‌دانید به کدام خدمات نیاز دارید؟ بخش‌ها و خدمات مرتبط را انتخاب کنید و دامنه تقریبی را بگویید.",
                    "تعرف الخدمات التي تحتاجها؟ اختر الأقسام والخدمات ذات الصلة وأخبرنا بالنطاق التقريبي."),
    "why_eyebrow": t("WHY AM BUSINESS", "چرا ای ام بیزینس", "لماذا إي إم بيزنس"),
    "who_serve_eyebrow": t("WHO WE SERVE", "به چه کسانی خدمت می‌کنیم", "من نخدم"),
    "who_serve_title": t("Built Around Different Business Goals.", "ساخته‌شده حول اهداف گوناگون کسب‌وکار.", "مبني حول أهداف أعمال مختلفة."),
    "gcc_eyebrow": t("REGIONAL PERSPECTIVE", "نگاه منطقه‌ای", "منظور إقليمي"),
    "work_eyebrow": t("SELECTED WORK", "نمونه‌کارهای منتخب", "أعمال مختارة"),
    "work_title": t("Relevant examples, shared where appropriate.", "نمونه‌های مرتبط، در صورت تناسب.", "أمثلة ذات صلة، تُشارك عند الاقتضاء."),
    "work_text": t("Approved work examples are published here only where they are genuine and permitted. Relevant work can also be shared during qualified business discussions.",
                   "نمونه‌های تأییدشده کار تنها در صورتی در اینجا منتشر می‌شوند که واقعی و دارای مجوز باشند. نمونه‌های مرتبط در گفتگوهای تجاری واجد شرایط نیز قابل ارائه هستند.",
                   "تُنشر أمثلة الأعمال المعتمدة هنا فقط عندما تكون حقيقية ومسموحاً بها. ويمكن مشاركة الأعمال ذات الصلة خلال مناقشات أعمال مؤهلة."),
    # Rev 1.2, correction 02: the approved four steps are the ones printed on
    # p.26.  The p.19 mockup (Research / Strategy / Execution / Measure) is
    # superseded and must never be reintroduced.  Templates render this list,
    # so the wording has exactly one source.
    "how_we_work_title": t(
        "From Understanding to Growth.",
        "از درک تا رشد.",
        "من الفهم إلى النمو.",
    ),
    "steps": [
        obj(
            num="01",
            name=t("Understand & Diagnose", "درک و تشخیص", "افهم وحلل"),
            text=t("Research • Insight • Context", "پژوهش • بینش • زمینه", "البحث • الرؤية • السياق"),
        ),
        obj(
            num="02",
            name=t("Strategize & Define", "استراتژی و تعریف", "ضع الاستراتيجية وحدد"),
            text=t("Direction • Priorities • Roadmap", "جهت • اولویت‌ها • نقشه راه", "الاتجاه • الأولويات • خارطة الطريق"),
        ),
        obj(
            num="03",
            name=t("Create, Build & Activate", "خلق، ساخت و فعال‌سازی", "أنشئ وابنِ وفعّل"),
            text=t("Creative • Marketing • Digital • AI", "خلاقیت • بازاریابی • دیجیتال • هوش مصنوعی", "الإبداع • التسويق • الرقمنة • الذكاء الاصطناعي"),
        ),
        obj(
            num="04",
            name=t("Measure, Improve & Grow", "اندازه‌گیری، بهبود و رشد", "قِس وحسّن و انمُ"),
            text=t("Performance • Optimization • Opportunity", "عملکرد • بهینه‌سازی • فرصت", "الأداء • التحسين • الفرصة"),
        ),
    ],
}

# ────────────────────────────────────────────────────────────────────────
#  SERVICES (pages 18–21)
# ────────────────────────────────────────────────────────────────────────
SERVICES = {
    "hero_eyebrow": t("SERVICES & CAPABILITIES", "خدمات و قابلیتها", "الخدمات والقدرات"),
    "hero_title": t("Integrated Capabilities. Built Around Business Needs.", "قابلیتهای یکپارچه. ساختهشده حول نیازهای کسبوکار.", "قدرات متكاملة. مبنية حول احتياجات الأعمال."),
    "hero_p1": t(
        "AM Business brings together strategy, creativity, marketing, digital capabilities, and AI to support "
        "businesses across different stages of growth, transformation, and market development.",
        "ای ام بیزینس استراتژی، خلاقیت، بازاریابی، قابلیتهای دیجیتال و هوش مصنوعی را کنار هم میگذارد "
        "تا از کسبوکارها در مراحل گوناگون رشد، تحول و توسعه بازار پشتیبانی کند.",
        "يجمع إي إم بيزنس بين الاستراتيجية والإبداع والتسويق والقدرات الرقمية والذكاء الاصطناعي لدعم "
        "الشركات في مختلف مراحل النمو والتحول وتطوير السوق.",
    ),
    "hero_p2": t(
        "Our services can be delivered as focused standalone engagements, ongoing support, or as part of an "
        "integrated business solution.",
        "خدمات ما میتوانند بهصورت همکاریهای متمرکز مستقل، پشتیبانی مستمر، یا بخشی از یک راهکار "
        "یکپارچه کسبوکار ارائه شوند.",
        "يمكن تقديم خدماتنا كتعاقدات مستقلة مركزة، أو كدعم مستمر، أو ضمن حل أعمال متكامل.",
    ),

    "quick_nav": [
        obj(anchor="strategy", label=t("Strategy & Advisory", "استراتژی و مشاوره", "الاستراتيجية والاستشارات")),
        obj(anchor="creative", label=t("Creative Studio", "استودیو خلاقیت", "الاستوديو الإبداعي")),
        obj(anchor="marketing", label=t("Marketing & Growth", "بازاریابی و رشد", "التسويق والنمو")),
        obj(anchor="digital", label=t("Digital & AI Solutions", "راهکارهای دیجیتال و هوش مصنوعی", "الحلول الرقمية والذكاء الاصطناعي")),
    ],
    "quick_nav_label": t("Quick Divisions Navigation", "ناوبری سریع بخشها", "التنقل السريع بين الأقسام"),

    "divisions": [
        obj(
            key="strategy",
            num="01",
            name=t("AM Strategy & Advisory", "استراتژی و مشاوره ای ام", "إي إم للاستراتيجية والاستشارات"),
            title=t("Clearer Decisions. Stronger Direction.", "تصمیمات روشنتر. جهتگیری قویتر.", "قرارات أوضح. اتجاه أقوى."),
            intro=t(
                "We help businesses understand their market, define priorities, identify opportunities, and build "
                "clearer strategic direction.",
                "ما به کسبوکارها کمک میکنیم بازار خود را بشناسند، اولویتها را تعیین کنند، فرصتها را "
                "بیابند و جهتگیری استراتژیک روشنتری بسازند.",
                "نساعد الشركات على فهم أسواقها وتحديد أولوياتها واكتشاف الفرص وبناء توجه استراتيجي أوضح.",
            ),
            groups=[
                obj(name=t("Research & Intelligence", "پژوهش و هوش کسبوکار", "البحث وذكاء الأعمال"),
                    items=t("Market Research; Competitor Analysis; Industry Research; Customer Research; Market Intelligence",
                            "پژوهش بازار؛ تحلیل رقبا؛ پژوهش صنعت؛ پژوهش مشتری؛ هوش بازار",
                            "بحوث السوق؛ تحليل المنافسين؛ بحوث القطاع؛ بحوث العملاء؛ ذكاء السوق")),
                obj(name=t("Strategy", "استراتژی", "الاستراتيجية"),
                    items=t("Business Strategy; Growth Strategy; Corporate Strategy; Business Model Development; Strategic Planning",
                            "استراتژی کسبوکار؛ استراتژی رشد؛ استراتژی سازمانی؛ توسعه مدل کسبوکار؛ برنامه ریزی استراتژیک",
                            "استراتيجية الأعمال؛ استراتيجية النمو؛ استراتيجية الشركة؛ تطوير نموذج الأعمال؛ التخطيط الاستراتيجي")),
                obj(name=t("Market Entry & Expansion", "ورود به بازار و گسترش", "دخول السوق والتوسع"),
                    items=t("Market Entry Strategy; Market Expansion Strategy; Opportunity Assessment; Go-to-Market Strategy",
                            "استراتژی ورود به بازار؛ استراتژی گسترش بازار؛ ارزیابی فرصتها؛ استراتژی ورود به بازار هدف",
                            "استراتيجية دخول السوق؛ استراتيجية التوسع؛ تقييم الفرص؛ استراتيجية الذهاب إلى السوق")),
                obj(name=t("Advisory", "مشاوره", "الاستشارات"),
                    items=t("Strategic Advisory; Executive Advisory; Business Transformation Advisory",
                            "مشاوره استراتژیک؛ مشاوره اجرایی؛ مشاوره تحول کسبوکار",
                            "الاستشارات الاستراتيجية؛ استشارات الإدارة العليا؛ استشارات تحول الأعمال")),
            ],
        ),
        obj(
            key="creative",
            num="02",
            name=t("AM Creative Studio", "استودیو خلاقیت ای ام", "إي إم للاستوديو الإبداعي"),
            title=t("Creative Work With Business Purpose.", "کار خلاقانه با هدف کسبوکاری.", "عمل إبداعي بغرض تجاري."),
            intro=t(
                "We develop brands, visual systems, content, and production that strengthen how businesses "
                "communicate, present themselves, and connect with their audiences.",
                "ما برندها، سامانههای بصری، محتوا و تولیداتی میسازیم که نحوه ارتباط، ارائه و پیوند "
                "کسبوکارها با مخاطبانشان را تقویت میکند.",
                "نطوّر العلامات والأنظمة البصرية والمحتوى والإنتاج بما يقوّي طريقة تواصل الشركات "
                "وعرض نفسها وارتباطها بجمهورها.",
            ),
            groups=[
                obj(name=t("Brand & Identity", "برند و هویت", "العلامة والهوية"),
                    items=t("Brand Development; Brand Identity; Corporate Identity; Visual Systems",
                            "توسعه برند؛ هویت برند؛ هویت سازمانی؛ سامانههای بصری",
                            "تطوير العلامة؛ هوية العلامة؛ الهوية المؤسسية؛ الأنظمة البصرية")),
                obj(name=t("Design", "طراحی", "التصميم"),
                    items=t("Graphic Design; Corporate Materials; Company Profiles; Presentations",
                            "طراحی گرافیک؛ اقلام سازمانی؛ پروفایل شرکت؛ ارائهها",
                            "التصميم الجرافيكي؛ المواد المؤسسية؛ ملفات الشركة؛ العروض التقديمية")),
                obj(name=t("Creative Direction", "جهتدهی خلاقانه", "التوجيه الإبداعي"),
                    items=t("Creative Concepts; Campaign Creative; Art Direction; Visual Direction",
                            "مفاهیم خلاقانه؛ خلاقیت کمپین؛ کارگردانی هنری؛ جهتدهی بصری",
                            "المفاهيم الإبداعية؛ إبداع الحملات؛ الإخراج الفني؛ التوجيه البصري")),
                obj(name=t("Photography", "عکاسی", "التصوير الفوتوغرافي"),
                    items=t("Corporate Photography; Product Photography; Lifestyle Photography; Event Photography",
                            "عکاسی سازمانی؛ عکاسی محصول؛ عکاسی سبک زندگی؛ عکاسی رویداد",
                            "التصوير المؤسسي؛ تصوير المنتجات؛ تصوير أسلوب الحياة؛ تصوير الفعاليات")),
                obj(name=t("Video & Production", "ویدئو و تولید", "الفيديو والإنتاج"),
                    items=t("Videography; Corporate Films; Commercial Video; Video Editing & Post-Production; Motion Graphics; AI-Powered Video Production",
                            "فیلمبرداری؛ فیلمهای سازمانی؛ ویدئوی تبلیغاتی؛ تدوین و پساتولید؛ موشن گرافیک؛ تولید ویدئوی مبتنی بر هوش مصنوعی",
                            "التصوير بالفيديو؛ الأفلام المؤسسية؛ الفيديو التجاري؛ المونتاج وما بعد الإنتاج؛ الرسوم المتحركة؛ إنتاج فيديو مدعوم بالذكاء الاصطناعي")),
            ],
        ),
        obj(
            key="marketing",
            num="03",
            name=t("AM Marketing & Growth", "بازاریابی و رشد ای ام", "إي إم للتسويق والنمو"),
            title=t("Turn Attention Into Growth.", "تبدیل توجه به رشد.", "حوّل الانتباه إلى نمو."),
            intro=t(
                "We help businesses strengthen their market presence, reach the right audiences, improve acquisition, "
                "and build more effective marketing systems.",
                "ما به کسبوکارها کمک میکنیم حضور بازارشان را تقویت کنند، به مخاطبان درست برسند، "
                "جذب مشتری را بهبود دهند و سامانههای بازاریابی اثربخشتری بسازند.",
                "نساعد الشركات على تعزيز حضورها في السوق والوصول إلى الجمهور المناسب وتحسين الاكتساب "
                "وبناء أنظمة تسويق أكثر فعالية.",
            ),
            groups=[
                obj(name=t("Marketing Strategy & Planning", "استراتژی و برنامه ریزی بازاریابی", "استراتيجية التسويق والتخطيط"),
                    items=t("Marketing Strategy; Campaign Strategy; Social Media Strategy; Go-to-Market Execution & Launch Planning",
                            "استراتژی بازاریابی؛ استراتژی کمپین؛ استراتژی شبکههای اجتماعی؛ اجرای ورود به بازار و برنامهریزی راهاندازی",
                            "استراتيجية التسويق؛ استراتيجية الحملات؛ استراتيجية وسائل التواصل؛ تنفيذ الذهاب إلى السوق وتخطيط الإطلاق")),
                obj(name=t("Digital Marketing & Growth", "بازاریابی دیجیتال و رشد", "التسويق الرقمي والنمو"),
                    items=t("Performance Marketing; Lead Generation; Digital Advertising; Campaign Management",
                            "بازاریابی عملکردی؛ تولید سرنخ؛ تبلیغات دیجیتال؛ مدیریت کمپین",
                            "تسويق الأداء؛ توليد العملاء المحتملين؛ الإعلان الرقمي؛ إدارة الحملات")),
                obj(name=t("Social Media & Content", "شبکههای اجتماعی و محتوا", "وسائل التواصل والمحتوى"),
                    items=t("Social Media Management; Content Marketing; Influencer Marketing",
                            "مدیریت شبکههای اجتماعی؛ بازاریابی محتوا؛ بازاریابی با افراد تأثیرگذار",
                            "إدارة وسائل التواصل؛ تسويق المحتوى؛ التسويق عبر المؤثرين")),
                obj(name=t("Communications & PR", "ارتباطات و روابط عمومی", "الاتصالات والعلاقات العامة"),
                    items=t("Corporate Communications; PR Support",
                            "ارتباطات سازمانی؛ پشتیبانی روابط عمومی",
                            "الاتصالات المؤسسية؛ دعم العلاقات العامة")),
                obj(name=t("Events & Activation", "رویدادها و فعالسازی", "الفعاليات والتفعيل"),
                    items=t("Event Marketing", "بازاریابی رویداد", "تسويق الفعاليات")),
            ],
            note=t("Ongoing marketing and content support is also available based on business needs and scope.",
                   "پشتیبانی مستمر بازاریابی و محتوا نیز بسته به نیاز و دامنه کسبوکار در دسترس است.",
                   "يتوفر أيضاً دعم مستمر للتسويق والمحتوى بحسب احتياجات الأعمال ونطاقها."),
        ),
        obj(
            key="digital",
            num="04",
            name=t("AM Digital & AI Solutions", "راهکارهای دیجیتال و هوش مصنوعی ای ام", "إي إم للحلول الرقمية والذكاء الاصطناعي"),
            title=t("Smarter Systems. Stronger Capabilities.", "سامانههای هوشمندتر. قابلیتهای قویتر.", "أنظمة أذكى. قدرات أقوى."),
            intro=t(
                "We help businesses build and improve digital platforms, customer systems, automation, data "
                "capabilities, and AI-enabled workflows.",
                "ما به کسبوکارها کمک میکنیم بسترهای دیجیتال، سامانههای مشتری، اتوماسیون، قابلیتهای "
                "دادهای و جریانهای کاری مبتنی بر هوش مصنوعی را بسازند و بهبود دهند.",
                "نساعد الشركات على بناء وتحسين المنصات الرقمية وأنظمة العملاء والأتمتة وقدرات البيانات "
                "وسير العمل المدعوم بالذكاء الاصطناعي.",
            ),
            groups=[
                obj(name=t("Digital Products & Platforms", "محصولات و بسترهای دیجیتال", "المنتجات والمنصات الرقمية"),
                    items=t("Website Development; Landing Pages; Digital Platforms; Digital Experience Solutions",
                            "توسعه وبسایت؛ صفحات فرود؛ بسترهای دیجیتال؛ راهکارهای تجربه دیجیتال",
                            "تطوير المواقع؛ صفحات الهبوط؛ المنصات الرقمية؛ حلول التجربة الرقمية")),
                obj(name=t("CRM & Business Automation", "CRM و اتوماسیون کسبوکار", "إدارة علاقات العملاء والأتمتة"),
                    items=t("CRM Strategy & Architecture; CRM Implementation; Workflow Automation; Business Process Automation",
                            "استراتژی و معماری CRM؛ پیادهسازی CRM؛ اتوماسیون جریان کار؛ اتوماسیون فرآیندهای کسبوکار",
                            "استراتيجية CRM وبنيتها؛ تنفيذ CRM؛ أتمتة سير العمل؛ أتمتة عمليات الأعمال")),
                obj(name=t("AI & Intelligent Solutions", "هوش مصنوعی و راهکارهای هوشمند", "الذكاء الاصطناعي والحلول الذكية"),
                    items=t("AI Integration; AI-Enabled Business Solutions; AI Assistants & Agents; Intelligent Workflow Automation",
                            "یکپارچهسازی هوش مصنوعی؛ راهکارهای کسبوکار مبتنی بر AI؛ دستیاران و عاملهای هوشمند؛ اتوماسیون هوشمند جریان کار",
                            "دمج الذكاء الاصطناعي؛ حلول أعمال مدعومة بالذكاء الاصطناعي؛ المساعدون والوكلاء الأذكياء؛ أتمتة ذكية لسير العمل")),
                obj(name=t("Data & Business Intelligence", "داده و هوش کسبوکار", "البيانات وذكاء الأعمال"),
                    items=t("Business Analytics; Dashboards; Reporting Systems",
                            "تحلیل کسبوکار؛ داشبوردها؛ سامانههای گزارشگیری",
                            "تحليلات الأعمال؛ لوحات المعلومات؛ أنظمة التقارير")),
                obj(name=t("Systems & Digital Optimization", "سامانهها و بهینهسازی دیجیتال", "الأنظمة والتحسين الرقمي"),
                    items=t("System Integration; Digital Optimization",
                            "یکپارچهسازی سامانهها؛ بهینهسازی دیجیتال",
                            "تكامل الأنظمة؛ التحسين الرقمي")),
            ],
        ),
    ],

    "engagement_title": t("Flexible Engagement. One Business Standard.", "همکاری انعطافپذیر. یک استاندارد کسبوکاری.", "تعاون مرن. معيار أعمال واحد."),
    "engagement_items": [
        obj(name=t("Focused Service", "خدمت متمرکز", "خدمة مركزة"),
            text=t("Specific deliverable (Website, Photography, Brand Identity, Market Research)",
                   "خروجی مشخص (وبسایت، عکاسی، هویت برند، پژوهش بازار)",
                   "مُخرَج محدد (موقع إلكتروني، تصوير، هوية علامة، بحث سوق)")),
        obj(name=t("Ongoing Support", "پشتیبانی مستمر", "دعم مستمر"),
            text=t("Marketing, Content, Social Media, Advisory, CRM / Automation Support",
                   "بازاریابی، محتوا، شبکههای اجتماعی، مشاوره، پشتیبانی CRM / اتوماسیون",
                   "التسويق والمحتوى ووسائل التواصل والاستشارات ودعم CRM والأتمتة")),
        obj(name=t("Integrated Business Solution", "راهکار یکپارچه کسبوکار", "حل أعمال متكامل"),
            text=t("Connected capabilities around a business challenge",
                   "قابلیتهای بههمپیوسته حول یک چالش کسبوکاری",
                   "قدرات مترابطة حول تحدٍّ في الأعمال")),
    ],
    "engagement_note": t(
        "Capabilities are configured according to each engagement and may be delivered directly by AM Business, through a hybrid model, or with selected specialist partners where appropriate.",
        "قابلیتها متناسب با هر همکاری تنظیم میشوند و ممکن است مستقیماً توسط ای ام بیزینس، از طریق مدل ترکیبی، یا در صورت نیاز با شرکای متخصص منتخب ارائه شوند.",
        "تُضبط القدرات بحسب كل تعاقد وقد تُقدَّم مباشرة من إي إم بيزنس، أو عبر نموذج هجين، أو مع شركاء متخصصين مختارين عند الاقتضاء.",
    ),

    "specific_eyebrow": t("Need Something Specific?", "به چیز مشخصی نیاز دارید؟", "تحتاج شيئاً محدداً؟"),
    "specific_title": t("Know Exactly What You Need?", "دقیقاً میدانید چه میخواهید؟", "تعرف بالضبط ما تحتاجه؟"),
    "specific_text": t(
        "Select the services, quantities, or scope you require and send us your request. Our team will review your "
        "request and prepare the appropriate next step.",
        "خدمات، تعداد یا دامنه مورد نیازتان را انتخاب کنید و درخواستتان را بفرستید. تیم ما درخواست "
        "شما را بررسی کرده و قدم بعدی مناسب را آماده میکند.",
        "اختر الخدمات أو الكميات أو النطاق المطلوب وأرسل طلبك. سيراجع فريقنا الطلب ويُعدّ الخطوة التالية المناسبة.",
    ),

    "cta_title": t("Not Sure Which Service Is Right for Your Business?", "مطمئن نیستید کدام خدمت برای کسبوکارتان مناسب است؟", "لست متأكداً أي خدمة تناسب أعمالك؟"),
    "cta_text": t("Tell us what you are trying to achieve. We'll help identify the right direction and capabilities.",
                  "بگویید میخواهید به چه چیزی برسید. ما به شناسایی جهت و قابلیتهای درست کمک میکنیم.",
                  "أخبرنا بما تسعى لتحقيقه. سنساعدك على تحديد الاتجاه والقدرات المناسبة."),
}

# ────────────────────────────────────────────────────────────────────────
#  SOLUTIONS (pages 22–27)
# ────────────────────────────────────────────────────────────────────────
SOLUTIONS = {
    "hero_eyebrow": t("BUSINESS SOLUTIONS", "راهکارهای کسبوکار", "حلول الأعمال"),
    "hero_title": t("Business Challenges Need More Than Isolated Services.", "چالشهای کسبوکار به بیش از خدمات پراکنده نیاز دارند.", "تحتاج تحديات الأعمال إلى أكثر من خدمات معزولة."),
    "hero_p1": t(
        "Some businesses know exactly what service they need. Others know they have a challenge, an opportunity, or "
        "a growth objective — but are not yet sure which capabilities should come together to address it.",
        "برخی کسبوکارها دقیقاً میدانند به چه خدمتی نیاز دارند. برخی دیگر میدانند چالش، فرصت یا هدف "
        "رشدی پیش رو دارند — اما هنوز مطمئن نیستند کدام قابلیتها باید کنار هم قرار گیرند تا آن را حل کنند.",
        "بعض الشركات تعرف بالضبط الخدمة التي تحتاجها. وأخرى تعرف أن لديها تحدياً أو فرصة أو هدف نمو "
        "— لكنها لم تحدد بعد القدرات التي يجب أن تجتمع لمعالجته.",
    ),
    "hero_p2": t(
        "AM Business Solutions are designed for these situations — bringing together the right combination of "
        "strategy, creative, marketing, digital, and AI capabilities around a specific business objective.",
        "راهکارهای ای ام بیزینس برای همین موقعیتها طراحی شدهاند — کنار هم آوردن ترکیب درستی از "
        "قابلیتهای استراتژی، خلاقیت، بازاریابی، دیجیتال و هوش مصنوعی حول یک هدف مشخص کسبوکاری.",
        "صُممت حلول إي إم بيزنس لهذه الحالات — بجمع التركيبة الصحيحة من قدرات الاستراتيجية والإبداع "
        "والتسويق والرقمنة والذكاء الاصطناعي حول هدف أعمال محدد.",
    ),

    "situations_title": t("Which Situation Sounds Like Yours?", "کدام موقعیت شبیه وضعیت شماست؟", "أي حالة تشبه وضعك؟"),
    "situations": [
        obj(line=t("I'm launching something new.", "چیز تازهای را راهاندازی میکنم.", "أُطلق شيئاً جديداً."),
            solution="AM Launch", anchor="solution-launch",
            detail=t("New Business / New Product / New Branch / New Market",
                     "کسبوکار نو / محصول نو / شعبه نو / بازار نو",
                     "عمل جديد / منتج جديد / فرع جديد / سوق جديد")),
        obj(line=t("My business is active, but growth is not where it should be.", "کسبوکارم فعال است، اما رشد در جایگاهی که باید نیست.", "أعمالي نشطة لكن النمو ليس حيث ينبغي."),
            solution="AM Boost", anchor="solution-boost",
            detail=t("Sales / Customer Acquisition / Marketing Performance / Growth",
                     "فروش / جذب مشتری / عملکرد بازاریابی / رشد",
                     "المبيعات / اكتساب العملاء / أداء التسويق / النمو")),
        obj(line=t("My business needs to evolve.", "کسبوکارم نیاز به تحول دارد.", "أعمالي بحاجة إلى التطور."),
            solution="AM Next", anchor="solution-next",
            detail=t("Systems / Digital Capabilities / Brand Modernization / Business Transformation",
                     "سامانهها / قابلیتهای دیجیتال / نوسازی برند / تحول کسبوکار",
                     "الأنظمة / القدرات الرقمية / تحديث العلامة / تحول الأعمال")),
        obj(line=t("I need to strengthen my professional market position.", "باید جایگاه حرفهایام را در بازار تقویت کنم.", "أحتاج لتقوية موقعي المهني في السوق."),
            solution="AM Icon", anchor="solution-icon",
            detail=t("Founder / CEO / Doctor / Expert / Consultant",
                     "بنیانگذار / مدیرعامل / پزشک / متخصص / مشاور",
                     "مؤسس / رئيس تنفيذي / طبيب / خبير / مستشار")),
    ],

    "solutions": [
        obj(
            key="launch", num="01", name="AM Launch",
            tagline=t("Launch Smarter. Enter Stronger.", "هوشمندانهتر راهاندازی کنید. قویتر وارد شوید.", "أطلق بذكاء. ادخل بقوة."),
            intro=t("For businesses preparing to launch something new — or enter a new market with greater clarity and stronger direction.",
                    "برای کسبوکارهایی که آماده راهاندازی چیزی جدید هستند — یا میخواهند با وضوح و جهتگیری قویتر وارد بازاری تازه شوند.",
                    "للشركات التي تستعد لإطلاق شيء جديد — أو دخول سوق جديد بوضوح واتجاه أقوى."),
            signals=[
                t("You are starting a new business.", "در حال راهاندازی یک کسبوکار جدید هستید.", "تبدأ عملاً جديداً."),
                t("You are introducing a new product or service.", "محصول یا خدمت تازهای معرفی میکنید.", "تُطلق منتجاً أو خدمة جديدة."),
                t("You are opening a new branch.", "شعبه تازهای افتتاح میکنید.", "تفتتح فرعاً جديداً."),
                t("You are preparing to enter Oman or another GCC market.", "آماده ورود به عمان یا بازار دیگری در خلیج فارس هستید.", "تستعد لدخول عُمان أو سوق خليجي آخر."),
                t("You have an idea but are unsure how to position, launch, or take it to market.", "ایدهای دارید اما نمیدانید چگونه آن را جایگاهسازی، راهاندازی یا به بازار ببرید.", "لديك فكرة لكنك غير متأكد كيف تضعها أو تُطلقها أو تطرحها في السوق."),
                t("Different launch activities are happening without one clear strategy.", "فعالیتهای مختلف راهاندازی بدون یک استراتژی واحد در جریاناند.", "تجري أنشطة إطلاق مختلفة دون استراتيجية واحدة واضحة."),
            ],
            why=t("A successful launch is rarely just a branding, marketing, or advertising task. Market understanding, positioning, customer definition, go-to-market strategy, brand, communication, digital presence, and activation often need to work together.",
                  "یک راهاندازی موفق بهندرت فقط یک کار برندسازی، بازاریابی یا تبلیغات است. شناخت بازار، جایگاهسازی، تعریف مشتری، استراتژی ورود به بازار، برند، ارتباطات، حضور دیجیتال و فعالسازی معمولاً باید کنار هم کار کنند.",
                  "نادراً ما يكون الإطلاق الناجح مجرد مهمة علامة أو تسويق أو إعلان. فهم السوق والتموضع وتحديد العميل واستراتيجية الذهاب إلى السوق والعلامة والتواصل والحضور الرقمي والتفعيل غالباً ما تحتاج للعمل معاً."),
            without=t("Launching without sufficient market understanding and strategic alignment can lead to weak positioning, inefficient spending, unclear communication, poor customer response, and costly corrections after entering the market.",
                   "راهاندازی بدون شناخت کافی بازار و همسویی استراتژیک میتواند به جایگاهسازی ضعیف، هزینههای ناکارآمد، ارتباطات مبهم، پاسخ ضعیف مشتری و اصلاحات پرهزینه پس از ورود به بازار بینجامد.",
                   "قد يؤدي الإطلاق دون فهم كافٍ للسوق وتوافق استراتيجي إلى تموضع ضعيف وإنفاق غير كفء وتواصل غامض واستجابة ضعيفة من العملاء وتصحيحات مكلفة بعد دخول السوق."),
            flow=[t("Understand", "درک", "فهم"), t("Assess", "ارزیابی", "تقييم"), t("Position", "جایگاهسازی", "تموضع"),
                  t("Plan", "برنامهریزی", "تخطيط"), t("Build", "ساخت", "بناء"), t("Activate", "فعالسازی", "تفعيل")],
            caps=[
                t("Market Research", "پژوهش بازار", "بحوث السوق"),
                t("Competitor Analysis", "تحلیل رقبا", "تحليل المنافسين"),
                t("Opportunity Assessment", "ارزیابی فرصتها", "تقييم الفرص"),
                t("Market Entry Strategy", "استراتژی ورود به بازار", "استراتيجية دخول السوق"),
                t("Go-to-Market Strategy", "استراتژی ورود به بازار هدف", "استراتيجية الذهاب إلى السوق"),
                t("Brand & Identity", "برند و هویت", "العلامة والهوية"),
                t("Creative & Content", "خلاقیت و محتوا", "الإبداع والمحتوى"),
                t("Marketing", "بازاریابی", "التسويق"),
                t("Digital Platforms", "بسترهای دیجیتال", "المنصات الرقمية"),
                t("CRM / Automation", "CRM / اتوماسیون", "إدارة علاقات العملاء / الأتمتة"),
            ],
        ),
        obj(
            key="boost", num="02", name="AM Boost",
            tagline=t("Find the Problem. Unlock the Growth.", "مشکل را پیدا کنید. رشد را آزاد کنید.", "اعثر على المشكلة. أطلق النمو."),
            intro=t("For active businesses that are operating — but not performing at their full potential.",
                    "برای کسبوکارهای فعالی که در حال کاراند — اما به ظرفیت کامل خود نرسیدهاند.",
                    "للشركات النشطة التي تعمل — لكنها لا تحقق إمكاناتها الكاملة."),
            signals=[
                t("Sales are below expectations.", "فروش پایینتر از انتظار است.", "المبيعات دون التوقعات."),
                t("Growth has slowed or plateaued.", "رشد کند شده یا متوقف مانده است.", "تباطأ النمو أو توقف."),
                t("Marketing activity exists but results are inconsistent.", "فعالیت بازاریابی وجود دارد اما نتایج ناپایدار است.", "توجد أنشطة تسويقية لكن النتائج غير منتظمة."),
                t("Customer acquisition is weak or expensive.", "جذب مشتری ضعیف یا پرهزینه است.", "اكتساب العملاء ضعيف أو مكلف."),
                t("Brand visibility is not translating into business.", "دیدهشدن برند به کسبوکار تبدیل نمیشود.", "لا يتحول ظهور العلامة إلى أعمال."),
                t("Many activities are happening without clear priorities.", "فعالیتهای زیادی بدون اولویتهای روشن انجام میشود.", "تجري أنشطة كثيرة دون أولويات واضحة."),
                t("You are unsure where the actual growth bottleneck is.", "مطمئن نیستید گلوگاه واقعی رشد کجاست.", "لست متأكداً أين يكمن عنق النمو الحقيقي."),
            ],
            why=t("Growth problems are rarely caused by one isolated issue. The bottleneck may exist in positioning, customer targeting, offer, marketing, communication, customer journey, sales support, digital systems — or a combination of several factors.",
                  "مشکلات رشد بهندرت ناشی از یک عامل منفرد هستند. گلوگاه ممکن است در جایگاهسازی، هدفگیری مشتری، پیشنهاد ارزش، بازاریابی، ارتباطات، سفر مشتری، پشتیبانی فروش، سامانههای دیجیتال — یا ترکیبی از چند عامل باشد.",
                  "نادراً ما تنشأ مشكلات النمو عن سبب واحد معزول. قد يكمن العنق في التموضع أو استهداف العملاء أو العرض أو التسويق أو التواصل أو رحلة العميل أو دعم المبيعات أو الأنظمة الرقمية — أو مزيج منها."),
            without=t("Unresolved growth problems can lead to wasted marketing spend, slower customer acquisition, unclear priorities, weaker competitive positioning, and increasing difficulty scaling the business.",
                   "مشکلات حلنشده رشد میتوانند به اتلاف هزینه بازاریابی، کندی جذب مشتری، اولویتهای مبهم، جایگاه رقابتی ضعیفتر و دشواری فزاینده در مقیاسپذیری کسبوکار بینجامند.",
                   "قد تؤدي مشكلات النمو غير المعالجة إلى هدر الإنفاق التسويقي وبطء اكتساب العملاء وغموض الأولويات وضعف التموضع التنافسي وصعوبة متزايدة في توسيع الأعمال."),
            flow=[t("Discover", "کشف", "اكتشاف"), t("Diagnose", "تشخیص", "تشخيص"), t("Prioritize", "اولویتبندی", "تحديد الأولويات"),
                  t("Build", "ساخت", "بناء"), t("Execute", "اجرا", "تنفيذ"), t("Measure", "اندازهگیری", "قياس")],
            caps=[
                t("Business & Growth Strategy", "استراتژی کسبوکار و رشد", "استراتيجية الأعمال والنمو"),
                t("Customer & Competitor Research", "پژوهش مشتری و رقبا", "بحوث العملاء والمنافسين"),
                t("Marketing Strategy", "استراتژی بازاریابی", "استراتيجية التسويق"),
                t("Content & Campaigns", "محتوا و کمپینها", "المحتوى والحملات"),
                t("Lead Generation", "تولید سرنخ", "توليد العملاء المحتملين"),
                t("Performance Marketing", "بازاریابی عملکردی", "تسويق الأداء"),
                t("Brand Optimization", "بهینهسازی برند", "تحسين العلامة"),
                t("CRM", "مدیریت ارتباط با مشتری", "إدارة علاقات العملاء"),
                t("Automation", "اتوماسیون", "الأتمتة"),
                t("Digital Optimization", "بهینهسازی دیجیتال", "التحسين الرقمي"),
            ],
        ),
        obj(
            key="next", num="03", name="AM Next",
            tagline=t("Modernize. Strengthen. Move Forward.", "نوسازی کنید. تقویت کنید. به جلو بروید.", "حدّث. قوِّ. تقدّم."),
            intro=t("For established businesses that have grown beyond some of their current systems, processes, brand capabilities, or digital infrastructure.",
                    "برای کسبوکارهای بالغی که از برخی سامانهها، فرآیندها، قابلیتهای برند یا زیرساخت دیجیتال فعلی خود فراتر رفتهاند.",
                    "للشركات الراسخة التي تجاوزت بعض أنظمتها وعملياتها وقدرات علامتها وبنيتها الرقمية الحالية."),
            signals=[
                t("Your business has grown but internal systems have not kept pace.", "کسبوکارتان رشد کرده اما سامانههای داخلی همپا نشدهاند.", "نمت أعمالك لكن الأنظمة الداخلية لم تواكبها."),
                t("Processes are too manual or inefficient.", "فرآیندها بیش از حد دستی یا ناکارآمداند.", "العمليات يدوية أكثر من اللازم أو غير كفئة."),
                t("Customer experience feels outdated.", "تجربه مشتری قدیمی به نظر میرسد.", "تبدو تجربة العميل قديمة."),
                t("CRM or automation is missing or underused.", "CRM یا اتوماسیون وجود ندارد یا بهدرستی استفاده نمیشود.", "إدارة علاقات العملاء أو الأتمتة غائبة أو غير مستغلة."),
                t("The brand no longer reflects the level of the business.", "برند دیگر بازتابدهنده سطح کسبوکار نیست.", "لم تعد العلامة تعكس مستوى الأعمال."),
                t("Different systems and departments are disconnected.", "سامانهها و بخشهای مختلف به هم متصل نیستند.", "الأنظمة والإدارات المختلفة غير مترابطة."),
                t("You want to prepare the business for its next stage of growth.", "میخواهید کسبوکار را برای مرحله بعدی رشد آماده کنید.", "تريد تهيئة أعمالك للمرحلة التالية من النمو."),
            ],
            why=t("As businesses grow, yesterday's systems and structures may become tomorrow's bottlenecks. Modernization requires more than adding technology — it requires aligning business needs, processes, customer experience, digital systems, and organizational priorities.",
                  "با رشد کسبوکار، سامانهها و ساختارهای دیروز ممکن است به گلوگاههای فردا تبدیل شوند. نوسازی بیش از افزودن فناوری میطلبد؛ نیازمند همسوسازی نیازهای کسبوکار، فرآیندها، تجربه مشتری، سامانههای دیجیتال و اولویتهای سازمانی است.",
                  "مع نمو الأعمال، قد تتحول أنظمة الأمس وهياكلها إلى عنائق الغد. يتطلب التحديث أكثر من إضافة تقنية — بل مواءمة احتياجات الأعمال والعمليات وتجربة العميل والأنظمة الرقمية وأولويات المنظمة."),
            without=t("Operational friction, inefficient processes, inconsistent customer experience, poor use of data, scalability limitations, and growing competitive disadvantages may become increasingly difficult and expensive to resolve.",
                   "اصطکاک عملیاتی، فرآیندهای ناکارآمد، تجربه ناپایدار مشتری، استفادە ضعیف از داده، محدودیتهای مقیاسپذیری و مزیتهای رقابتی رو به کاهش ممکن است بهتدریج دشوارتر و پرهزینهتر حل شوند.",
                   "قد يصبح الاحتكاك التشغيلي والعمليات غير الكفئة وتجربة العميل غير المتسقة وضعف استخدام البيانات وقيود التوسع والعيوب التنافسية المتنامية أصعب وأكثر تكلفة في المعالجة."),
            flow=[t("Assess", "ارزیابی", "تقييم"), t("Prioritize", "اولویتبندی", "تحديد الأولويات"), t("Redesign", "بازطراحی", "إعادة تصميم"),
                  t("Build", "ساخت", "بناء"), t("Integrate", "یکپارچهسازی", "تكامل"), t("Optimize", "بهینهسازی", "تحسين")],
            caps=[
                t("Business Transformation Advisory", "مشاوره تحول کسبوکار", "استشارات تحول الأعمال"),
                t("Business Process Review", "بازبینی فرآیند کسبوکار", "مراجعة عمليات الأعمال"),
                t("Brand Modernization", "نوسازی برند", "تحديث العلامة"),
                t("Digital Platforms", "بسترهای دیجیتال", "المنصات الرقمية"),
                t("CRM Strategy & Implementation", "استراتژی و پیادهسازی CRM", "استراتيجية وتنفيذ إدارة علاقات العملاء"),
                t("Workflow Automation", "اتوماسیون جریان کار", "أتمتة سير العمل"),
                t("AI Integration", "یکپارچهسازی هوش مصنوعی", "دمج الذكاء الاصطناعي"),
                t("Data & Dashboards", "داده و داشبوردها", "البيانات ولوحات المعلومات"),
                t("Systems Integration", "یکپارچهسازی سامانهها", "تكامل الأنظمة"),
                t("Digital Optimization", "بهینهسازی دیجیتال", "التحسين الرقمي"),
            ],
        ),
        obj(
            key="icon", num="04", name="AM Icon",
            tagline=t("Build Your Name. Own Your Position.", "نامتان را بسازید. جایگاهتان را از آن خود کنید.", "ابنِ اسمك. امتلك موقعك."),
            intro=t("For founders, CEOs, doctors, experts, consultants, and professionals whose reputation and expertise can become a stronger business asset.",
                    "برای بنیانگذاران، مدیران عامل، پزشکان، متخصصان، مشاوران و حرفهایهایی که شهرت و تخصصشان میتواند به دارایی تجاری قویتری تبدیل شود.",
                    "للمؤسسين والرؤساء التنفيذيين والأطباء والخبراء والمستشارين والمهنيين الذين يمكن أن تصبح سمعتهم وخبرتهم أصلاً تجارياً أقوى."),
            signals=[
                t("Your expertise is strong but your market visibility is weak.", "تخصصتان قوی است اما دیدهشدنتان در بازار ضعیف است.", "خبرتك قوية لكن ظهورك في السوق ضعيف."),
                t("Your online presence does not reflect your real professional level.", "حضور آنلاین شما بازتابدهنده سطح واقعی حرفهایتان نیست.", "لا يعكس حضورك الرقمي مستواك المهني الحقيقي."),
                t("Your positioning is unclear or inconsistent.", "جایگاهسازیتان مبهم یا ناپایدار است.", "تموضعك غير واضح أو غير متسق."),
                t("You want to become more recognizable within your industry.", "میخواهید در صنعت خود شناختهشدهتر شوید.", "تريد أن تصبح أكثر شهرة في قطاعك."),
                t("You want your personal reputation to support business growth.", "میخواهید شهرت شخصیتان پشتیبان رشد کسبوکار باشد.", "تريد أن تدعم سمعتك الشخصية نمو أعمالك."),
                t("Your content lacks a clear strategic direction.", "محتوای شما جهتگیری استراتژیک روشنی ندارد.", "يفتقر محتواك إلى توجيه استراتيجي واضح."),
            ],
            why=t("A strong personal brand is more than social media content. It requires clear positioning, professional identity, consistent communication, credible content, and a deliberate strategy for building visibility and authority.",
                  "برند شخصی قوی فراتر از محتوای شبکههای اجتماعی است. به جایگاهسازی روشن، هویت حرفهای، ارتباطات پایدار، محتوای معتبر و استراتژیای آگاهانه برای ساختن دیدهشدن و مرجعیت نیاز دارد.",
                  "العلامة الشخصية القوية أكثر من محتوى على وسائل التواصل. تتطلب تموضعاً واضحاً وهوية مهنية وتواصلاً متسقاً ومحتوى موثوقاً واستراتيجية مقصودة لبناء الظهور والمرجعية."),
            without=t("Strong expertise may remain under-recognized, opportunities may go to more visible competitors, communication can become inconsistent, and professional reputation may not translate into meaningful business value.",
                   "تخصص قوی ممکن است نادیده بماند، فرصتها به رقبای دیدهشدهتر برسد، ارتباطات ناپایدار شود و شهرت حرفهای به ارزش تجاری معنادار تبدیل نگردد.",
                   "قد تبقى الخبرة القوية غير مقدَّرة، وتذهب الفرص إلى منافسين أكثر ظهوراً، ويصبح التواصل غير متسق، ولا تتحول السمعة المهنية إلى قيمة أعمال حقيقية."),
            flow=[t("Discover", "کشف", "اكتشاف"), t("Position", "جایگاهسازی", "تموضع"), t("Build", "ساخت", "بناء"),
                  t("Communicate", "ارتباط", "تواصل"), t("Grow", "رشد", "نمو")],
            caps=[
                t("Personal Positioning", "جایگاهسازی شخصی", "التموضع الشخصي"),
                t("Brand Identity", "هویت برند", "هوية العلامة"),
                t("Content Strategy", "استراتژی محتوا", "استراتيجية المحتوى"),
                t("Photography & Video", "عکاسی و ویدئو", "التصوير والفيديو"),
                t("Thought Leadership Content", "محتوای رهبری فکری", "محتوى القيادة الفكرية"),
                t("Social Media", "شبکههای اجتماعی", "وسائل التواصل"),
                t("PR & Communications", "روابط عمومی و ارتباطات", "العلاقات العامة والاتصالات"),
                t("Digital Presence", "حضور دیجیتال", "الحضور الرقمي"),
            ],
        ),
    ],

    "compare_title": t("When Is a Service Enough — and When Do You Need a Solution?", "چه زمانی یک خدمت کافی است — و چه زمانی به راهکار نیاز دارید؟", "متى تكفي الخدمة — ومتى تحتاج الحل؟"),
    "compare_service_label": t("SERVICE: Clear Requirement / Specific Deliverable", "خدمت: نیاز روشن / خروجی مشخص", "الخدمة: متطلب واضح / مُخرَج محدد"),
    "compare_solution_label": t("SOLUTION: Business Challenge / Diagnosis / Multiple Connected Capabilities", "راهکار: چالش کسبوکار / تشخیص / چند قابلیت بههمپیوسته", "الحل: تحدٍّ في الأعمال / تشخيص / قدرات متعددة مترابطة"),
    "compare_service_examples": [
        t("“We need a corporate website.”", "«به یک وبسایت سازمانی نیاز داریم.»", "«نحتاج موقعاً مؤسسياً.»"),
        t("“We need professional photography.”", "«به عکاسی حرفهای نیاز داریم.»", "«نحتاج تصويراً احترافياً.»"),
        t("“We need a brand identity.”", "«به هویت برند نیاز داریم.»", "«نحتاج هوية علامة.»"),
    ],
    "compare_solution_examples": [
        t("“Our sales are weak and we don't know why.”", "«فروش ما ضعیف است و نمیدانیم چرا.»", "«مبيعاتنا ضعيفة ولا نعرف السبب.»"),
        t("“We want to enter Oman but don't know how to approach the market.”", "«میخواهیم وارد عمان شویم اما نمیدانیم چگونه به بازار نزدیک شویم.»", "«نريد دخول عُمان لكننا لا نعرف كيف نقترب من السوق.»"),
        t("“Our company has grown, but our systems and brand have not.”", "«شرکت ما رشد کرده، اما سامانهها و برندمان نه.»", "«نمت شركتنا لكن أنظمتنا وعلامتنا لم تنمُ.»"),
    ],
    "compare_note": t("When the problem itself is unclear or involves several connected areas, purchasing isolated services may address the symptoms without resolving the underlying business issue.",
                      "هنگامی که خود مسئله مبهم است یا چند حوزه بههمپیوسته را در بر میگیرد، خرید خدمات پراکنده ممکن است نشانهها را برطرف کند بیآنکه مسئله زیربنایی کسبوکار حل شود.",
                      "عندما يكون المشكل نفسه غير واضح أو يمتد إلى مجالات مترابطة، قد تعالج الخدمات المعزولة الأعراض دون حلّ المسألة الجوهرية."),

    "recommend_title": t("We Diagnose Before We Prescribe.", "پیش از تجویز، تشخیص میدهیم.", "نُشخّص قبل أن نصف."),
    "recommend_intro": t(
        "Selecting a Solution on the website does not automatically define the final engagement.",
        "انتخاب یک راهکار در وبسایت بهمعنای تعیین نهایی دامنه همکاری نیست.",
        "اختيار حل على الموقع لا يحدد تلقائياً التعاقد النهائي.",
    ),
    "recommend_p2": t(
        "We first seek to understand the business, its objectives, challenges, current position, resources, and priorities. "
        "Discovery and diagnosis help us determine whether the business needs one focused service, one of our integrated "
        "Solutions, or a different combination of capabilities.",
        "نخست میکوشیم کسبوکار، اهداف، چالشها، جایگاه کنونی، منابع و اولویتهای آن را درک کنیم. "
        "کشف و تشخیص به ما کمک میکند تعیین کنیم آیا کسبوکار به یک خدمت متمرکز، یکی از راهکارهای "
        "یکپارچه ما، یا ترکیب دیگری از قابلیتها نیاز دارد.",
        "نسعى أولاً لفهم الأعمال وأهدافها وتحدياتها ووضعها الحالي ومواردها وأولوياتها. يساعدنا الاكتشاف "
        "والتشخيص على تحديد ما إذا كانت الأعمال تحتاج خدمة مركزة واحدة أو أحد حلولنا المتكاملة أو "
        "تركيبة مختلفة من القدرات.",
    ),
    "recommend_steps": [
        obj(num="01", name=t("Discovery", "کشف", "الاكتشاف"), text=t("Understand the business and objective.", "درک کسبوکار و هدف آن.", "فهم الأعمال والهدف.")),
        obj(num="02", name=t("Diagnosis", "تشخیص", "التشخيص"), text=t("Identify the actual challenge, opportunity, or bottleneck.", "شناسایی چالش، فرصت یا گلوگاه واقعی.", "تحديد التحدي أو الفرصة أو العنق الحقيقي.")),
        obj(num="03", name=t("Direction", "جهتدهی", "التوجيه"), text=t("Define priorities and the appropriate approach.", "تعیین اولویتها و رویکرد مناسب.", "تحديد الأولويات والنهج المناسب.")),
        obj(num="04", name=t("Scope", "دامنه", "النطاق"), text=t("Determine the capabilities and work required.", "تعیین قابلیتها و کارهای مورد نیاز.", "تحديد القدرات والأعمال المطلوبة.")),
        obj(num="05", name=t("Proposal", "پیشنهاد", "العرض"), text=t("Present the recommended solution, scope, timeline, and commercial proposal.", "ارائه راهکار، دامنه، زمانبندی و پیشنهاد تجاری توصیهشده.", "تقديم الحل الموصى به والنطاق والجدول الزمني والعرض التجاري.")),
    ],

    "guide_title": t("Quick Solution Guide", "راهنمای سریع راهکارها", "دليل سريع للحلول"),
    "guide_rows": [
        obj(from_text=t("Launching a business, product, branch or market", "راهاندازی کسبوکار، محصول، شعبه یا بازار", "إطلاق عمل أو منتج أو فرع أو سوق"), to="AM Launch", anchor="solution-launch"),
        obj(from_text=t("Active business with growth or performance issues", "کسبوکار فعال با مشکلات رشد یا عملکرد", "عمل نشط يعاني مشكلات نمو أو أداء"), to="AM Boost", anchor="solution-boost"),
        obj(from_text=t("Established business requiring modernization", "کسبوکار بالغ نیازمند نوسازی", "عمل راسخ يحتاج تحديثاً"), to="AM Next", anchor="solution-next"),
        obj(from_text=t("Founder / CEO / Expert requiring stronger positioning", "بنیانگذار / مدیرعامل / متخصص نیازمند جایگاهسازی قویتر", "مؤسس / رئيس تنفيذي / خبير يحتاج تموضعاً أقوى"), to="AM Icon", anchor="solution-icon"),
    ],
    "guide_note": t("Not sure? That's exactly what Discovery is for.", "مطمئن نیستید؟ دقیقاً به همین دلیل مرحله کشف وجود دارد.", "لست متأكداً؟ لهذا بالضبط وُجد الاكتشاف."),

    "cta_title": t("Not Sure Which Solution Fits Your Business?", "مطمئن نیستید کدام راهکار مناسب کسبوکارتان است؟", "لست متأكداً أي حل يناسب أعمالك؟"),
    "cta_text": t("Tell us what you are trying to achieve, what is currently not working, and where you want the business to go. We'll help identify the right direction.",
                  "بگویید میخواهید به چه چیزی برسید، چه چیزی اکنون درست کار نمیکند و میخواهید کسبوکار به کجا برود. ما به شناسایی جهت درست کمک میکنیم.",
                  "أخبرنا بما تسعى لتحقيقه، وما لا يعمل حالياً، وإلى أين تريد أن تصل بأعمالك. سنساعدك على تحديد الاتجاه الصحيح."),
    "cta_button": t("Find the Right Solution", "راهکار مناسب را پیدا کنید", "اعثر على الحل المناسب"),
}

# ────────────────────────────────────────────────────────────────────────
#  WORK (page 28)
# ────────────────────────────────────────────────────────────────────────
WORK = {
    "hero_eyebrow": t("WORK", "نمونهکارها", "أعمالنا"),
    "hero_title": t("Selected Work. Real Business Context.", "آثار منتخب. بستر واقعی کسبوکار.", "أعمال مختارة. سياق أعمال حقيقي."),
    "hero_p1": t("A curated view of selected creative work and business engagements across AM Business.",
                 "نمایی گزیده از آثار خلاقانه و همکاریهای تجاری منتخب ای ام بیزینس.",
                 "عرضة منتقاة لأعمال إبداعية وتعاقدات أعمال مختارة عبر إي إم بيزنس."),
    "hero_p2": t("Some projects are presented anonymously to protect client confidentiality and commercial sensitivity.",
                 "برخی پروژهها برای حفظ محرمانگی و حساسیت تجاری مشتریان بهصورت ناشناس ارائه میشوند.",
                 "تُعرض بعض المشاريع بشكل مجهول حفاظاً على سرية العملاء والحساسية التجارية."),

    "gallery_title": t("Selected Creative Work", "آثار خلاقانه منتخب", "أعمال إبداعية مختارة"),
    "gallery_intro": t("A selection of creative, content, photography, video, branding, and production work from AM Creative Studio.",
                       "گزیدهای از آثار خلاقانه، محتوا، عکاسی، ویدئو، برندسازی و تولید استودیو خلاقیت ای ام.",
                       "مجموعة من أعمال الإبداع والمحتوى والتصوير والفيديو والعلامات والإنتاج من استوديو إي إم الإبداعي."),
    "gallery_categories": [
        t("Videography", "فیلمبرداری", "التصوير بالفيديو"),
        t("Photography", "عکاسی", "التصوير الفوتوغرافي"),
        t("Brand & Visual Design", "برند و طراحی بصری", "العلامة والتصميم البصري"),
        t("Content Production", "تولید محتوا", "إنتاج المحتوى"),
        t("Corporate & Commercial Creative", "خلاقیت سازمانی و تجاری", "الإبداع المؤسسي والتجاري"),
    ],
    "gallery_empty": t("Selected work will be published here once approved project imagery is available.",
                       "پس از آماده شدن تصاویر تأییدشده پروژهها، آثار منتخب در اینجا منتشر خواهند شد.",
                       "ستُنشر الأعمال المختارة هنا بعد توفر صور المشاريع المعتمدة."),
    "placeholder": t("Approved project image pending", "تصویر پروژه تأییدشده در انتظار", "صورة المشروع المعتمدة بانتظار"),

    "snapshots_title": t("Selected Engagement Snapshots", "نمایههای منتخب همکاری", "لمحات من تعاقدات مختارة"),
    "snapshots_intro": t("Shown only where genuine approved engagements exist in Strategy, Marketing or Digital & AI.",
                         "تنها در صورتی نمایش داده میشود که همکاریهای واقعی و تأییدشدهای در استراتژی، بازاریابی یا دیجیتال و هوش مصنوعی وجود داشته باشد.",
                         "تُعرض فقط عند وجود تعاقدات حقيقية معتمدة في الاستراتيجية أو التسويق أو الرقمنة والذكاء الاصطناعي."),
    "snapshot_labels": obj(
        industry=t("Industry", "صنعت", "القطاع"),
        challenge=t("Business Challenge", "چالش کسبوکار", "التحدي في الأعمال"),
        role=t("AM Business Role", "نقش ای ام بیزینس", "دور إي إم بيزنس"),
        delivered=t("What We Delivered", "آنچه ارائه کردیم", "ما قدّمناه"),
    ),

    "confidential_title": t("Confidentiality Matters.", "محرمانگی اهمیت دارد.", "السرية مهمة."),
    "confidential_text": t("Some client engagements are not publicly displayed due to confidentiality and commercial sensitivity. Relevant work may be shared during qualified business discussions where appropriate.",
                           "برخی همکاریها بهدلیل محرمانگی و حساسیت تجاری بهصورت عمومی نمایش داده نمیشوند. در صورت تناسب، نمونههای مرتبط در گفتگوهای تجاری واجد شرایط به اشتراک گذاشته خواهد شد.",
                           "لا تُعرض بعض تعاقدات العملاء علناً لأسباب تتعلق بالسرية والحساسية التجارية. يمكن مشاركة الأعمال ذات الصلة خلال مناقشات أعمال مؤهلة عند الاقتضاء."),

    "cta_title": t("Looking for Relevant Work?", "به دنبال نمونهکار مرتبط هستید؟", "تبحث عن أعمال ذات صلة؟"),
    "cta_text": t("Tell us about your business and the type of work you are looking for. Where appropriate, we can share relevant examples during a qualified business discussion.",
                  "درباره کسبوکارتان و نوع کاری که به دنبال آن هستید بگویید. در صورت تناسب، میتوانیم نمونههای مرتبط را در یک گفتگوی تجاری واجد شرایط به اشتراک بگذاریم.",
                  "أخبرنا عن أعمالك ونوع العمل الذي تبحث عنه. وعند الاقتضاء، يمكننا مشاركة أمثلة ذات صلة خلال مناقشة أعمال مؤهلة."),
}

# ────────────────────────────────────────────────────────────────────────
#  WORK — Rev 1.4 overrides (kept in the same dictionary namespace)
# ────────────────────────────────────────────────────────────────────────
WORK.update({
    "hero_eyebrow": t("WORK", "نمونه‌کارها", "أعمالنا"),
    "hero_title": t("Selected Work. Real Business Context.", "آثار منتخب. بستر واقعی کسب‌وکار.", "أعمال مختارة. سياق أعمال حقيقي."),
    "hero_p1": t(
        "Relevant work and business engagements may be shared during qualified business discussions where appropriate, subject to confidentiality and client permission.",
        "نمونه‌کارها و همکاری‌های تجاری مرتبط، در صورت تناسب و با رعایت محرمانگی و مجوز مشتری، در گفتگوهای تجاری واجد شرایط به اشتراک گذاشته می‌شوند.",
        "يمكن مشاركة الأعمال والتعاقدات ذات الصلة خلال مناقشات الأعمال المؤهلة عند الاقتضاء، مع مراعاة السرية وإذن العميل.",
    ),
    "divisions_title": t("Explore Our Expertise & Portfolio", "تخصص‌ها و نمونه‌کارهای ما را کاوش کنید", "استكشف خبراتنا وأعمالنا"),
    "view_projects": t("View Projects", "مشاهده پروژه‌ها", "عرض المشاريع"),
    "cover_label": t("Approved Project Cover", "جلد پروژه تأییدشده", "غلاف مشروع معتمد"),
    "filter_label": t("Filter portfolio by division", "فیلتر نمونه‌کار بر اساس بخش", "تصفیه الأعمال حسب القسم"),
    "gallery_intro": t(
        "Portfolio items are shown with an honest label: real approved work, in-house projects, demo projects or concept projects.",
        "نمونه‌کارها با برچسب شفاف نمایش داده می‌شوند: کار واقعی تأییدشده، پروژه داخلی، پروژه نمایشی یا پروژه مفهومی.",
        "تُعرض الأعمال بوسم صريح: عمل حقيقي معتمد، مشروع داخلي، مشروع تجريبي أو مشروع تصوري.",
    ),
    "gallery_empty": t(
        "No approved public work is published in this category yet. Relevant examples may be shared during a qualified business discussion.",
        "هنوز نمونه‌کار عمومی تأییدشده‌ای در این دسته منتشر نشده است. نمونه‌های مرتبط را می‌توان در یک گفتگوی تجاری واجد شرایط به اشتراک گذاشت.",
        "لم يُنشر بعد أي عمل عام معتمد في هذه الفئة. يمكن مشاركة أمثلة ذات صلة خلال مناقشة أعمال مؤهلة.",
    ),
    "empty_cta": t("Discuss Your Project", "گفتگوی پروژه", "ناقش مشروعك"),
    "confidential_title": t("Looking for Relevant Work and Confidentiality Matters?",
                            "به دنبال نمونه‌کار مرتبط هستید و محرمانگی اهمیت دارد؟",
                            "تبحث عن أعمال ذات صلة والسرية تهمك؟"),
    "confidential_text": t(
        "Some client engagements are not publicly displayed due to confidentiality and commercial sensitivity. Tell us what you are looking for; where appropriate, relevant examples may be shared during a qualified business discussion.",
        "برخی همکاری‌ها به‌دلیل محرمانگی و حساسیت تجاری به‌صورت عمومی نمایش داده نمی‌شوند. بگویید به دنبال چه هستید؛ در صورت تناسب، نمونه‌های مرتبط در یک گفتگوی تجاری واجد شرایط به اشتراک گذاشته می‌شود.",
        "لا تُعرض بعض تعاقدات العملاء علناً لأسباب تتعلق بالسرية والحساسية التجارية. أخبرنا بما تبحث عنه؛ وعند الاقتضاء، يمكن مشاركة أمثلة ذات صلة خلال مناقشة أعمال مؤهلة.",
    ),
    "cta_title": t("Looking for Relevant Work and Confidentiality Matters?",
                   "به دنبال نمونه‌کار مرتبط هستید و محرمانگی اهمیت دارد؟",
                   "تبحث عن أعمال ذات صلة والسرية تهمك؟"),
    "connect_cta": t("View AM Business Connect", "مشاهده ای ام بیزینس کانکت", "عرض إي إم بيزنس كونكت"),
})

# ────────────────────────────────────────────────────────────────────────
#  CONTACT (pages 29–32)
# ────────────────────────────────────────────────────────────────────────
CONTACT = {
    "hero_eyebrow": t("CONTACT AM BUSINESS", "تماس با ای ام بیزینس", "اتصل بإي إم بيزنس"),
    "hero_title": t("Let's Start With What Your Business Needs.", "بیایید از نیاز کسبوکارتان آغاز کنیم.", "لنبدأ بما تحتاجه أعمالك."),
    "hero_p1": t("Whether you have a defined project, a specific service requirement, or a broader business challenge, choose the most relevant path below and tell us what you need.",
                 "چه پروژهای مشخص، چه نیاز به خدمتی معین و چه چالش گستردهتر کسبوکاری داشته باشید، مسیر مرتبط زیر را انتخاب کنید و نیازتان را بگویید.",
                 "سواء كان لديك مشروع محدد أو متطلب خدمة بعينها أو تحدٍّ أوسع في الأعمال، اختر المسار الأنسب أدناه وأخبرنا بما تحتاجه."),
    "hero_p2": t("Our team will review your request and recommend the appropriate next step.",
                 "تیم ما درخواست شما را بررسی کرده و قدم بعدی مناسب را پیشنهاد میدهد.",
                 "سيراجع فريقنا طلبك ويوصي بالخطوة التالية المناسبة."),

    "paths_title": t("Choose Your Path", "مسیر خود را انتخاب کنید", "اختر مسارك"),
    "path_project_line": t("I have a challenge or opportunity.", "چالش یا فرصتی دارم.", "لديّ تحدٍّ أو فرصة."),
    "path_build_line": t("I know which services I need.", "می‌دانم به کدام خدمات نیاز دارم.", "أعرف الخدمات التي أحتاجها."),
    "path_general_line": t("General inquiry or partnership.", "پرسش عمومی یا مشارکت.", "استفسار عام أو شراكة."),
    "paths": [
        obj(num="01", anchor="project-discussion", name=t("Discuss Your Project", "گفتگوی پروژه", "ناقش مشروعك"),
            text=t("For business challenges, growth opportunities, new initiatives, or projects where you would like AM Business to help identify the right direction.",
                   "برای چالشهای کسبوکاری، فرصتهای رشد، ابتکارات نو یا پروژههایی که میخواهید ای ام بیزینس در شناسایی جهت درست به شما کمک کند.",
                   "لتحديات الأعمال وفرص النمو والمبادرات الجديدة أو المشاريع التي تريد أن يساعدك إي إم بيزنس فيها على تحديد الاتجاه الصحيح."),
            link=t("Start a Project Discussion", "آغاز گفتگوی پروژه", "ابدأ مناقشة المشروع")),
        obj(num="02", anchor="build-request", name=t("Build Your Request", "درخواست خود را بسازید", "أنشئ طلبك"),
            text=t("For clients who already know which services or scope they require. Build your request and our team will review the requirements.",
                   "برای مشتریانی که از قبل میدانند به کدام خدمات یا دامنه نیاز دارند. درخواستتان را بسازید؛ تیم ما نیازها را بررسی خواهد کرد.",
                   "للعملاء الذين يعرفون مسبقاً الخدمات أو النطاق المطلوب. أنشئ طلبك وسيراجع فريقنا المتطلبات."),
            link=t("Build Your Request", "درخواست خود را بسازید", "أنشئ طلبك")),
        obj(num="03", anchor="general-contact", name=t("General Contact", "تماس عمومی", "تواصل عام"),
            text=t("For general inquiries, partnerships, introductions, or other business-related communication.",
                   "برای پرسشهای عمومی، مشارکتها، معرفیها یا سایر ارتباطات مرتبط با کسبوکار.",
                   "للاستفسارات العامة والشراكات والتعاريف وغيرها من التواصلات المتصلة بالأعمال."),
            link=t("Contact AM Business", "تماس با ای ام بیزینس", "تواصل مع إي إم بيزنس")),
    ],

    "project_title": t("Tell Us About Your Business", "درباره کسبوکارتان بگویید", "أخبرنا عن أعمالك"),
    "project_intro": t("You don't need to know exactly which service or solution you need. Tell us what you are trying to achieve, improve, launch, or solve.",
                       "لازم نیست دقیقاً بدانید به کدام خدمت یا راهکار نیاز دارید. بگویید میخواهید به چه چیزی برسید، چه چیزی را بهبود دهید، راهاندازی کنید یا حل کنید.",
                       "لا تحتاج أن تعرف بالضبط الخدمة أو الحل المطلوب. أخبرنا بما تحاول تحقيقه أو تحسينه أو إطلاقه أو حلّه."),

    "build_title": t("Build Your Request", "درخواست خود را بسازید", "أنشئ طلبك"),
    "build_intro": t("Already know what you need? Select the relevant services and provide the approximate scope. Our team will review your request and prepare the appropriate next step.",
                     "از قبل میدانید چه میخواهید؟ خدمات مرتبط را انتخاب کنید و دامنه تقریبی را مشخص نمایید. تیم ما درخواست را بررسی و قدم بعدی مناسب را آماده میکند.",
                     "هل تعرف ما تحتاجه مسبقاً؟ اختر الخدمات ذات الصلة وحدّد النطاق التقريبي. سيراجع فريقنا الطلب ويُعدّ الخطوة التالية المناسبة."),
    "build_steps": [
        obj(num="1", label=t("Engagement Type", "نوع همکاری", "نوع التعاقد")),
        obj(num="2", label=t("Divisions", "بخشها", "الأقسام")),
        obj(num="3", label=t("Select Services", "انتخاب خدمات", "اختيار الخدمات")),
        obj(num="4", label=t("Quantity / Scope", "تعداد / دامنه", "الكمية / النطاق")),
        obj(num="5", label=t("Contact", "اطلاعات تماس", "بيانات التواصل")),
    ],
    "build_step1": t("One-Time Project / Monthly or Ongoing Support / Not Sure", "پروژه یکباره / پشتیبانی ماهانه یا مستمر / مطمئن نیستم", "مشروع لمرة واحدة / دعم شهري أو مستمر / غير متأكد"),
    "build_scope_hint": t("Reels: 1 / 3 / 5 / 8 / Custom · Video: 1 Hour / 2 Hours / Half Day / Full Day / Custom · Photography: 1 Hour / 2 Hours / Half Day / Full Day / Custom · Graphic Design: 1 / 5 / 10 / 20 / Custom · Website: Landing Page / Up to 5 Pages / Up to 10 Pages / E-commerce / Custom",
                           "ریلز: ۱ / ۳ / ۵ / ۸ / سفارشی · فیلم: ۱ ساعت / ۲ ساعت / نیم‌روز / تمام‌روز / سفارشی · عکاسی: ۱ ساعت / ۲ ساعت / نیم‌روز / تمام‌روز / سفارشی · طراحی گرافیک: ۱ / ۵ / ۱۰ / ۲۰ / سفارشی · وب‌سایت: صفحه فرود / تا ۵ صفحه / تا ۱۰ صفحه / فروشگاهی / سفارشی",
                           "الريلز: ١ / ٣ / ٥ / ٨ / مخصص · الفيديو: ساعة / ساعتان / نصف يوم / يوم كامل / مخصص · التصوير: ساعة / ساعتان / نصف يوم / يوم كامل / مخصص · التصميم الجرافيكي: ١ / ٥ / ١٠ / ٢٠ / مخصص · الموقع: صفحة هبوط / حتى ٥ صفحات / حتى ١٠ صفحات / متجر إلكتروني / مخصص"),
    "build_free_text_hint": t("Strategy, Market Entry, CRM, Automation, AI: Briefly describe what you need.",
                              "استراتژی، ورود به بازار، CRM، اتوماسیون، هوش مصنوعی: بهاختصار نیازتان را توضیح دهید.",
                              "الاستراتيجية، دخول السوق، CRM، الأتمتة، الذكاء الاصطناعي: صف احتياجك باختصار."),

    "general_title": t("General Contact", "تماس عمومی", "تواصل عام"),

    "direct_title": t("Direct Contact", "تماس مستقیم", "تواصل مباشر"),
    "direct_location": t("Muscat, Sultanate of Oman", "مسقط، سلطنت عمان", "مسقط، سلطنة عُمان"),
    "direct_email_label": t("Email", "ایمیل", "البريد"),
    "direct_phone_label": t("Phone / WhatsApp", "تلفن / واتساپ", "الهاتف / واتساب"),
    "direct_location_label": t("Based In", "مستقر در", "المقر"),
    "direct_social_label": t("Connect With Us", "با ما در ارتباط باشید", "تواصل معنا"),
    "direct_email_pending": t("Email to be confirmed", "ایمیل در انتظار تأیید", "البريد بانتظار التأكيد"),
    "direct_phone_pending": t("Phone to be confirmed", "تلفن در انتظار تأیید", "الهاتف بانتظار التأكيد"),

    "next_title": t("What Happens Next?", "بعد از ارسال چه میشود؟", "ماذا يحدث بعد ذلك؟"),
    "next_steps": [
        obj(num="01", name=t("We Review", "بررسی میکنیم", "نراجع"), text=t("Our team reviews your request and the information provided.", "تیم ما درخواست و اطلاعات ارائهشده را بررسی میکند.", "يراجع فريقنا طلبك والمعلومات المقدمة.")),
        obj(num="02", name=t("We Connect", "ارتباط برقرار میکنیم", "نتواصل"), text=t("We contact you to better understand the requirement where necessary.", "در صورت نیاز برای درک بهتر نیاز با شما تماس میگیریم.", "نتواصل معك لفهم المتطلب بشكل أفضل عند اللزوم.")),
        obj(num="03", name=t("We Define the Next Step", "قدم بعدی را تعیین میکنیم", "نحدد الخطوة التالية"), text=t("Depending on the requirement, the next step may involve discovery, scope definition, or a formal proposal.", "بسته به نیاز، قدم بعدی میتواند کشف، تعیین دامنه یا ارائه پیشنهاد رسمی باشد.", "بحسب المتطلب، قد تكون الخطوة التالية الاكتشاف أو تحديد النطاق أو عرضاً رسمياً.")),
    ],

    "closing_title": t("Every Business Starts From a Different Point.", "هر کسبوکاری از نقطهای متفاوت آغاز میکند.", "كل عمل يبدأ من نقطة مختلفة."),
    "closing_text": t("You don't need to know exactly which service or solution you need before contacting AM Business. Start with the business need — we'll help structure the next step.",
                      "پیش از تماس با ای ام بیزینس لازم نیست دقیقاً بدانید به کدام خدمت یا راهکار نیاز دارید. از نیاز کسبوکار شروع کنید — ما به ساختاردهی قدم بعدی کمک میکنیم.",
                      "لا تحتاج أن تعرف بالضبط الخدمة أو الحل قبل التواصل مع إي إم بيزنس. ابدأ بحاجة العمل — وسنساعدك على هيكلة الخطوة التالية."),

    "success_title": t("Thank You", "متشکریم", "شكراً لك"),
    "success_text": t("Your request has been received. Our team will review the information and contact you regarding the appropriate next step.",
                      "درخواست شما دریافت شد. تیم ما اطلاعات را بررسی کرده و درباره قدم بعدی مناسب با شما تماس میگیرد.",
                      "تم استلام طلبك. سيراجع فريقنا المعلومات ويتواصل معك بشأن الخطوة التالية المناسبة."),
    "error_text": t("Please review the highlighted fields and submit again.",
                    "لطفاً فیلدهای مشخصشده را بررسی و دوباره ارسال کنید.",
                    "يرجى مراجعة الحقول المميزة وإعادة الإرسال."),
}

# ────────────────────────────────────────────────────────────────────────
#  CONTACT — Rev 1.4 overrides
# ────────────────────────────────────────────────────────────────────────
CONTACT.update({
    "success_title": t("Thank you.", "متشکریم.", "شكراً لك."),
    "success_text": t(
        "Thank you. Your request has been received. Our team will review the information and contact you regarding the appropriate next step.",
        "متشکریم. درخواست شما دریافت شد. تیم ما اطلاعات را بررسی کرده و درباره قدم بعدی مناسب با شما تماس می‌گیرد.",
        "شكراً لك. تم استلام طلبك. سيراجع فريقنا المعلومات ويتواصل معك بشأن الخطوة التالية المناسبة.",
    ),
    "error_text": t(
        "We couldn't submit your request. Please try again, or contact us directly.",
        "درخواست شما ثبت نشد. لطفاً دوباره تلاش کنید یا مستقیماً با ما تماس بگیرید.",
        "تعذّر إرسال طلبك. يرجى المحاولة مرة أخرى أو التواصل معنا مباشرة.",
    ),
    "build_intro": t(
        "Already know what you need? Select the relevant services and provide the appropriate scope. Our team will review your request and prepare the appropriate next step.",
        "از قبل می‌دانید چه می‌خواهید؟ خدمات مرتبط را انتخاب کنید و دامنه مناسب را مشخص نمایید. تیم ما درخواست را بررسی و قدم بعدی مناسب را آماده می‌کند.",
        "هل تعرف ما تحتاجه مسبقاً؟ اختر الخدمات ذات الصلة وحدّد النطاق المناسب. سيراجع فريقنا الطلب ويُعدّ الخطوة التالية المناسبة.",
    ),
    "next_title": t("Every Business Starts From a Different Point.",
                    "هر کسب‌وکاری از نقطه‌ای متفاوت آغاز می‌کند.",
                    "كل عمل يبدأ من نقطة مختلفة."),
    "direct_instagram_label": t("Instagram", "اینستاگرام", "إنستغرام"),
    "direct_website_label": t("Website", "وب‌سایت", "الموقع"),
    "context_interested": t("Interested in", "علاقه‌مند به", "مهتم بـ"),
    "change_selection": t("Change selection", "تغییر انتخاب", "تغيير الاختيار"),
    "change_solution_link": t("Change selection", "تغییر انتخاب", "تغيير الاختيار"),
    "selected_context_div": t("Selected division", "بخش انتخاب‌شده", "القسم المختار"),
    "not_sure_rule": t(
        "Choosing “Not Sure – Please Recommend” clears the other options, and choosing any other option clears “Not Sure”.",
        "انتخاب «مطمئن نیستم – پیشنهاد بدهید» سایر گزینه‌ها را پاک می‌کند و انتخاب هر گزینه دیگر «مطمئن نیستم» را پاک می‌کند.",
        "اختيار «غير متأكد – يرجى التوصية» يمسح الخيارات الأخرى، واختيار أي خيار آخر يمسح «غير متأكد».",
    ),
    "min_division_service": t(
        "Select at least one service for each selected division.",
        "برای هر بخش انتخاب‌شده حداقل یک خدمت انتخاب کنید.",
        "اختر خدمة واحدة على الأقل لكل قسم مختار.",
    ),
    "custom_scope_required": t(
        "Please describe your custom quantity for",
        "لطفاً مقدار سفارشی را توضیح دهید برای",
        "يرجى وصف الكمية المخصصة لـ",
    ),
    "scope_notes_title": t("Scope / Quantity Notes", "یادداشت دامنه / تعداد", "ملاحظات النطاق / الكمية"),
    "additional_details": t("Additional details", "جزئیات بیشتر", "تفاصيل إضافية"),
    "custom_option": t("Custom", "سفارشی", "مخصص"),
    "unit_reels": t("Reels", "ریلز", "الريلز"),
    "unit_photography": t("Photography", "عکاسی", "التصوير"),
    "unit_videography": t("Videography", "فیلمبرداری", "الفيديو"),
    "unit_graphic_design": t("Graphic Design", "طراحی گرافیک", "التصميم الجرافيكي"),
    "unit_website": t("Website", "وب‌سایت", "الموقع"),
    "back": t("Back", "بازگشت", "رجوع"),
    "continue": t("Continue", "ادامه", "متابعة"),
})

# ────────────────────────────────────────────────────────────────────────
#  CONNECT (standalone page — brief V1.1)
# ────────────────────────────────────────────────────────────────────────
CONNECT = {
    "hero_eyebrow": t("AM Business Connect", "ای ام بیزینس کانکت", "إي إم بيزنس كونكت"),
    "hero_title": t("AM Business Connect", "ای ام بیزینس کانکت", "إي إم بيزنس كونكت"),
    "hero_p1": t("From Vision to Success.", "از چشم‌انداز تا موفقیت.", "من الرؤية إلى النجاح."),
    "hero_p2": t("Strategy, creative, marketing and digital solutions.",
                 "استراتژی، خلاقیت، بازاریابی و راهکارهای دیجیتال.",
                 "الاستراتيجية والإبداع والتسويق والحلول الرقمية."),
    "hero_note": t(
        "A shareable page for clients and partners: official company documents and clearly labelled work examples across our four divisions.",
        "صفحه‌ای قابل اشتراک‌گذاری برای مشتریان و شرکا: اسناد رسمی شرکت و نمونه‌کارهای با برچسب شفاف در چهار بخش ما.",
        "صفحة قابلة للمشاركة للعملاء والشركاء: وثائق الشركة الرسمية وأمثلة أعمال موسومة بوضوح عبر أقسامنا الأربعة.",
    ),
    "documents_title": t("Company Documents", "اسناد شرکت", "وثائق الشركة"),
    "documents_intro": t("View a document in your browser or download the same approved file.",
                         "سند را در مرورگر مشاهده کنید یا همان فایل تأییدشده را دانلود نمایید.",
                         "اعرض الوثيقة في متصفحك أو نزّل الملف المعتمد نفسه."),
    "documents_empty": t("Approved company documents will be published here.",
                         "اسناد تأییدشده شرکت به‌زودی در اینجا منتشر می‌شوند.",
                         "ستُنشر وثائق الشركة المعتمدة هنا."),
    "explore_title": t("Explore Our Divisions", "بخش‌های ما را کاوش کنید", "استكشف أقسامنا"),
    "explore_intro": t("Four integrated divisions. Open the exact services section or view that division’s portfolio.",
                       "چهار بخش یکپارچه. بخش خدمات دقیق را باز کنید یا نمونه‌کارهای همان بخش را ببینید.",
                       "أربعة أقسام متكاملة. افتح قسم الخدمات المحدد أو اعرض أعمال ذلك القسم."),
    "explore_services": t("Explore Services", "مشاهده خدمات", "استكشف الخدمات"),
    "view_projects": t("View Projects", "مشاهده پروژه‌ها", "عرض المشاريع"),
    "portfolio_title": t("Portfolio by Division", "نمونه‌کارها بر اساس بخش", "الأعمال حسب القسم"),
    "portfolio_intro": t("Only work with a viewable output and recorded management approval is published here. Every card carries an honest label — real approved work, in-house, demo or concept — and demo or concept items are never presented as client work or promised outcomes.",
                         "تنها کارهایی که خروجی قابل مشاهده و تأیید مدیریت دارند در اینجا منتشر می‌شوند. هر کارت برچسبی شفاف دارد — کار واقعی تأییدشده، داخلی، نمایشی یا مفهومی — و موارد نمایشی یا مفهومی هرگز به‌عنوان کار مشتری یا نتیجه تضمین‌شده ارائه نمی‌شوند.",
                         "لا يُنشر هنا إلا العمل ذو المخرج القابل للعرض والموافقة الإدارية المسجلة. كل بطاقة تحمل وسماً صريحاً — عمل حقيقي معتمد، داخلي، تجريبي أو تصوري — ولا تُعرض العناصر التجريبية أو التصورية أبداً كأعمال عملاء أو نتائج مضمونة."),
    "gallery_empty": t("No public approved examples in this division yet. Relevant examples may be shared in a qualified business discussion.",
                       "هنوز نمونه‌های عمومی تأییدشده‌ای در این بخش وجود ندارد. نمونه‌های مرتبط را می‌توان در یک گفتگوی تجاری واجد شرایط به اشتراک گذاشت.",
                       "لا توجد أمثلة عامة معتمدة في هذا القسم بعد. يمكن مشاركة أمثلة ذات صلة خلال مناقشة أعمال مؤهلة."),
    "gallery_count_label": t("images", "تصویر", "صورة"),
    "project_type_real": t("Approved Project", "پروژه تأییدشده", "مشروع معتمد"),
    "project_type_in_house": t("In-house Project", "پروژه داخلی", "مشروع داخلي"),
    "project_type_demo": t("Demo Project", "پروژه نمایشی", "مشروع تجريبي"),
    "project_type_concept": t("Concept Project", "پروژه مفهومی", "مشروع تصوري"),
    "policy_title": t("Publishing & Confidentiality Policy", "سیاست انتشار و محرمانگی", "سياسة النشر والسرية"),
    "policy_text": t(
        "Public examples are approved for viewing and sharing. Private examples are shared only with serious clients in a controlled environment, and confidential client information, raw files, credentials, source code and internal methods are never published. Hiding a page is not security.",
        "نمونه‌های عمومی برای مشاهده و اشتراک‌گذاری تأیید شده‌اند. نمونه‌های خصوصی تنها با مشتریان جدی در محیطی کنترل‌شده به اشتراک گذاشته می‌شوند و اطلاعات محرمانه مشتری، فایل‌های خام، اعتبارنامه‌ها، کد منبع و روش‌های داخلی هرگز منتشر نمی‌شود. مخفی کردن صفحه به‌معنای امنیت نیست.",
        "الأمثلة العامة معتمدة للعرض والمشاركة. تُشارك الأمثلة الخاصة فقط مع العملاء الجادين في بيئة مضبوطة، ولا تُنشر أبداً معلومات العملاء السرية أو الملفات الخام أو بيانات الدخول أو الشيفرة المصدرية أو المنهجيات الداخلية. إخفاء الصفحة ليس أماناً.",
    ),
    "showreel_title": t("Showreel", "شوریل", "شوريل"),
    "showreel_note": t("Optional · 30–60 seconds · Click to play", "اختیاری · ۳۰ تا ۶۰ ثانیه · برای پخش کلیک کنید", "اختياري · ٣٠–٦٠ ثانية · انقر للتشغيل"),
    "showreel_play": t("Play Showreel", "پخش شوریل", "تشغيل الشوريل"),
    "social_title": t("Follow & Connect With Us", "ما را دنبال کنید و با ما در ارتباط باشید", "تابعنا وتواصل معنا"),
    "cta_title": t("Let's discuss your business.", "بیایید درباره کسب‌وکارتان گفتگو کنیم.", "لنناقش أعمالك."),
    "cta_text": t("Let's explore how AM Business can support your next step.",
                  "بیایید بررسی کنیم ای ام بیزینس چگونه می‌تواند از قدم بعدی شما پشتیبانی کند.",
                  "لنستكشف كيف يمكن لإي إم بيزنس دعم خطوتك التالية."),
    "cta_button": t("Discuss Your Project", "گفتگوی پروژه", "ناقش مشروعك"),
    "back_to_connect": t("Back to AM Business Connect", "بازگشت به ای ام بیزینس کانکت", "العودة إلى إي إم بيزنس كونكت"),
    "meta_title": t("AM Business Connect — Company Documents & Portfolio",
                    "ای ام بیزینس کانکت — اسناد شرکت و نمونه‌کارها",
                    "إي إم بيزنس كونكت — وثائق الشركة والأعمال"),
    "meta_description": t(
        "AM Business Connect: official company documents and clearly labelled portfolio examples across Strategy, Creative, Marketing and Digital & AI.",
        "ای ام بیزینس کانکت: اسناد رسمی شرکت و نمونه‌کارهای با برچسب شفاف در استراتژی، خلاقیت، بازاریابی و دیجیتال و هوش مصنوعی.",
        "إي إم بيزنس كونكت: وثائق الشركة الرسمية وأمثلة أعمال موسومة بوضوح في الاستراتيجية والإبداع والتسويق والرقمنة والذكاء الاصطناعي.",
    ),
}

# ────────────────────────────────────────────────────────────────────────
#  CONNECT partner configuration (shown as secondary language on the page)
# ────────────────────────────────────────────────────────────────────────
CONNECT_LANGS = {
    "EN": t("English", "انگلیسی", "الإنجليزية"),
    "AR": t("Arabic", "عربی", "العربية"),
    "FA": t("Persian", "فارسی", "الفارسية"),
}

# ────────────────────────────────────────────────────────────────────────
#  Form labels / choice labels (used to localise ModelForm output)
# ────────────────────────────────────────────────────────────────────────
FORM_LABELS = {
    "name": t("Full Name", "نام کامل", "الاسم الكامل"),
    "company": t("Company / Organization", "شرکت / سازمان", "الشركة / المؤسسة"),
    "role": t("Position / Role", "سمت / نقش", "المنصب / الدور"),
    "email": t("Email", "ایمیل", "البريد الإلكتروني"),
    "country_code": t("Country Code", "کد کشور", "رمز الدولة"),
    "phone": t("Phone / WhatsApp", "تلفن / واتساپ", "الهاتف / واتساب"),
    "country": t("Country / Market", "کشور / بازار", "الدولة / السوق"),
    "website": t("Website / Social Link", "وبسایت / لینک اجتماعی", "الموقع / رابط التواصل"),
    "goal": t("What are you trying to achieve or solve?", "می‌خواهید به چه چیزی برسید یا چه چیزی را حل کنید؟", "ما الذي تحاول تحقيقه أو حلّه؟"),
    "needs": t("What Best Describes Your Need?", "کدام گزینه بهترین توصیف نیاز شماست؟", "ما الذي يصف احتياجك بأفضل شكل؟"),
    "engagement": t("Preferred Engagement", "نوع همکاری ترجیحی", "التعاقد المفضل"),
    "timeline": t("Timeline", "زمانبندی", "الجدول الزمني"),
    "notes": t("Anything Else We Should Know?", "نکته دیگری که باید بدانیم؟", "هل هناك شيء آخر يجب أن نعرفه؟"),
    "divisions": t("Divisions", "بخش‌ها", "الأقسام"),
    "services": t("Services", "خدمات", "الخدمات"),
    "scope": t("Scope / Quantity Notes", "توضیحات دامنه / تعداد", "ملاحظات النطاق / الكمية"),
    "reason": t("Reason for Contact", "دلیل تماس", "سبب التواصل"),
    "message": t("Message", "پیام", "الرسالة"),
    "consent": t("I agree to be contacted by AM Business regarding my inquiry and accept the Privacy Policy.",
                 "موافقم که ای ام بیزینس درباره درخواستم با من تماس بگیرد و سیاست حفظ حریم خصوصی را میپذیرم.",
                 "أوافق على أن يتواصل معي إي إم بيزنس بخصوص استفساري وأقبل سياسة الخصوصية."),
}

FORM_LABELS.update({
    "consent": t(
        "I agree to be contacted by AM Business regarding my inquiry. My information will be handled in accordance with the Privacy Policy.",
        "موافقم که ای ام بیزینس درباره درخواستم با من تماس بگیرد. اطلاعات من مطابق سیاست حفظ حریم خصوصی پردازش خواهد شد.",
        "أوافق على أن يتواصل معي إي إم بيزنس بخصوص استفساري. ستُعامل معلوماتي وفقاً لسياسة الخصوصية.",
    ),
    "scope_notes": t("Additional details", "جزئیات بیشتر", "تفاصيل إضافية"),
    "selected_division": t("Division", "بخش", "القسم"),
    "selected_solution": t("Selected solution", "راهکار انتخاب‌شده", "الحل المختار"),
})

FORM_HELP = {
    "scope": t("Tell us the approximate quantity or scope you have in mind.",
               "تعداد یا دامنه تقریبی مورد نظرتان را بگویید.",
               "أخبرنا بالكمية أو النطاق التقريبي الذي تتصوره."),
    "notes": t("Optional", "اختیاری", "اختياري"),
}

CHOICE_LABELS = {
    "new_business": t("New Business / Launch", "کسبوکار نو / راهاندازی", "عمل جديد / إطلاق"),
    "growth_sales": t("Growth / Sales", "رشد / فروش", "النمو / المبيعات"),
    "marketing": t("Marketing", "بازاریابی", "التسويق"),
    "brand_creative": t("Brand / Creative", "برند / خلاقیت", "العلامة / الإبداع"),
    "market_entry": t("Market Entry", "ورود به بازار", "دخول السوق"),
    "digital_website": t("Digital / Website", "دیجیتال / وبسایت", "الرقمنة / الموقع"),
    "crm_automation": t("CRM / Automation", "CRM / اتوماسیون", "إدارة علاقات العملاء / الأتمتة"),
    "ai_technology": t("AI / Technology", "هوش مصنوعی / فناوری", "الذكاء الاصطناعي / التقنية"),
    "transformation": t("Business Transformation", "تحول کسبوکار", "تحول الأعمال"),
    "personal_brand": t("Personal Brand", "برند شخصی", "العلامة الشخصية"),
    "not_sure": t("Not Sure – Please Recommend", "مطمئن نیستم – پیشنهاد بدهید", "غير متأكد – يرجى التوصية"),
    "one_time": t("One-Time Project", "پروژه یکباره", "مشروع لمرة واحدة"),
    "ongoing": t("Monthly or Ongoing Support", "پشتیبانی ماهانه یا مستمر", "دعم شهري أو مستمر"),
    "not_sure": t("Not Sure", "مطمئن نیستم", "غير متأكد"),
    "not_sure_need": t("Not Sure – Please Recommend", "مطمئن نیستم – پیشنهاد بدهید", "غير متأكد – يرجى التوصية"),
    "scope_custom": t("Custom", "سفارشی", "مخصص"),
    "1": t("1", "۱", "١"),
    "3": t("3", "۳", "٣"),
    "5": t("5", "۵", "٥"),
    "8": t("8", "۸", "٨"),
    "10": t("10", "۱۰", "١٠"),
    "20": t("20", "۲۰", "٢٠"),
    "1_hour": t("1 Hour", "۱ ساعت", "ساعة واحدة"),
    "2_hours": t("2 Hours", "۲ ساعت", "ساعتان"),
    "half_day": t("Half Day", "نیم‌روز", "نصف يوم"),
    "full_day": t("Full Day", "تمام‌روز", "يوم كامل"),
    "landing_page_scope": t("Landing Page", "صفحه فرود", "صفحة هبوط"),
    "pages_5": t("Up to 5 Pages", "تا ۵ صفحه", "حتى ٥ صفحات"),
    "pages_10": t("Up to 10 Pages", "تا ۱۰ صفحه", "حتى ١٠ صفحات"),
    "ecommerce": t("E-commerce", "فروشگاهی", "متجر إلكتروني"),
    "asap": t("As Soon As Possible", "هرچه سریعتر", "في أقرب وقت ممكن"),
    "one_month": t("Within 1 Month", "ظرف یک ماه", "خلال شهر"),
    "one_to_three": t("1–3 Months", "۱ تا ۳ ماه", "١–٣ أشهر"),
    "three_plus": t("3+ Months", "بیش از ۳ ماه", "أكثر من ٣ أشهر"),
    "flexible": t("Flexible / Not Sure", "انعطافپذیر / مطمئن نیستم", "مرن / غير متأكد"),
    "general_inquiry": t("General Inquiry", "پرسش عمومی", "استفسار عام"),
    "partnership": t("Business Partnership", "مشارکت تجاری", "شراكة أعمال"),
    "supplier": t("Supplier or Specialist Collaboration", "همکاری تأمینکننده یا متخصص", "تعاون مورد أو متخصص"),
    "media": t("Media / PR", "رسانه / روابط عمومی", "الإعلام / العلاقات العامة"),
    "other": t("Other", "سایر", "أخرى"),
    "strategy": t("AM Strategy & Advisory", "استراتژی و مشاوره ای ام", "إي إم للاستراتيجية والاستشارات"),
    "creative": t("AM Creative Studio", "استودیو خلاقیت ای ام", "إي إم للاستوديو الإبداعي"),
    "digital": t("AM Digital & AI Solutions", "راهکارهای دیجیتال و هوش مصنوعی ای ام", "إي إم للحلول الرقمية والذكاء الاصطناعي"),
    # Group headings for the Build Request service catalogue.  They are
    # separate keys because "marketing" is also a service-need option.
    "division_strategy": t("AM Strategy & Advisory", "استراتژی و مشاوره ای ام", "إي إم للاستراتيجية والاستشارات"),
    "division_creative": t("AM Creative Studio", "استودیو خلاقیت ای ام", "إي إم للاستوديو الإبداعي"),
    "division_marketing": t("AM Marketing & Growth", "بازاریابی و رشد ای ام", "إي إم للتسويق والنمو"),
    "division_digital": t("AM Digital & AI Solutions", "راهکارهای دیجیتال و هوش مصنوعی ای ام", "إي إم للحلول الرقمية والذكاء الاصطناعي"),
    "market_research": t("Market Research", "پژوهش بازار", "بحوث السوق"),
    "competitor_analysis": t("Competitor Analysis", "تحلیل رقبا", "تحليل المنافسين"),
    "business_strategy": t("Business Strategy", "استراتژی کسبوکار", "استراتيجية الأعمال"),
    "growth_strategy": t("Growth Strategy", "استراتژی رشد", "استراتيجية النمو"),
    "go_to_market": t("Go-to-Market", "ورود به بازار هدف", "الذهاب إلى السوق"),
    "strategic_advisory": t("Strategic Advisory", "مشاوره استراتژیک", "الاستشارات الاستراتيجية"),
    "brand_identity": t("Brand Identity", "هویت برند", "هوية العلامة"),
    "graphic_design": t("Graphic Design", "طراحی گرافیک", "التصميم الجرافيكي"),
    "company_profile": t("Company Profile", "پروفایل شرکت", "ملف الشركة"),
    "photography": t("Photography", "عکاسی", "التصوير الفوتوغرافي"),
    "videography": t("Videography", "فیلمبرداری", "التصوير بالفيديو"),
    "reels": t("Reels", "ریلز", "الريلز"),
    "corporate_video": t("Corporate / Commercial Video", "ویدئوی سازمانی / تجاری", "فيديو مؤسسي / تجاري"),
    "motion_graphics": t("Motion Graphics", "موشن گرافیک", "الرسوم المتحركة"),
    "ai_video": t("AI-Powered Video Production", "تولید ویدئوی مبتنی بر هوش مصنوعی", "إنتاج فيديو مدعوم بالذكاء الاصطناعي"),
    "marketing_strategy": t("Marketing Strategy", "استراتژی بازاریابی", "استراتيجية التسويق"),
    "social_media": t("Social Media Management", "مدیریت شبکههای اجتماعی", "إدارة وسائل التواصل"),
    "content_marketing": t("Content Marketing", "بازاریابی محتوا", "تسويق المحتوى"),
    "campaign_management": t("Campaign Management", "مدیریت کمپین", "إدارة الحملات"),
    "paid_advertising": t("Paid Advertising", "تبلیغات پولی", "الإعلان المدفوع"),
    "lead_generation": t("Lead Generation", "تولید سرنخ", "توليد العملاء المحتملين"),
    "pr_communications": t("PR / Communications", "روابط عمومی / ارتباطات", "العلاقات العامة / الاتصالات"),
    "website": t("Website", "وبسایت", "الموقع الإلكتروني"),
    "landing_page": t("Landing Page", "صفحه فرود", "صفحة الهبوط"),
    "digital_platform": t("Digital Platform", "بستر دیجیتال", "منصة رقمية"),
    "crm": t("CRM", "مدیریت ارتباط با مشتری", "إدارة علاقات العملاء"),
    "automation": t("Automation", "اتوماسیون", "الأتمتة"),
    "ai_solutions": t("AI Solutions", "راهکارهای هوش مصنوعی", "حلول الذكاء الاصطناعي"),
    "dashboards": t("Dashboards / Reporting", "داشبوردها / گزارشگیری", "لوحات المعلومات / التقارير"),
    "digital_optimization": t("Digital Optimization", "بهینهسازی دیجیتال", "التحسين الرقمي"),
    "+other": t("Other", "سایر", "أخرى"),
    "": t("— Select —", "— انتخاب کنید —", "— اختر —"),
}

CHOICE_LABELS.update({
    "+968": t("Oman +968", "عمان +968", "عُمان +968"),
    "+971": t("UAE +971", "امارات +971", "الإمارات +971"),
    "+966": t("Saudi Arabia +966", "عربستان +966", "السعودية +966"),
    "+974": t("Qatar +974", "قطر +974", "قطر +974"),
    "+973": t("Bahrain +973", "بحرین +973", "البحرين +973"),
    "+965": t("Kuwait +965", "کویت +965", "الكويت +965"),
    "+98": t("Iran +98", "ایران +98", "إيران +98"),
    "+91": t("India +91", "هند +91", "الهند +91"),
    "+44": t("UK +44", "بریتانیا +44", "المملكة المتحدة +44"),
    "+1": t("USA / Canada +1", "آمریکا / کانادا +1", "الولايات المتحدة / كندا +1"),
})

# Rev 1.5 (R04): form validation errors and dynamic messages in all three languages.
_FORM_ERROR_TEXT = {
    "This field is required.": (
        "این فیلد اجباری است.",
        "هذا الحقل مطلوب.",
    ),
    "Enter a valid value.": (
        "یک مقدار معتبر وارد کنید.",
        "أدخل قيمة صحيحة.",
    ),
    "Enter a valid email address.": (
        "یک آدرس ایمیل معتبر وارد کنید.",
        "أدخل بريداً إلكترونياً صحيحاً.",
    ),
    "Enter a valid URL.": (
        "یک نشانی وب معتبر وارد کنید.",
        "أدخل عنوان موقع إلكتروني صحيحاً.",
    ),
    "Please enter your full name.": (
        "لطفاً نام کامل خود را وارد کنید.",
        "يرجى إدخال اسمك الكامل.",
    ),
    "Please enter a valid country code, e.g. +90.": (
        "لطفاً یک کد کشور معتبر وارد کنید، مثلاً +90.",
        "يرجى إدخال رمز دولة صحيح، مثل +90.",
    ),
    "Please enter a valid phone number (7–15 digits).": (
        "لطفاً یک شماره تلفن معتبر (۷ تا ۱۵ رقم) وارد کنید.",
        "يرجى إدخال رقم هاتف صحيح (من ٧ إلى ١٥ رقماً).",
    ),
    "Oman numbers must be 8 digits starting with 9 (e.g. 9xxxxxxx).": (
        "شماره‌های عمان باید ۸ رقم بوده و با ۹ شروع شوند (مثلاً 9xxxxxxx).",
        "يجب أن تتكون أرقام عُمان من ٨ أرقام تبدأ بـ 9 (مثل 9xxxxxxx).",
    ),
    "Please enter a valid web address.": (
        "لطفاً یک نشانی وب معتبر وارد کنید.",
        "يرجى إدخال عنوان موقع إلكتروني صحيح.",
    ),
    "Please describe what you want to achieve.": (
        "لطفاً توضیح دهید به چه چیزی می‌خواهید برسید.",
        "يرجى وصف ما تريد تحقيقه.",
    ),
    "'Not Sure – Please Recommend' cannot be combined with other options.": (
        "گزینه «مطمئن نیستم – پیشنهاد بدهید» را نمی‌توان با گزینه‌های دیگر ترکیب کرد.",
        "لا يمكن الجمع بين «غير متأكد – يرجى التوصية» وخيارات أخرى.",
    ),
    "Please select at least one division.": (
        "لطفاً حداقل یک بخش انتخاب کنید.",
        "يرجى اختيار قسم واحد على الأقل.",
    ),
    "Please select at least one service.": (
        "لطفاً حداقل یک خدمت انتخاب کنید.",
        "يرجى اختيار خدمة واحدة على الأقل.",
    ),
    "Please select services from the list.": (
        "لطفاً خدمات را از فهرست انتخاب کنید.",
        "يرجى اختيار الخدمات من القائمة.",
    ),
    "Selected services must belong to the selected divisions.": (
        "خدمات انتخاب‌شده باید متعلق به بخش‌های انتخاب‌شده باشند.",
        "يجب أن تنتمي الخدمات المختارة إلى الأقسام المختارة.",
    ),
    "Please select at least one service for each selected division.": (
        "لطفاً برای هر بخش انتخاب‌شده حداقل یک خدمت انتخاب کنید.",
        "يرجى اختيار خدمة واحدة على الأقل لكل قسم مختار.",
    ),
    "Please select divisions from the list.": (
        "لطفاً بخش‌ها را از فهرست انتخاب کنید.",
        "يرجى اختيار الأقسام من القائمة.",
    ),
    "Please describe the requested quantity or scope.": (
        "لطفاً تعداد یا دامنه درخواستی را توضیح دهید.",
        "يرجى وصف الكمية أو النطاق المطلوب.",
    ),
    "Please enter your message.": (
        "لطفاً پیام خود را وارد کنید.",
        "يرجى إدخال رسالتك.",
    ),
    "Please agree to the Privacy Policy so we can contact you.": (
        "لطفاً سیاست حفظ حریم خصوصی را بپذیرید تا بتوانیم با شما تماس بگیریم.",
        "يرجى الموافقة على سياسة الخصوصية حتى نتمكن من التواصل معك.",
    ),
    "Select a valid choice. That choice is not one of the available choices.": (
        "یک گزینه معتبر انتخاب کنید.",
        "اختر خياراً صحيحاً.",
    ),
}

_ERROR_PREFIX_TEXT = {
    "Ensure this value has at most ": (
        "این مقدار حداکثر می‌تواند ",
        "يجب ألا تتجاوز هذه القيمة ",
    ),
}


def translate_error_message(message, lang=None):
    """Translate known form validation errors (Rev 1.5 R04)."""
    lang = (lang or "en").split("-")[0]
    if lang not in ("fa", "ar") or not message:
        return message
    index = 0 if lang == "fa" else 1
    if message in _FORM_ERROR_TEXT:
        return _FORM_ERROR_TEXT[message][index]
    return message


def localize_form_errors(form, lang=None):
    """Rewrite already-collected validation errors in the active language."""
    from django.core.exceptions import ValidationError

    lang = (lang or "en").split("-")[0]
    if lang not in ("fa", "ar"):
        return form
    for field_name in list(form.errors):
        error_list = form.errors[field_name]
        try:
            current = list(error_list)
        except Exception:
            continue
        updated = []
        changed = False
        for err in current:
            if isinstance(err, ValidationError):
                text = translate_error_message(err.message % err.params if err.params else err.message, lang)
                code = err.code
            else:
                text = translate_error_message(str(err), lang)
                code = "invalid"
            if text != (err.message if isinstance(err, ValidationError) else str(err)):
                changed = True
            updated.append(ValidationError(text, code=code))
        if changed:
            error_list.data = updated
    return form

# ────────────────────────────────────────────────────────────────────────
#  Legal pages (Privacy Policy / Terms)
#
#  The handoff says the final legal wording must be confirmed by the site
#  owner and forbids guessing contact details.  These drafts keep the pages
#  real, linked and editable in the CMS, and mark themselves as pending
#  approval until the owner publishes the verified wording.
# ────────────────────────────────────────────────────────────────────────
LEGAL = {
    "notice": t(
        "This page applies to information you submit through this website and is reviewed as our services develop.",
        "این صفحه درباره اطلاعاتی است که از طریق این وب‌سایت ارسال می‌کنید و هم‌زمان با توسعه خدمات بازبینی می‌شود.",
        "تنطبق هذه الصفحة على المعلومات التي ترسلها عبر هذا الموقع، وتُراجع مع تطور خدماتنا.",
    ),
    "privacy": {
        "title": t("Privacy Policy", "سیاست حفظ حریم خصوصی", "سياسة الخصوصية"),
        "meta_description": t(
            "How AM Business handles information submitted through the website inquiry forms.",
            "نحوه پردازش اطلاعات ارسالشده از طریق فرمهای درخواست وبسایت توسط ای ام بیزینس.",
            "كيف يتعامل إي إم بيزنس مع المعلومات المُرسلة عبر نماذج الاستفسار في الموقع.",
        ),
        "version": t("Privacy Policy version: v1.0", "نسخه سیاست حفظ حریم خصوصی: v1.0", "إصدار سياسة الخصوصية: v1.0"),
        "sections": [
            obj(
                heading=t("1. What We Collect", "۱. چه اطلاعاتی گردآوری میکنیم", "١. ما الذي نجمعه"),
                body=t(
                    "When you submit one of the three website forms (Discuss Your Project, Build Your Request, or "
                    "General Contact), we collect the information you enter: your name, company or organization, "
                    "role, email address, country code and phone / WhatsApp number, country or market, website or "
                    "social link, and the details of your request, selected services, scope and notes. We also "
                    "record the form type, submission time and a unique submission ID.",
                    "هنگام ارسال یکی از سه فرم وبسایت (گفتگوی پروژه، ساخت درخواست، یا تماس عمومی)، اطلاعاتی را که وارد "
                    "میکنید گردآوری میکنیم: نام، شرکت یا سازمان، سمت، ایمیل، کد کشور و شماره تلفن/واتساپ، کشور یا بازار، "
                    "وبسایت یا لینک اجتماعی، و جزئیات درخواست، خدمات انتخابی، دامنه و یادداشتها. نوع فرم، زمان ارسال "
                    "و یک شناسه یکتا نیز ثبت میشود.",
                    "عند إرسال أحد نماذج الموقع الثلاثة (مناقشة المشروع، إنشاء الطلب، أو التواصل العام)، نجمع المعلومات "
                    "التي تُدخلها: الاسم والشركة أو المؤسسة والمنصب والبريد الإلكتروني ورمز الدولة ورقم الهاتف أو واتساب "
                    "والدولة أو السوق والموقع أو رابط التواصل، وتفاصيل الطلب والخدمات المختارة والنطاق والملاحظات. "
                    "كما نسجّل نوع النموذج ووقت الإرسال ومعرّفاً فريداً للطلب.",
                ),
            ),
            obj(
                heading=t("2. Why We Collect It", "۲. چرا این اطلاعات را گردآوری میکنیم", "٢. لماذا نجمعها"),
                body=t(
                    "We use this information only to review your inquiry, contact you about it, understand the "
                    "requirement, and recommend or prepare the appropriate next step. By submitting a form you "
                    "agree to be contacted by AM Business regarding your inquiry. The consent record stores the "
                    "privacy version (v1.0) and this explicit purpose.",
                    "از این اطلاعات تنها برای بررسی درخواست، تماس با شما، درک نیاز و توصیه یا آمادهسازی قدم بعدی مناسب "
                    "استفاده میکنیم. با ارسال فرم موافقت میکنید که ای ام بیزینس درباره درخواستتان با شما تماس بگیرد. "
                    "در رکورد رضایت، نسخه سیاست حفظ حریم خصوصی (v1.0) و همین هدف صریح ثبت میشود.",
                    "نستخدم هذه المعلومات فقط لمراجعة استفسارك والتواصل معك بشأنه وفهم المتطلب والتوصية بالخطوة "
                    "التالية المناسبة أو إعدادها. بإرسال النموذج توافق على أن يتواصل معك إي إم بيزنس بخصوص "
                    "استفسارك. ويخزّن سجل الموافقة إصدار سياسة الخصوصية (v1.0) وهذا الغرض الصريح.",
                ),
            ),
            obj(
                heading=t("3. Spam Protection", "۳. محافظت در برابر هرزنامه", "٣. الحماية من الرسائل المزعجة"),
                body=t(
                    "Each form contains a hidden field that visitors do not see. Submissions that fill this field "
                    "are treated as automated and are not stored. This website does not request or collect "
                    "commercial rates, spending declarations or payment details.",
                    "هر فرم شامل یک فیلد پنهان است که بازدیدکنندگان آن را نمیبینند. درخواستهایی که این فیلد را پر کنند "
                    "خودکار تلقی شده و ذخیره نمیشوند. هیچگونه قیمت، بودجه یا اطلاعات پرداختی از طریق این وبسایت "
                    "درخواست یا گردآوری نمیشود.",
                    "يحتوي كل نموذج على حقل مخفي لا يراه الزائر. تُعامل الطلبات التي تملأ هذا الحقل على أنها "
                    "آلية ولا تُخزَّن. لا يُطلب أو يُجمع أي سعر أو ميزانية أو معلومات دفع عبر هذا الموقع.",
                ),
            ),
            obj(
                heading=t("4. Storage & Access", "۴. نگهداری و دسترسی", "٤. التخزين والوصول"),
                body=t(
                    "Your inquiry is held in our access-controlled inquiry record and is available only to "
                    "authorised AM Business staff who handle your request. We do not sell, publish or share "
                    "inquiry information with third parties for marketing purposes.",
                    "درخواست شما در سامانه درخواست‌های ما با دسترسی کنترل‌شده نگهداری می‌شود و تنها در اختیار "
                    "کارکنان مجاز ای ام بیزینس است که به درخواست شما رسیدگی می‌کنند. اطلاعات درخواست‌ها را "
                    "نمی‌فروشیم، منتشر نمی‌کنیم و برای بازاریابی در اختیار دیگران قرار نمی‌دهیم.",
                    "يُحفظ استفسارك في سجل الاستفسارات المقيّد الوصول لدينا، ولا يتاح إلا للموظفين المخولين في "
                    "إي إم بيزنس الذين يعالجون طلبك. لا نبيع معلومات الاستفسارات ولا ننشرها ولا نشاركها مع "
                    "أطراف ثالثة لأغراض تسويقية.",
                ),
            ),
            obj(
                heading=t("5. Retention & Your Choices", "۵. مدت نگهداری و حقوق شما", "٥. مدة الحفظ وخياراتك"),
                body=t(
                    "We keep inquiry records only as long as they are needed to handle the request and any "
                    "resulting business relationship, or as required by applicable obligations. You may ask us "
                    "to correct or delete your inquiry details by contacting us through the Contact page.",
                    "رکوردهای درخواست را تنها تا زمانی نگهداری میکنیم که برای رسیدگی به درخواست و هرگونه رابطه "
                    "کسبوکاری ناشی از آن، یا مطابق الزامات قانونی، لازم باشد. میتوانید از طریق صفحه تماس، "
                    "اصلاح یا حذف اطلاعات درخواستتان را بخواهید.",
                    "نحتفظ بسجلات الاستفسارات طالما كانت لازمة لمعالجة الطلب وأي علاقة أعمال تترتب عليه، "
                    "أو وفقاً للالتزامات المعمول بها. يمكنك طلب تصحيح بيانات استفسارك أو حذفها بالتواصل معنا "
                    "عبر صفحة الاتصال.",
                ),
            ),
            obj(
                heading=t("6. Contact", "۶. تماس", "٦. التواصل"),
                body=t(
                    "For any question about this policy, or to review, correct or delete the information you "
                    "sent us, write to us through the Contact page and our team will respond directly.",
                    "برای هر پرسش درباره این سیاست، یا برای مشاهده، اصلاح یا حذف اطلاعاتی که برای ما فرستاده‌اید، "
                    "از صفحه تماس برای ما بنویسید؛ تیم ما مستقیماً پاسخ می‌دهد.",
                    "لأي استفسار حول هذه السياسة، أو لمراجعة المعلومات التي أرسلتها إلينا أو تصحيحها أو حذفها، "
                    "راسلنا عبر صفحة الاتصال وسيجيبك فريقنا مباشرة.",
                ),
            ),
        ],
    },
    "terms": {
        "title": t("Terms of Use", "شرایط استفاده", "شروط الاستخدام"),
        "meta_description": t(
            "Terms governing the use of the AM Business website and the information submitted through it.",
            "شرایط حاکم بر استفاده از وبسایت ای ام بیزینس و اطلاعات ارسالشده از طریق آن.",
            "الشروط الحاكمة لاستخدام موقع إي إم بيزنس والمعلومات المُرسلة عبره.",
        ),
        "version": t("Terms version: v1.0", "نسخه شرایط استفاده: v1.0", "إصدار الشروط: v1.0"),
        "sections": [
            obj(
                heading=t("1. Website Information", "۱. اطلاعات وبسایت", "١. معلومات الموقع"),
                body=t(
                    "The content of this website describes the capabilities, divisions, business solutions and "
                    "engagement approach of AM Business. It is provided for general information and does not "
                    "constitute a contract, an offer, or a guarantee of any specific business result.",
                    "محتوای این وبسایت، قابلیتها، بخشها، راهکارهای کسبوکار و رویکرد همکاری ای ام بیزینس را توصیف "
                    "میکند و صرفاً جهت اطلاعرسانی عمومی است؛ قرارداد، پیشنهاد یا تضمین نتیجهای خاص محسوب نمیشود.",
                    "يصف محتوى هذا الموقع قدرات إي إم بيزنس وأقسامها وحلول الأعمال ونهج التعاون. وهو مُقدَّم "
                    "للإعلام العام ولا يُعد عقداً أو عرضاً أو ضماناً لأي نتيجة أعمال محددة.",
                ),
            ),
            obj(
                heading=t("2. No Published Commercial Rates", "۲. عدم انتشار قیمت", "٢. لا أسعار معلنة"),
                body=t(
                    "This website does not publish commercial rates, purchasable packages, cost calculators, or "
                    "fields asking visitors to declare a spending amount. Any commercial proposal is prepared "
                    "separately after discovery, diagnosis and scope definition, and only for qualified "
                    "business discussions.",
                    "هیچگونه قیمت، بازه قیمتی، بسته قابل خرید، فیلد بودجه یا ماشینحساب هزینهای در این وبسایت منتشر "
                    "نشده است. هرگونه پیشنهاد تجاری پس از کشف، تشخیص و تعیین دامنه، و تنها در گفتگوهای تجاری "
                    "واجد شرایط، بهصورت جداگانه تهیه میشود.",
                    "لا تُنشر على هذا الموقع أي أسعار أو نطاقات أسعار أو باقات للشراء أو حقول ميزانية أو "
                    "حاسبات تكلفة. ويُعد أي عرض تجاري بشكل منفصل بعد الاكتشاف والتشخيص وتحديد النطاق، "
                    "وفي مناقشات أعمال مؤهلة فقط.",
                ),
            ),
            obj(
                heading=t("3. Solutions Are Not Fixed Packages", "۳. راهکارها بسته ثابت نیستند", "٣. الحلول ليست باقات ثابتة"),
                body=t(
                    "Selecting a solution on this website does not automatically define the final engagement. "
                    "The capabilities listed for each solution are potential, not fixed inclusions or promised "
                    "outcomes. The actual scope is determined during discovery and diagnosis.",
                    "انتخاب یک راهکار در وبسایت بهمعنای تعیین نهایی دامنه همکاری نیست. قابلیتهای فهرستشده برای "
                    "هر راهکار، بالقوه هستند نه اقلام ثابت یا نتایج تضمینشده. دامنه واقعی در مرحله کشف و "
                    "تشخیص مشخص میشود.",
                    "اختيار حل على الموقع لا يحدد تلقائياً التعاقد النهائي. القدرات المذكورة لكل حل محتملة "
                    "وليست عناصر ثابتة أو نتائج موعودة، ويُحدد النطاق الفعلي خلال الاكتشاف والتشخيص.",
                ),
            ),
            obj(
                heading=t("4. Inquiries", "۴. درخواستها", "٤. الاستفسارات"),
                body=t(
                    "By submitting an inquiry you confirm that the information you provide is accurate and that "
                    "you agree to be contacted about it. Submission does not create a client relationship; "
                    "an engagement begins only when its scope and terms are agreed separately in writing.",
                    "با ارسال درخواست تأیید میکنید اطلاعات ارائهشده دقیق است و با تماس درباره آن موافقت دارید. "
                    "ارسال درخواست، رابطه کارفرمایی ایجاد نمیکند؛ همکاری تنها زمانی آغاز میشود که دامنه و "
                    "شرایط آن بهصورت جداگانه و مکتوب توافق شود.",
                    "بإرسال استفسار تؤكد صحة المعلومات المقدمة وموافقتك على التواصل بشأنها. ولا ينشئ "
                    "الإرسال علاقة عميل؛ بل يبدأ التعاقد فقط عند الاتفاق المنفصل والمكتوب على النطاق والشروط.",
                ),
            ),
            obj(
                heading=t("5. Work & Confidentiality", "۵. نمونهکارها و محرمانگی", "٥. الأعمال والسرية"),
                body=t(
                    "Selected work is shown only where genuine, approved project material exists. Some client "
                    "engagements are not published because of confidentiality and commercial sensitivity. "
                    "No client, product or result is presented without permission, and no fabricated metrics "
                    "or case studies are published.",
                    "نمونهکارها تنها در صورتی نمایش داده میشوند که مواد واقعی و تأییدشده پروژه وجود داشته باشد. "
                    "برخی همکاریها بهدلیل محرمانگی و حساسیت تجاری منتشر نمیشوند. هیچ مشتری، محصول یا نتیجهای "
                    "بدون اجازه معرفی نمیشود و هیچ آمار یا مطالعه موردی ساختگی منتشر نخواهد شد.",
                    "تُعرض الأعمال المختارة فقط عند توفر مواد مشاريع حقيقية ومعتمدة. ولا تُنشر بعض التعاقدات "
                    "لأسباب تتعلق بالسرية والحساسية التجارية. لا يُعرض أي عميل أو منتج أو نتيجة دون إذن، "
                    "ولا تُنشر أي أرقام أو دراسات حالة مُختلقة.",
                ),
            ),
            obj(
                heading=t("6. Intellectual Property", "۶. مالکیت فکری", "٦. الملكية الفكرية"),
                body=t(
                    "The AM Business name, logo, visual identity and the content of this website belong to "
                    "AM Business and may not be reproduced, adapted or used commercially without written "
                    "permission. Third-party names and marks that appear here remain the property of their "
                    "respective owners.",
                    "نام، لوگو، هویت بصری و محتوای این وب‌سایت متعلق به ای ام بیزینس است و بدون اجازه کتبی "
                    "قابل تکثیر، اقتباس یا استفاده تجاری نیست. نام‌ها و نشان‌های دیگر که در اینجا دیده می‌شوند "
                    "متعلق به صاحبان خود هستند.",
                    "يعود اسم إي إم بيزنس وشعارها وهويتها البصرية ومحتوى هذا الموقع إلى إي إم بيزنس، ولا يجوز "
                    "نسخها أو اقتباسها أو استخدامها تجارياً دون إذن كتابي. وتبقى الأسماء والعلامات الأخرى "
                    "الظاهرة هنا ملكاً لأصحابها.",
                ),
            ),
            obj(
                heading=t("7. Changes", "۷. تغییرات", "٧. التغييرات"),
                body=t(
                    "AM Business may update these terms as the website and its services develop. The version "
                    "shown above applies to the page you are viewing. For any question, please use the "
                    "Contact page.",
                    "ای ام بیزینس ممکن است این شرایط را همزمان با توسعه وبسایت و خدمات بهروزرسانی کند. نسخه "
                    "درجشده در بالا مربوط به صفحهای است که مشاهده میکنید. برای هر پرسش، لطفاً از صفحه تماس "
                    "استفاده کنید.",
                    "قد يُحدّث إي إم بيزنس هذه الشروط مع تطور الموقع وخدماته. وينطبق الإصدار الموضح أعلاه "
                    "على الصفحة التي تشاهدها. لأي استفسار، يُرجى استخدام صفحة الاتصال.",
                ),
            ),
        ],
    },
}

COPY = {
    "common": COMMON,
    "home": HOME,
    "home_cta": HOME_CTA,
    "about": ABOUT,
    "services": SERVICES,
    "solutions": SOLUTIONS,
    "work": WORK,
    "contact": CONTACT,
    "connect": CONNECT,
    "connect_lang": CONNECT_LANGS,
    "form": FORM_LABELS,
    "form_help": FORM_HELP,
    "choice": CHOICE_LABELS,
    "legal": LEGAL,
}


def resolve(node, lang):
    """Recursively turn a copy node into values for ``lang``."""
    if isinstance(node, dict):
        if "en" in node and any(k in node for k in ("fa", "ar")):
            lang = (lang or DEFAULT_LANGUAGE).split("-")[0]
            if lang not in SUPPORTED_LANGUAGES:
                lang = DEFAULT_LANGUAGE
            return node.get(lang) or node.get("en") or ""
        return {key: resolve(value, lang) for key, value in node.items()}
    if isinstance(node, (list, tuple)):
        return [resolve(value, lang) for value in node]
    return node


def get_copy(path, lang=None, default=""):
    """Look up a dotted path, e.g. ``about.hero.title``.

    Numeric path segments index into lists, so
    ``solutions.solutions.0.tagline`` and
    ``about.industries_items.2.name`` work as expected.
    """
    node = COPY
    for part in (path or "").split("."):
        if isinstance(node, (list, tuple)):
            try:
                node = node[int(part)]
            except (ValueError, IndexError, TypeError):
                return default
        elif isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return default
    value = resolve(node, lang)
    return value if value not in (None, "") else default


def label(key, lang=None):
    """Localised form label."""
    return get_copy(f"form.{key}", lang, key)


def choice_label(key, lang=None):
    """Localised choice label, falling back to the original English label."""
    return get_copy(f"choice.{key}", lang, "")


def localize_form(form, lang):
    """Rewrite a form's labels, help texts and choice labels in ``lang``.

    Field values are left untouched — only display strings change, so
    validation and stored data remain stable across languages.
    """
    for name, field in form.fields.items():
        local_label = get_copy(f"form.{name}", lang, "")
        if local_label:
            field.label = local_label
        help_text = get_copy(f"form_help.{name}", lang, "")
        if help_text:
            field.help_text = help_text
        if getattr(field, "choices", None):
            def _localize(choices):
                out = []
                for value, text in choices:
                    # Django supports optgroups: (group label, [(value, label), …])
                    if isinstance(text, (list, tuple)):
                        group_label = get_copy(f"choice.division_{value}", lang, "") or get_copy(f"choice.{value}", lang, "") or value
                        out.append((group_label, _localize(text)))
                    else:
                        prefix = getattr(field, "choice_prefix", "")
                        label_text = (get_copy(f"choice.{prefix}{value}", lang, "")
                                      or get_copy(f"choice.{value}", lang, "")
                                      or text)
                        out.append((value, label_text))
                return out

            new_choices = _localize(field.choices)
            field.choices = new_choices
            widget = getattr(field, "widget", None)
            if widget is not None and getattr(widget, "choices", None) is not None:
                widget.choices = new_choices
    return form
