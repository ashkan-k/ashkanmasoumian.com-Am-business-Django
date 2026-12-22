# تحویل اصلاحات کارفرما — فهرست کامل

**مرجع:** `AM_Business_Website_Review_Agentica_FA.pdf` (۲۷ آبان ۱۴۰۵)
**وضعیت:** ۱۹ مورد گزارش اصلاح و تست شد · پنل داینامیک تکمیل شد · روی دامنه زنده مستقر شد
**تست:** ۵۱ بررسی خودکار محلی + ۱۴ بررسی روی دامنه زنده — **همه سبز**

📌 **خلاصه یک‌صفحه‌ای کل کار:** [FINAL-REPORT.md](<FINAL-REPORT.md>)
🌐 **نسخه زنده:** <https://am-business-demo.ashkanmasoumian.com>

---

## نقشه تحویل

هر تسک یک پوشه دارد با سه چیز: ویدیو ضبط صفحه، گزارش تحویل، و چک‌لیست تست دستی با لینک مستقیم صفحه‌ها.

| تسک | موضوع | صفحه PDF | ویدیو | گزارش | تست دستی |
|---|---|---|---|---|---|
| **T1** | اصلاحات فوری: منو، لینک خدمات، عربی، یادداشت داخلی | ۳ | [mp4](<T1-urgent-fixes/T1-urgent-fixes.mp4>) | [delivery.md](<T1-urgent-fixes/delivery.md>) | [visual-qa.md](<T1-urgent-fixes/visual-qa.md>) |
| **T2** | هماهنگی با پروفایل شرکت | ۴ | [mp4](<T2-profile-alignment/T2-profile-alignment.mp4>) | [delivery.md](<T2-profile-alignment/delivery.md>) | [visual-qa.md](<T2-profile-alignment/visual-qa.md>) |
| **T3** | فرم‌ها و ریزکاری‌ها (۱۰ مورد) | ۵ | [mp4](<T3-forms-and-details/T3-forms-and-details.mp4>) | [delivery.md](<T3-forms-and-details/delivery.md>) | [visual-qa.md](<T3-forms-and-details/visual-qa.md>) |
| **T4** | ترجمه‌های فارسی و عربی | ۶ | [mp4](<T4-translations/T4-translations.mp4>) | [delivery.md](<T4-translations/delivery.md>) | [visual-qa.md](<T4-translations/visual-qa.md>) |
| **T5** | شبیه‌سازی سناریوهای واقعی | — | [mp4](<T5-scenario-simulation/T5-scenario-simulation.mp4>) | [delivery.md](<T5-scenario-simulation/delivery.md>) | [visual-qa.md](<T5-scenario-simulation/visual-qa.md>) |
| **T6** | پنل داینامیک: سئو، متن حقوقی، ایمیل، پیام موفقیت | ۷ | [mp4](<T6-admin-coverage/T6-admin-coverage.mp4>) | [delivery.md](<T6-admin-coverage/delivery.md>) | [visual-qa.md](<T6-admin-coverage/visual-qa.md>) |
| **T7** | استقرار روی سرور | — | [mp4](<T7-deployment/T7-deployment.mp4>) | [delivery.md](<T7-deployment/delivery.md>) | [visual-qa.md](<T7-deployment/visual-qa.md>) |

خروجی ماشینی تست‌ها: [review-check.json](<reports/review-check.json>) · [admin-coverage.json](<reports/admin-coverage.json>) · [site-crawl.json](<reports/site-crawl.json>)

---

## وضعیت تک‌تک موارد گزارش

### صفحه ۳ — ایرادهای فوری

| مورد | موضوع | وضعیت |
|---|---|---|
| 03-01 | منوی تکراری و بی‌ترتیب | ✅ شش آیتم، ترتیب تأییدشده، بدون تکرار |
| 03-02 | لینک اشتباه زیرمنوی خدمات | ✅ هر چهار مورد به بخش خودش |
| 03-03 | نسخه عربی آماده نیست | ✅ منو و متن‌ها ترجمه شد |
| 03-04 | یادداشت‌های داخلی روی سایت | ✅ حذف و بازنویسی برای مخاطب |

### صفحه ۴ — هماهنگی با پروفایل

