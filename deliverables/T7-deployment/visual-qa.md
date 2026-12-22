# تست دستی تسک ۷ — روی دامنه زنده

همه موارد را مستقیماً روی سرور ببینید: <https://am-business-demo.ashkanmasoumian.com>

زمان لازم: حدود ۵ دقیقه. برای فارسی/عربی از منوی بالا زبان را عوض کنید.

---

## ۱. صفحه اول

**لینک:** <https://am-business-demo.ashkanmasoumian.com/>

| بررسی | نتیجه مورد انتظار |
|---|---|
| تیتر کوچک بالای عنوان | `INTEGRATED BUSINESS GROWTH & TRANSFORMATION COMPANY` |
| منو | Home / About / Services / Solutions / Work / Contact |
| بخش نمونه‌کار | «Selected Creative Work» با لینک View Work |
| فوتر | `Muscat, Sultanate of Oman` و `© 2026 AM Business. All rights reserved.` |

## ۲. زیرمنوی خدمات

**لینک:** <https://am-business-demo.ashkanmasoumian.com/>

| بررسی | نتیجه مورد انتظار |
|---|---|
| موس روی Services | چهار گزینه با پس‌زمینه تیره |
| کلیک روی Strategy & Advisory | می‌رود به `/services/#strategy` و روی بخش ۰۱ می‌ایستد |

## ۳. درباره ما

**لینک:** <https://am-business-demo.ashkanmasoumian.com/about/#leadership>

| بررسی | نتیجه مورد انتظار |
|---|---|
| کارت اول | `Dr. Ashkan Masoumian` + `FOUNDER & CEO` + معرفی + حوزه‌های تمرکز |
| بدون جمله داخلی | عبارت `Role titles do not imply…` نیست |

## ۴. نسخه عربی

**لینک:** <https://am-business-demo.ashkanmasoumian.com/> (منو → العربية)

| بررسی | نتیجه مورد انتظار |
|---|---|
| منو | الرئيسية / من نحن / الخدمات / الحلول / أعمالنا / اتصل بنا |
| فوتر | «مسقط، سلطنة عُمان» |
| اصول | البحث قبل التوصية · الاستراتيجية قبل التنفيذ · اتجاه واضح قبل الفعل |

## ۵. فرم‌ها

**لینک:** <https://am-business-demo.ashkanmasoumian.com/contact/>

| بررسی | نتیجه مورد انتظار |
|---|---|
| گام ۲ | `AM Marketing & Growth` |
| گام ۴ | مثال‌های Video و Graphic Design |
| فرم تماس عمومی | فقط نام، ایمیل، پیام ستاره دارند |
| دکمه تماس موبایل | `tel:+96894749749` |

## ۶. سئو

| بررسی | نتیجه مورد انتظار |
|---|---|
| <https://am-business-demo.ashkanmasoumian.com/sitemap.xml> | ۸ آدرس |
| <https://am-business-demo.ashkanmasoumian.com/robots.txt> | Disallow پنل و API + خط Sitemap |

## ۷. پنل

| بررسی | نتیجه مورد انتظار |
|---|---|
| <https://am-business-demo.ashkanmasoumian.com/accounts/login/> | صفحه ورود پنل باز می‌شود |
| <https://am-business-demo.ashkanmasoumian.com/admin-panel/> | بدون ورود، ریدایرکت به ورود |

## ۸. موبایل

| بررسی | نتیجه مورد انتظار |
|---|---|
| صفحه اول روی گوشی | بدون نوار تیره خالی بین هیرو و بخش بعدی |
| نوار پایین | «گفتگوی پروژه» و «تماس» در دسترس |

## ۹. وضعیت سرویس (اختیاری، روی سرور)

```bash
systemctl status am-business-demo.service --no-pager
curl -sS -o /dev/null -w '%{http_code}\n' https://am-business-demo.ashkanmasoumian.com/
```

نتیجه مورد انتظار: `active (running)` و `200`.
