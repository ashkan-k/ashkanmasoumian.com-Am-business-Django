# تست دستی تسک ۲ — هماهنگی با پروفایل شرکت

زمان لازم: حدود ۴ دقیقه.

## راه‌اندازی

```powershell
cd "ashkanmasoumian.com-Am-business Project-V2\ashkanmasoumian.com-Am-business-Django"
python _dev_manage.py runserver 127.0.0.1:8011
```

---

## ۱. تیتر صفحه اول

**لینک:** <http://127.0.0.1:8011/>

| بررسی | نتیجه مورد انتظار |
|---|---|
| خط طلایی بالای تیتر | `INTEGRATED BUSINESS GROWTH & TRANSFORMATION COMPANY` |
| نسخه فارسی | «شرکت یکپارچه رشد و تحول کسب‌وکار» (از منو → فارسی) |
| نسخه عربی | «شركة متكاملة لنمو الأعمال وتحويلها» |

## ۲. بخش نمونه‌کار در صفحه اول

**لینک:** <http://127.0.0.1:8011/#work-preview>

| بررسی | نتیجه مورد انتظار |
|---|---|
| وجود بخش | بخش «Selected Creative Work» با eyebrow «Portfolio» دیده می‌شود (قبلاً کل بخش حذف شده بود) |
| محتوای فعلی | یک کادر ساده با متن «Approved project material is published here as it is released.» — بدون پروژه ساختگی |
| لینک پایین بخش | «View Work» → صفحه `/work/` باز می‌شود |
| نسخه فارسی/عربی | «مشاهده نمونه‌کارها» / «عرض الأعمال» |

**اسکرین‌شات:** [ev-work-preview.png](../screens/ev-work-preview.png)

## ۳. نام و پروفایل مدیرعامل

**لینک:** <http://127.0.0.1:8011/about/#leadership>

| بررسی | نتیجه مورد انتظار |
|---|---|
| کارت اول | دایره طلایی با حروف `AM`، نام **Dr. Ashkan Masoumian**، عنوان `FOUNDER & CEO` |
| معرفی کوتاه | «Founder and CEO of AM Business. Leads strategic direction, corporate growth, business development, partnerships and GCC expansion.» |
| حوزه‌های تمرکز | Strategic Direction / Corporate Growth / Business Development / Partnerships / GCC Expansion |
| کارت‌های دیگر | Creative Director و Media Production Director مثل قبل، بدون نام و عکس |
| نسخه فارسی/عربی | «دکتر اشکان معصومیان» / «د. أشكان معصوميان» |

**اسکرین‌شات:** [en-about.png](../screens/en-about.png)

### آپلود عکس (اختیاری، سمت شما)

پنل → **Leadership Roles** → ردیف `Founder & CEO` → فیلد `Photo` → ذخیره.
نتیجه مورد انتظار: عکس گرد جای دایره `AM` را می‌گیرد.

## ۴. آدرس دفتر — یکسان در سه جا

**لینک‌ها:**

- فوتر صفحه اول: <http://127.0.0.1:8011/>
- صفحه تماس: <http://127.0.0.1:8011/contact/#direct-contact>

| بررسی | نتیجه مورد انتظار |
|---|---|
| ستون CONTACT در فوتر | `Muscat, Sultanate of Oman` (نه آدرس خیابان) |
| همان صفحه، نسخه فارسی | «مسقط، سلطنت عمان» |
| همان صفحه، نسخه عربی | «مسقط، سلطنة عُمان» |
| صفحه تماس | همان عبارت، بدون Murtafaat Al Matar |
| هم‌خوانی با پروفایل شرکت | هر سه منبع یک جمله می‌گویند |

**اسکرین‌شات:** [en-home.png](../screens/en-home.png) (پایین صفحه) · [ar-home.png](../screens/ar-home.png)

## ۵. خط کپی‌رایت

**لینک:** <http://127.0.0.1:8011/> (پایین صفحه)

| بررسی | نتیجه مورد انتظار |
|---|---|
| متن | `© 2026 AM Business. All rights reserved.` |
| عبارت قدیمی | «By Am Business Creative Division» وجود ندارد |
| نسخه فارسی | `© 2026 ای ام بیزینس. همه حقوق محفوظ است.` |

## ۶. پنل — فیلدهای جدید

**لینک‌ها:**

- Leadership Roles: <http://127.0.0.1:8011/admin-panel/content/leadership/>
- Site Settings: <http://127.0.0.1:8011/admin-panel/settings/>

| بررسی | نتیجه مورد انتظار |
|---|---|
| Leadership Roles | ستون/فیلدهای Name، Short Profile و Photo وجود دارد |
| Site Settings | سه فیلد «Footer Location (EN/FA/AR)» با راهنمای «فقط شهر و کشور» |