| مورد | موضوع | وضعیت |
|---|---|---|
| 04-01 | نام مدیرعامل نیامده | ✅ نام + معرفی + حوزه‌ها (عکس آماده آپلود) |
| 04-02 | بخش نمونه‌کار حذف شده | ✅ برگشت با لینک View Work |
| 04-03 | یک کلمه کم در تیتر | ✅ «… Transformation Company» |
| 04-04 | آدرس ناهماهنگ | ✅ یکسان در هر سه منبع |
| 04-05 | خط کپی‌رایت | ✅ `© 2026 AM Business. All rights reserved.` |

### صفحه ۵ — فرم‌ها و ریزکاری‌ها

| مورد | موضوع | وضعیت |
|---|---|---|
| 05-01 | نام ناقص بخش در گام ۲ | ✅ AM Marketing & Growth |
| 05-02 | نبود مثال مقدار فیلم/گرافیک | ✅ اضافه شد |
| 05-03 | تکرار متن زیر منوی کشویی | ✅ حذف |
| 05-04 | شرکت و کشور اجباری | ✅ فقط نام، ایمیل، پیام |
| 05-05 | گزینه «مطمئن نیستم» کوتاه | ✅ Not Sure – Please Recommend |
| 05-06 | شماره ۰۳ تا ۰۶ | ✅ ۰۱ تا ۰۴ |
| 05-07 | تیتر تکراری | ✅ همه eyebrow ها متمایز |
| 05-08 | لینک اجتماعی تکراری | ✅ هر کدام یک بار |
| 05-09 | قسمت تیره خالی در موبایل | ✅ هیرو + کادر خالی اصلاح شد |
| 05-10 | فاصله در لینک تماس | ✅ `tel:+96894749749` |

### صفحه ۶ — ترجمه‌ها

| مورد | وضعیت |
|---|---|
| شش عبارت عربی | ✅ اصلاح در داده و نمایش |
| چهار عبارت فارسی | ✅ اصلاح |
| آدرس فوتر عربی | ✅ ترجمه شد |

### صفحه ۷ — کارهای باقی‌مانده (حالا در پنل)

| مورد | وضعیت |
|---|---|
| عکس‌ها | ✅ قابل آپلود از پنل |
| عکس مدیرعامل | ✅ فیلد آماده است |
| صفحه کارها | ✅ افزودن از پنل |
| حریم خصوصی/قوانین | 🆕 ۱۳ بند قابل ویرایش |
| سئو (عنوان و توضیح هر صفحه) | 🆕 صفحه «Page SEO» |
| متن جایگزین تصاویر | ✅ در فرم هر تصویر |
| تست فرم‌ها: ایمیل، پیام موفقیت، هرزنامه | 🆕 ایمیل و پیام از پنل؛ honeypot فعال |

---

## ایرادهای اضافه که در تست پیدا و اصلاح شد

1. **شناسه تکراری فیلدها در سه فرم یک صفحه** — برچسب فرم دوم، فیلد فرم اول را فوکوس می‌کرد.
2. **دو فلش در لینک‌های متنی** (`Explore → →`).
3. **پس‌زمینه سفید منوی کشویی** روی نوار تیره.
4. **ترتیب مایگریشن روی سرور** — تعمیر داده قبل از ستون‌های جدید اجرا می‌شد.
5. **برچسب‌های منوی سرور** (`Portfolio` / `Contact Us`) — حالا به متن تأییدشده برمی‌گردد.

---

## اجرا و تست

```powershell
cd "ashkanmasoumian.com-Am-business Project-V2\ashkanmasoumian.com-Am-business-Django"

python _dev_manage.py migrate            # شامل تعمیر داده و ساخت صفحات حقوقی
python _dev_manage.py runserver 127.0.0.1:8011

python tests/client_review_check.py      # ۳۱ بررسی: اصلاحات گزارش
python tests/admin_coverage_check.py     # ۱۰ بررسی: قابل ویرایش بودن
python tests/site_crawl_check.py         # ۱۰ بررسی: سلامت کل سایت
```

---

## یادداشت‌های فنی

- تعمیر داده **idempotent** است؛ اجرای دوباره چیزی را تغییر نمی‌دهد.
- ردیف‌های منویی که تعمیر حذف می‌کند در `_work/backups/navigation-*.json` آرشیو می‌شوند.
- `repair_review_findings --keep-labels` برچسب‌هایی که دستی عوض کرده‌اید را نگه می‌دارد.
- اسکرین‌شات‌های همه صفحات (دسکتاپ و موبایل، سه زبان) در `screens/` است.
