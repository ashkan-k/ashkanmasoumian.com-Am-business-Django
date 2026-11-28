"""Choice labels and helper copy flagged in the review (page 5)."""
import sys

# 5.5 — the option was shortened; the guide's wording is the full sentence.
PATH = "core/forms.py"
SRC = open(PATH, encoding="utf-8", newline="").read().replace("\r\n", "\n")
OLD = '    ("not_sure", "Not Sure"),\n'
NEW = '    ("not_sure", "Not Sure \u2013 Please Recommend"),\n'
assert SRC.count(OLD) == 1, "not_sure option not found"
SRC = SRC.replace(OLD, NEW)
open(PATH, "w", encoding="utf-8", newline="\r\n").write(SRC)
print("OK forms.py")

# 5.2 — the scope examples for videography and graphic design were missing;
# 3.4 — the privacy page promised contact details "after approval".
PATH = "core/content.py"
SRC = open(PATH, encoding="utf-8", newline="").read().replace("\r\n", "\n")
EDITS = [
    (
        '    "build_scope_hint": t("Reels: 1 / 3 / 5 / 8 / Custom · Photography: 1 Hour / 2 Hours / Half Day / Full Day / Custom · Website: Landing Page / Up to 5 Pages / Up to 10 Pages / E-commerce / Custom",\n',
        '    "build_scope_hint": t("Reels: 1 / 3 / 5 / 8 / Custom · Photography: 1 Hour / 2 Hours / Half Day / Full Day / Custom · Videography: 1 Hour / 2 Hours / Half Day / Full Day / Custom · Graphic Design: 1 / 5 / 10 / 20 / Custom · Website: Landing Page / Up to 5 Pages / Up to 10 Pages / E-commerce / Custom",\n',
    ),
    (
        '                           "ریلز: ۱ / ۳ / ۵ / ۸ / سفارشی · عکاسی: ۱ ساعت / ۲ ساعت / نیم\u200cروز / تمام\u200cروز / سفارشی · وب\u200cسایت: صفحه فرود / تا ۵ صفحه / تا ۱۰ صفحه / فروشگاهی / سفارشی",\n',
        '                           "ریلز: ۱ / ۳ / ۵ / ۸ / سفارشی · عکاسی: ۱ ساعت / ۲ ساعت / نیم\u200cروز / تمام\u200cروز / سفارشی · فیلم\u200cبرداری: ۱ ساعت / ۲ ساعت / نیم\u200cروز / تمام\u200cروز / سفارشی · طراحی گرافیک: ۱ / ۵ / ۱۰ / ۲۰ / سفارشی · وب\u200cسایت: صفحه فرود / تا ۵ صفحه / تا ۱۰ صفحه / فروشگاهی / سفارشی",\n',
    ),
    (
        '                           "الريلز: ١ / ٣ / ٥ / ٨ / مخصص · التصوير: ساعة / ساعتان / نصف يوم / يوم كامل / مخصص · الموقع: صفحة هبوط / حتى ٥ صفحات / حتى ١٠ صفحات / متجر إلكتروني / مخصص"),\n',
        '                           "الريلز: ١ / ٣ / ٥ / ٨ / مخصص · التصوير: ساعة / ساعتان / نصف يوم / يوم كامل / مخصص · إنتاج الفيديو: ساعة / ساعتان / نصف يوم / يوم كامل / مخصص · التصميم الجرافيكي: ١ / ٥ / ١٠ / ٢٠ / مخصص · الموقع: صفحة هبوط / حتى ٥ صفحات / حتى ١٠ صفحات / متجر إلكتروني / مخصص"),\n',
    ),
    (
        '                    "For any question about this policy or about your information, please use the Contact page. "\n'
        '                    "The verified company email and phone / WhatsApp details are published there once confirmed "\n'
        '                    "by AM Business.",\n',
        '                    "For any question about this policy or about your information, please use the Contact page. "\n'
        '                    "The company email and phone / WhatsApp details shown on that page are the correct channels "\n'
        '                    "for privacy requests.",\n',
    ),
    (
        '                    "برای هر پرسش درباره این سیاست یا اطلاعاتتان، لطفاً از صفحه تماس استفاده کنید. ایمیل و شماره "\n'
        '                    "تلفن/واتساپ تأییدشده شرکت پس از تأیید ای ام بیزینس در همان صفحه منتشر می\u200cشود.",\n',
        '                    "برای هر پرسش درباره این سیاست یا اطلاعاتتان، لطفاً از صفحه تماس استفاده کنید. ایمیل و شماره "\n'
        '                    "تلفن/واتساپ نمایش\u200cداده\u200cشده در همان صفحه، مسیر درست درخواست\u200cهای مربوط به حریم خصوصی است.",\n',
    ),
    (
        '                    "لأي استفسار حول هذه السياسة أو حول بياناتك، يُرجى استخدام صفحة الاتصال. وتُنشر بيانات "\n'
        '                    "البريد والهاتف أو واتساب المعتمدة للشركة هناك بعد اعتمادها من إي إم بيزنس.",\n',
        '                    "لأي استفسار حول هذه السياسة أو حول بياناتك، يُرجى استخدام صفحة الاتصال. وبيانات "\n'
        '                    "البريد والهاتف أو واتساب الظاهرة في تلك الصفحة هي القنوات الصحيحة لطلبات الخصوصية.",\n',
    ),
]
for old, new in EDITS:
    n = SRC.count(old)
    if n != 1:
        print(f"FAIL content.py: {n} matches for -> {old[:80]!r}")
        sys.exit(1)
    SRC = SRC.replace(old, new)
open(PATH, "w", encoding="utf-8", newline="\r\n").write(SRC)
print("OK content.py")
