"""content.py: form labels, legal tone, scope examples (regex, ZWNJ-safe)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

C = "core/content.py"

# §05-02 — the guide's quantity examples for video and graphic design.
sub(
    C,
    r'    "build_scope_hint": t\(.*?\),\r?\n',
    '''    "build_scope_hint": t("Reels: 1 / 3 / 5 / 8 / Custom · Video: 1 Hour / 2 Hours / Half Day / Full Day / Custom · Photography: 1 Hour / 2 Hours / Half Day / Full Day / Custom · Graphic Design: 1 / 5 / 10 / 20 / Custom · Website: Landing Page / Up to 5 Pages / Up to 10 Pages / E-commerce / Custom",
                           "ریلز: ۱ / ۳ / ۵ / ۸ / سفارشی · فیلم: ۱ ساعت / ۲ ساعت / نیم‌روز / تمام‌روز / سفارشی · عکاسی: ۱ ساعت / ۲ ساعت / نیم‌روز / تمام‌روز / سفارشی · طراحی گرافیک: ۱ / ۵ / ۱۰ / ۲۰ / سفارشی · وب‌سایت: صفحه فرود / تا ۵ صفحه / تا ۱۰ صفحه / فروشگاهی / سفارشی",
                           "الريلز: ١ / ٣ / ٥ / ٨ / مخصص · الفيديو: ساعة / ساعتان / نصف يوم / يوم كامل / مخصص · التصوير: ساعة / ساعتان / نصف يوم / يوم كامل / مخصص · التصميم الجرافيكي: ١ / ٥ / ١٠ / ٢٠ / مخصص · الموقع: صفحة هبوط / حتى ٥ صفحات / حتى ١٠ صفحات / متجر إلكتروني / مخصص"),
''',
)

# §05-04 — the asterisk leaves the label; the template draws it from `required`.
for key, en, fa, ar in [
    ("name", "Full Name", "نام کامل", "الاسم الكامل"),
    ("company", "Company / Organization", "شرکت / سازمان", "الشركة / المؤسسة"),
    ("email", "Email", "ایمیل", "البريد الإلكتروني"),
    ("phone", "Phone / WhatsApp", "تلفن / واتساپ", "الهاتف / واتساب"),
    ("country", "Country / Market", "کشور / بازار", "الدولة / السوق"),
    ("goal", "What are you trying to achieve or solve?", "می‌خواهید به چه چیزی برسید یا چه چیزی را حل کنید؟", "ما الذي تحاول تحقيقه أو حلّه؟"),
    ("divisions", "Divisions", "بخش‌ها", "الأقسام"),
    ("services", "Services", "خدمات", "الخدمات"),
    ("message", "Message", "پیام", "الرسالة"),
]:
    sub(
        C,
        r'    "%s": t\("[^\n]*?\),\r?\n' % key,
        '    "%s": t("%s", "%s", "%s"),\n' % (key, en, fa, ar),
    )

# §05-05 — one spelling of the "not sure" option everywhere.
sub(C, r'    "not_sure": t\("[^\n]*?\),\r?\n',
    '    "not_sure": t("Not Sure – Please Recommend", "مطمئن نیستم – پیشنهاد بدهید", "غير متأكد – يرجى التوصية"),\n')

# §03-04 — the legal pages no longer show a note addressed to the designer.
sub(C, r'    "draft_notice": t\(\r?\n.*?\r?\n    \),\r?\n',
    '''    "notice": t(
        "This page applies to information you submit through this website and is reviewed as our services develop.",
        "این صفحه درباره اطلاعاتی است که از طریق این وب‌سایت ارسال می‌کنید و هم‌زمان با توسعه خدمات بازبینی می‌شود.",
        "تنطبق هذه الصفحة على المعلومات التي ترسلها عبر هذا الموقع، وتُراجع مع تطور خدماتنا.",
    ),
''')

# Privacy §4 — describe the visitor's data, not the internal workflow.
sub(
    C,
    r'                body=t\(\r?\n                    "Inquiries are stored in a retrievable, access-controlled inbox.*?\r?\n                \),\r?\n',
    '''                body=t(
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
''')

# Privacy §6 — “published once confirmed by AM Business” was an internal note.
sub(
    C,
    r'                body=t\(\r?\n                    "For any question about this policy or about your information.*?\r?\n                \),\r?\n',
    '''                body=t(
                    "For any question about this policy, or to review, correct or delete the information you "
                    "sent us, write to us through the Contact page and our team will respond directly.",
                    "برای هر پرسش درباره این سیاست، یا برای مشاهده، اصلاح یا حذف اطلاعاتی که برای ما فرستاده‌اید، "
                    "از صفحه تماس برای ما بنویسید؛ تیم ما مستقیماً پاسخ می‌دهد.",
                    "لأي استفسار حول هذه السياسة، أو لمراجعة المعلومات التي أرسلتها إلينا أو تصحيحها أو حذفها، "
                    "راسلنا عبر صفحة الاتصال وسيجيبك فريقنا مباشرة.",
                ),
''')

# Terms §6 — was written as an instruction to the design team.
sub(
    C,
    r'                body=t\(\r?\n                    "The AM Business name, logo, visual identity and website content.*?\r?\n                \),\r?\n',
    '''                body=t(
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
''')
