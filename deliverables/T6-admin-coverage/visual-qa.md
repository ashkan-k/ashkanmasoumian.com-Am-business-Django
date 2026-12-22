# تست دستی تسک ۶ — پنل قابل تنظیم

زمان لازم: حدود ۸ دقیقه. هر مورد را در پنل انجام دهید و نتیجه را روی سایت ببینید.

## راه‌اندازی

```powershell
cd "ashkanmasoumian.com-Am-business Project-V2\ashkanmasoumian.com-Am-business-Django"
python _dev_manage.py runserver 127.0.0.1:8011
```

پنل: <http://127.0.0.1:8011/admin-panel/> (اگر کاربر ندارید: `python _dev_manage.py createsuperuser`)

---

## ۱. سئوی صفحات

**لینک:** <http://127.0.0.1:8011/admin-panel/seo/>

| بررسی | نتیجه مورد انتظار |
|---|---|
| بالای صفحه | فهرست «Incomplete pages» با هشت صفحه — یعنی هیچ صفحه‌ای عنوان ذخیره‌شده ندارد |
| هر کارت | سه فیلد عنوان (EN/FA/AR) و سه فیلد توضیح |
| آزمون واقعی | در کارت Home عنوان انگلیسی را عوض کنید → Save → تب مرورگر صفحه اول همان عنوان را نشان می‌دهد |
| بازگشت | عنوان را به مقدار قبلی برگردانید و ذخیره کنید |

**اسکرین‌شات:** [admin-seo.png](../screens/admin-seo.png)

## ۲. صفحات حقوقی

**لینک:** <http://127.0.0.1:8011/admin-panel/content/legal/>

| بررسی | نتیجه مورد انتظار |
|---|---|
| فهرست | ۱۳ بند: ۶ برای Privacy، ۷ برای Terms |
| ویرایش | مداد کنار یک بند Privacy → تغییر عنوان یا متن → Save |
| نتیجه | <http://127.0.0.1:8011/page/privacy/> متن جدید را نشان می‌دهد |
| زبان | متن فارسی و عربی هر بند جداگانه قابل ویرایش است |

**اسکرین‌شات:** [admin-legal.png](../screens/admin-legal.png)

## ۳. تنظیمات فرم‌ها

**لینک:** <http://127.0.0.1:8011/admin-panel/settings/> (تب Contact)

| بررسی | نتیجه مورد انتظار |
|---|---|
| فیلد Inquiry Notification Email | خالی است؛ با راهنمای «خالی بگذارید تا فقط در پنل بماند» |
| آزمون | ایمیل خودتان را وارد کنید، ذخیره، یک فرم تماس پر کنید |
| نتیجه | یک ایمیل به آن آدرس می‌رسد (اگر SMTP هاست تنظیم شده باشد) |
| پیام موفقیت | عنوان/متن موفقیت را در سه زبان عوض کنید → بعد از ارسال فرم، همان متن دیده می‌شود |

**اسکرین‌شات:** [admin-settings.png](../screens/admin-settings.png)

## ۴. عکس‌ها و محتوای کارفرما

| صفحه | لینک | چه چیزی |
|---|---|---|
| مدیرعامل | <http://127.0.0.1:8011/admin-panel/content/leadership/> | Photo + Name + Short Profile |
| نمونه‌کارها | <http://127.0.0.1:8011/admin-panel/content/work/> | Image + Alt + عنوان + دسته |
| صنایع | <http://127.0.0.1:8011/admin-panel/content/industries/> | Image + Alt |
| هیرو | <http://127.0.0.1:8011/admin-panel/hero/> | Background Image + Heading |

**اسکرین‌شات:** [admin-leadership.png](../screens/admin-leadership.png) · [admin-work.png](../screens/admin-work.png) · [admin-industries.png](../screens/admin-industries.png)

## ۵. سئوی فنی

| بررسی | نتیجه مورد انتظار |
|---|---|
| <http://127.0.0.1:8011/sitemap.xml> | XML با ۸ آدرس |
| <http://127.0.0.1:8011/robots.txt> | چهار Disallow + خط Sitemap |

## ۶. دسترسی

| بررسی | نتیجه مورد انتظار |
|---|---|
| باز کردن پنل در حالت ناشناس | ریدایرکت به `/accounts/login/` |
| همه ۲۶ صفحه پنل | بدون خطا باز می‌شوند |

## ۷. اجرای خودکار

```powershell
python tests/admin_coverage_check.py
```

نتیجه مورد انتظار: `10/10 checks passed` — و هر تغییری که داده، برگردانده می‌شود.
