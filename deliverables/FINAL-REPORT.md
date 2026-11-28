# گزارش نهایی — اصلاحات، پنل داینامیک، تست کامل و استقرار

**تاریخ:** ۷ آذر ۱۴۰۵ (28 Nov 2026)
**دامنه زنده:** <https://am-business-demo.ashkanmasoumian.com>
**مرجع اصلاحات:** `AM_Business_Website_Review_Agentica_FA.pdf`

---

## ۱) سه سؤالی که پرسیدید

| سؤال | پاسخ کوتاه |
|---|---|
| «موارد سمت کارفرما در پنل قابل تنظیم هستن؟» | بیشترشان **بودند**؛ چهار مورد **نبودند** و اضافه شدند: متن حقوقی، سئوی هر صفحه، ایمیل دریافت درخواست‌ها، پیام موفقیت. به‌علاوه sitemap و robots ساخته شد. |
| «کامل تست زدی؟» | نه فقط همان ۳۱ بررسی؛ سه لایه تست جداگانه ساختم و **۵۱ بررسی خودکار** روی نسخه محلی + **۱۴ بررسی روی دامنه زنده** اجرا شد. |
| «استقرار» | روی `am-business-demo.ashkanmasoumian.com` با پشتیبان‌گیری کامل، مهاجرت دیتابیس و تست بازارسال انجام شد. |

---

## ۲) پوشش پنل — هر مورد چک‌لیست کجاست؟

| مورد از چک‌لیست صفحه ۷ | صفحه پنل | وضعیت |
|---|---|---|
| عکس پس‌زمینه هیرو | `/admin-panel/hero/` | ✅ از قبل بود |
| تیتر و زیرتیتر هیرو | `/admin-panel/hero/` | ✅ از قبل بود |
| عکس و متن جایگزین کاشی صنایع | `/admin-panel/content/industries/` | ✅ از قبل بود |
| عکس و عنوان نمونه‌کار | `/admin-panel/content/work/` | ✅ از قبل بود |
| عکس، نام و معرفی مدیرعامل | `/admin-panel/content/leadership/` | ✅ در تسک ۲ ساخته شد |
| منو | `/admin-panel/navigation/` | ✅ از قبل بود |
| آدرس، کپی‌رایت، تلفن، شبکه‌ها | `/admin-panel/settings/` | ✅ در تسک ۲ تکمیل شد |
| **متن حریم خصوصی و قوانین** | `/admin-panel/content/legal/` | 🆕 **اضافه شد** (۱۳ بند آماده) |
| **عنوان و توضیح سئوی هر صفحه** | `/admin-panel/seo/` | 🆕 **اضافه شد** (۸ صفحه × ۳ زبان) |
| **ایمیل دریافت درخواست‌ها** | `/admin-panel/settings/` | 🆕 **اضافه شد** |
| **پیام موفقیت فرم** | `/admin-panel/settings/` | 🆕 **اضافه شد** |
| **sitemap.xml / robots.txt** | خودکار | 🆕 **اضافه شد** |
| صفحات دلخواه (CMS) | `/admin-panel/pages/` | ✅ از قبل بود |
| صندوق درخواست‌ها | `/admin-panel/inquiries/` | ✅ از قبل بود |

مستندات گام‌به‌گام: [T6-admin-coverage/delivery.md](<T6-admin-coverage/delivery.md>) · ویدیو: [T6-admin-coverage.mp4](<T6-admin-coverage/T6-admin-coverage.mp4>)

---

## ۳) تست — سه لایه، ۶۵ بررسی

| لایه | فایل | تعداد | نتیجه |
|---|---|---|---|
| اصلاحات گزارش کارفرما | `tests/client_review_check.py` | ۳۱ | **۳۱/۳۱** |
| پوشش پنل (قابل ویرایش بودن) | `tests/admin_coverage_check.py` | ۱۰ | **۱۰/۱۰** |
| خزش کامل سایت | `tests/site_crawl_check.py` | ۱۰ | **۱۰/۱۰** |
| دامنه زنده بعد از استقرار | `_work/deploy/verify_public.py` | ۱۴ | **۱۴/۱۴** |

خروجی‌های ماشینی: [review-check.json](<reports/review-check.json>) · [admin-coverage.json](<reports/admin-coverage.json>) · [site-crawl.json](<reports/site-crawl.json>)

### لایه ۳ (خزش کامل) چه چیزی را می‌سنجد؟

| مورد | پوشش |
|---|---|
| C-01 | ۲۴ پاسخ صفحه (۸ صفحه × ۳ زبان) بدون خطای قالب |
| C-02 | title، description، canonical و hreflang روی هر ۲۴ صفحه |
| C-03 | دقیقاً یک `<h1>` در هر صفحه |
| C-04 | متن جایگزین برای همه تصاویر |
| C-05 | ۱۱ مقصد داخلی لینک، همه سالم |
| C-06 | robots.txt + sitemap.xml با ۸ آدرس |
| C-07 | چهار endpoint API |
| C-08 | ۴۰۴ برای صفحه ناموجود و بسته بودن پنل |
| C-09 | نبود ۱۰ الگوی باقی‌مانده (`ddddddd`، `بيت`، `سراسخ`، `Murtafaat` …) |
| C-10 | فایل‌های استاتیک موجود |

---

## ۴) پنج ایرادی که خود تست‌ها پیدا کردند

| # | ایراد | چطور پیدا شد | اصلاح |
|---|---|---|---|
| ۱ | شناسه تکراری فیلدها در سه فرم یک صفحه | تست سناریوی فرم تماس | prefix جدا برای هر فرم (`project-` / `build-` / `general-`) |
| ۲ | دو فلش در لینک‌های متنی (`Explore → →`) | بازبینی فریم ویدیو | فلش دستی از قالب حذف شد |
| ۳ | پس‌زمینه سفید منوی کشویی | بازبینی ویدیو | قاعده اختصاصی در `theme.css` |
| ۴ | **ترتیب مایگریشن روی سرور** | استقرار واقعی | تعمیر داده به مایگریشن ۰۰۲۱ منتقل شد |
| ۵ | **برچسب‌های منوی سرور (Portfolio / Contact Us)** | تست دامنه زنده | تعمیر، برچسب مقصدهای استاندارد را به متن تأییدشده برمی‌گرداند |

مورد ۴ و ۵ فقط روی دیتابیس واقعی سرور پیدا شدند — یعنی همان چیزی که تست محلی نمی‌توانست نشان دهد. به همین دلیل تست دامنه زنده را هم نوشتم.

---

## ۵) استقرار

| مورد | مقدار |
|---|---|
| مسیر | `/var/www/am-business-demo` |
| سرویس | `am-business-demo.service` (systemd) |
| وب‌سرور | Apache → `127.0.0.1:8010` |
| مایگریشن‌ها | ۰۰۱۷ تا ۰۰۲۱ اعمال شد |
| تعمیر داده | اجرا شد (و اجرای دوباره چیزی تغییر نمی‌دهد) |
| استاتیک | ۵۱ فایل کپی شد |
| پشتیبان | `/var/www/backups/am-code-20261128-111624.tar.gz` + DB + settings |

جزئیات و دستور برگشت: [T7-deployment/delivery.md](<T7-deployment/delivery.md>) · ویدیو: [T7-deployment.mp4](<T7-deployment/T7-deployment.mp4>)

---

## ۶) دسته‌بندی همه خروجی‌ها

| تسک | موضوع | ویدیو | گزارش | تست دستی |
|---|---|---|---|---|
| T1 | اصلاحات فوری | [mp4](<T1-urgent-fixes/T1-urgent-fixes.mp4>) | [md](<T1-urgent-fixes/delivery.md>) | [md](<T1-urgent-fixes/visual-qa.md>) |
| T2 | پروفایل شرکت | [mp4](<T2-profile-alignment/T2-profile-alignment.mp4>) | [md](<T2-profile-alignment/delivery.md>) | [md](<T2-profile-alignment/visual-qa.md>) |
| T3 | فرم‌ها و ریزکاری‌ها | [mp4](<T3-forms-and-details/T3-forms-and-details.mp4>) | [md](<T3-forms-and-details/delivery.md>) | [md](<T3-forms-and-details/visual-qa.md>) |
| T4 | ترجمه‌ها | [mp4](<T4-translations/T4-translations.mp4>) | [md](<T4-translations/delivery.md>) | [md](<T4-translations/visual-qa.md>) |
| T5 | شبیه‌سازی سناریوها | [mp4](<T5-scenario-simulation/T5-scenario-simulation.mp4>) | [md](<T5-scenario-simulation/delivery.md>) | [md](<T5-scenario-simulation/visual-qa.md>) |
| T6 | پنل داینامیک | [mp4](<T6-admin-coverage/T6-admin-coverage.mp4>) | [md](<T6-admin-coverage/delivery.md>) | [md](<T6-admin-coverage/visual-qa.md>) |
| T7 | استقرار | [mp4](<T7-deployment/T7-deployment.mp4>) | [md](<T7-deployment/delivery.md>) | [md](<T7-deployment/visual-qa.md>) |

---

## ۷) آنچه هنوز سمت کارفرماست (و حالا پنل دارد)

| مورد | اقدام |
|---|---|
| عنوان و توضیح سئوی هشت صفحه | پنل → Page SEO (الان خالی است و از متن پیش‌فرض استفاده می‌شود) |
| تأیید نهایی متن حقوقی | پنل → Legal Pages (۱۳ بند آماده ویرایش) |
| ایمیل واقعی + SMTP | پنل → Site Settings، و تنظیم SMTP روی هاست |
| عکس‌های واقعی (هیرو، صنایع، نمونه‌کار، پرتره مدیرعامل) | پنل → Hero / Industries / Selected Work / Leadership |
| پروژه‌های تأییدشده | پنل → Selected Work |
| بازخوانی نسخه عربی توسط عرب‌زبان | انسانی |

## ۸) توصیه فنی برای سایت نهایی (خارج از محدوده این تحویل)

| مورد | چرا |
|---|---|
| `DEBUG=False` + `gunicorn` | سرور فعلاً با `runserver` اجرا می‌شود؛ برای ترافیک واقعی مناسب نیست |
| `SECRET_KEY` از متغیر محیطی | مقدار فعلی در مخزن گیت است |
| انتقال به دامنه اصلی (بدون `-demo`) | فعلاً روی دمو تنظیم شده |
| مهاجرت از SQLite به PostgreSQL | برای تیم چندنفره و همزمانی نوشتن |
| پشتیبان‌گیری زمان‌بندی‌شده از دیتابیس | فعلاً دستی است |
