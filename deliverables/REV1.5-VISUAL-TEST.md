# راهنمای گام‌به‌گام تست بصری REV 1.5 — سایت AM Business

دامنه آزمایشی: https://am-business-demo.ashkanmasoumian.com

> این محیط demo برای موتورهای جستجو بسته است (noindex) و طبیعی است.

> **نتیجه بررسی خودکار مرورگر (Chrome دسکتاپ 1440×900 و موبایل 390×844):** هر ۷ صفحه در EN/FA/AR بارگذاری شدند، فقط یک H1 داشتند، خطای کنسول/شبکه نداشتند و اسکرول افقی نداشتند؛ هدر ثابت روی eyebrow یا عنوان نیفتاد. ارسال فرم‌ها، پیش‌انتخاب Build، Scope Panel و بازیابی Draft هم روی سایت زنده تست شد. اسکرین‌شات‌ها در پوشه `screens-rev15/` کنار همین فایل است: `home-desktop.png`، `home-mobile.png`، `home-fa-desktop.png`، `home-fa-mobile.png`، `contact-desktop.png`، `contact-mobile.png`، `connect-desktop.png`، `connect-mobile.png` و نسخه‌های دسکتاپ/موبایل About، Services، Solutions و Work. موارد تیک‌دار این راهنما برای بازبینی نهایی چشمی خودتان باقی می‌ماند.

## ۰. آماده‌سازی (۲ دقیقه)

1. سایت را در Chrome یا Edge باز کنید و در حالت عادی + حالت موبایل (F12 ← آیکون موبایل، عرض 390px) ببینید.
2. کش مرورگر را با Ctrl+F5 تازه کنید تا `rev15.css` و `forms.js` جدید بارگذاری شوند.
3. برای تست فرم‌ها از یک ایمیل واقعی یا آزمایشی معتبر استفاده کنید؛ بعد از تست می‌توانید Lead را از پنل مدیریت حذف کنید.
4. لینک‌های زبان: انتهای هر صفحه `?lang=fa` یا `?lang=ar` اضافه کنید.

## ۱. صفحه اصلی — هیرو، فونت و کنتراست

لینک: https://am-business-demo.ashkanmasoumian.com/

- [ ] فقط یک عنوان اصلی (H1) «From Vision to Success.» دیده می‌شود و در موبایل کوچک نمی‌شود.
- [ ] دکمه‌ها حداقل ارتفاع لمسی راحت دارند و در hover پرش/سایه اضافه ندارند.
- [ ] بخش‌ها فاصله عمودی منظم و پس‌زمینه‌های تیره/روشن متناوب دارند.
- [ ] پیش‌نمایش نمونه‌کار جعلی/Concept دیده نمی‌شود (طبق REV 1.5 نمونه تأییدشده نداریم).
- [ ] فوتر لینک AM Business Connect را دارد: `/connect/`.

## ۲. درباره ما — مدیران، نقشه و بدون مونوگرام

لینک: https://am-business-demo.ashkanmasoumian.com/about/

- [ ] دو مدیر Dr. Ashkan Masoumian و Payam Yarkhodaie با نقش‌های درست دیده می‌شوند.
- [ ] به‌جای حروف مونوگرام، placeholder بنفش با متن/آیکون نمایش داده می‌شود.
- [ ] نقشه شماتیک GCC با کشور عمان و نقطه مسقط و برچسب «Sultanate of Oman / Muscat» دیده می‌شود.
- [ ] نسخه فارسی: https://am-business-demo.ashkanmasoumian.com/about/?lang=fa — نقشه RTL و برچسب فارسی مسقط درست است.
- [ ] نسخه عربی: https://am-business-demo.ashkanmasoumian.com/about/?lang=ar — جهت راست‌به‌چپ و متن‌ها سالم‌اند.

## ۳. خدمات — لنگرها و انتقال به فرم Build

لینک: https://am-business-demo.ashkanmasoumian.com/services/

- [ ] چهار بخش Strategy / Creative / Marketing / Digital با تصویر، عنوان و آیکون/فوتر منظم نمایش داده می‌شوند.
- [ ] دکمه هر بخش به فرم Build با پارامتر `division` می‌رود؛ مثلاً:
  https://am-business-demo.ashkanmasoumian.com/contact/?cta=services-creative&division=creative#build-request
- [ ] در فرم Build بخش Creative از قبل تیک خورده و بنر «Interested in Creative» بالای صفحه دیده می‌شود.

## ۴. راهکارها — کارت‌های مقایسه و CTAها

لینک: https://am-business-demo.ashkanmasoumian.com/solutions/

- [ ] چهار راهکار Launch / Boost / Next / Icon با لنگر `#solution-...` کار می‌کنند.
- [ ] در بخش مقایسه، دکمه «Build Your Own Scope» به `#build-request` و «Discuss Your Solution» به `#project-discussion` می‌رود:
  https://am-business-demo.ashkanmasoumian.com/contact/?cta=solutions-compare&source_page=solutions#build-request
- [ ] با کلیک روی CTA هر راهکار مثل:
  https://am-business-demo.ashkanmasoumian.com/contact/?cta=solutions-launch&solution=launch#project-discussion
  بنر بالای فرم «Interested in AM Launch» و لینک «Change selection» دیده می‌شود.

## ۵. نمونه‌کارها — نمایش صادقانه و فیلتر

لینک: https://am-business-demo.ashkanmasoumian.com/work/

- [ ] هیچ نمونه Concept Project / Demo Project / Client / ROI جعلی دیده نمی‌شود.
- [ ] پیام خالی صادقانه «No approved public work is published in this category yet» (یا معادل) نمایش داده می‌شود.
- [ ] فیلترها با کلیک روی هر دسته فعال می‌شوند (`aria-current="page"` قابل مشاهده در Inspect):
  - https://am-business-demo.ashkanmasoumian.com/work/?division=strategy
  - https://am-business-demo.ashkanmasoumian.com/work/?division=creative
  - https://am-business-demo.ashkanmasoumian.com/work/?division=marketing
  - https://am-business-demo.ashkanmasoumian.com/work/?division=digital

## ۶. AM Business Connect — اسناد، گالری و تماس

لینک: https://am-business-demo.ashkanmasoumian.com/connect/

- [ ] کارت‌های Company Profile و Integrated One-Pager برای EN/AR با دکمه View و Download دیده می‌شوند.
- [ ] نمایش سند در مرورگر (inline):
  https://am-business-demo.ashkanmasoumian.com/connect/documents/company-profile-en/view/
  https://am-business-demo.ashkanmasoumian.com/connect/documents/company-profile-ar/view/
  https://am-business-demo.ashkanmasoumian.com/connect/documents/one-pager-en/view/
  https://am-business-demo.ashkanmasoumian.com/connect/documents/one-pager-ar/view/
- [ ] دانلود پیوست (attachment):
  https://am-business-demo.ashkanmasoumian.com/connect/documents/company-profile-en/download/
  https://am-business-demo.ashkanmasoumian.com/connect/documents/company-profile-ar/download/
  https://am-business-demo.ashkanmasoumian.com/connect/documents/one-pager-en/download/
  https://am-business-demo.ashkanmasoumian.com/connect/documents/one-pager-ar/download/
- [ ] محتوای PDF انگلیسی و عربی سالم است (متن فارسی/عربی به‌هم‌ریخته نیست، شماره صفحه‌ها درست است).
- [ ] کارت‌های چهار بخش به `/services/#key` و `/work/?division=key` لینک می‌دهند.
- [ ] کانال‌های رسمی: info@ambusinessintl.com، https://ambusinessintl.com، واتساپ +968 94 749 749، اینستاگرام و لینکدین showcase دیده می‌شوند.
- [ ] دکمه تماس پروژه به `/contact/?cta=connect-project&source_page=connect#project-discussion` می‌رود.
- [ ] پخش‌کننده Showreel تا فعال‌سازی هیچ ویدیویی autoplay نمی‌کند.
- [ ] نسخه فارسی و عربی: `?lang=fa` و `?lang=ar` — عناوین و متن‌های خالی ترجمه شده‌اند و کلید خام مثل `connect.docs_title` دیده نمی‌شود.

## ۷. تماس — سه فرم، اعتبارسنجی و حالت موفقیت

لینک: https://am-business-demo.ashkanmasoumian.com/contact/

### فرم ۱: Discuss Your Project
لینک: https://am-business-demo.ashkanmasoumian.com/contact/#project-discussion

- [ ] بدون پر کردن فیلدها ارسال کنید: خطاها فارسی/عربی/انگلیسی متناسب با زبان صفحه‌اند و فیلدهای نامعتبر مشخص می‌شوند.
- [ ] گزینه «Not Sure Yet» را با گزینه دیگری هم‌زمان تیک بزنید: یا خودکار حالت انحصاری اعمال می‌شود یا خطای مناسب نمایش داده می‌شود.
- [ ] کشور و کد +98 را انتخاب کنید و شماره ایران مثل 9123456789 وارد کنید؛ باید پذیرفته و به‌صورت `+98 9123456789` ذخیره شود.
- [ ] شماره عمان نامعتبر مثل 12345 رد شود و شماره 8 رقمی با 9 مثل 91234567 پذیرفته شود.
- [ ] چک‌باکس‌ها و رادیوها مربع/دایره رنگی درست دارند و با استایل ورودی متنی قاطی نشده‌اند.
- [ ] پس از ارسال موفق: بنر با Lead ID (مثل AM-XXXXXXXXXX)، ایمیل ماسک‌شده (q***@example.com) و وضعیت اطلاع‌رسانی نمایش داده می‌شود.
- [ ] در URL پس از ارسال ایمیل کامل یا PII دیده نمی‌شود.
- [ ] اگر صفحه را نیمه‌پر کرده و رفرش کنید، Draft فرم از sessionStorage بازیابی می‌شود.

### فرم ۲: Build Your Own Scope
لینک: https://am-business-demo.ashkanmasoumian.com/contact/#build-request

- [ ] بعد از انتخاب بخش‌ها فقط سرویس‌های همان بخش قابل انتخاب‌اند.
- [ ] با انتخاب سرویس، فیلد Scope همان سرویس ظاهر می‌شود؛ گزینه Custom بدون متن رد و با متن پذیرفته می‌شود.
- [ ] پس از ارسال موفق، در پنل مدیریت Scope به‌صورت ساختاریافته (مثلاً `Reels: 5` و `Website: Landing Page`) دیده می‌شود.

### فرم ۳: General Contact
لینک: https://am-business-demo.ashkanmasoumian.com/contact/#general-contact

- [ ] فیلدهای Role و Website حذف شده‌اند و فقط Reason/Message و اطلاعات تماس وجود دارد.
- [ ] ارسال موفق همان بنر Lead ID/ایمیل ماسک‌شده/وضعیت اطلاع‌رسانی را نشان می‌دهد.

### تست‌های تکمیلی فرم‌ها
- [ ] ارسال تکراری همان فرم در کمتر از ۱۰ دقیقه رکورد دوم نمی‌سازد و همان Lead را نشان می‌دهد.
- [ ] در پنل مدیریت، Lead با زبان درست، Source/CTA، Consent v1.5، Scope و وضعیت‌های Qualified/Meeting ذخیره شده است.

## ۸. ریسپانسیو، RTL و موبایل

- [ ] در عرض 390px: هیچ اسکرول افقی ناخواسته در Home، About، Services، Solutions، Work، Connect، Contact وجود ندارد.
- [ ] منوی همبرگری، نوار چسبان موبایل و کارت‌ها تک‌ستونه و خوانا هستند.
- [ ] در `?lang=fa` و `?lang=ar`: جهت صفحه RTL است، آیکون‌ها/دکمه‌ها/فرم‌ها سالم‌اند و فونت فارسی خواناست.
- [ ] در تماس مستقیم، دکمه‌های tel/WhatsApp/Email روی موبایل قابل لمس هستند.

## ۹. پنل مدیریت (برای مدیر سیستم)

ورود: https://am-business-demo.ashkanmasoumian.com/accounts/login/
(نام کاربری/رمز توسط تیم فنی در اختیار مدیر قرار می‌گیرد و در این راهنما درج نمی‌شود.)

- [ ] صندوق ورودی `/admin-panel/inquiries/`: جستجو، فیلتر، Badgeهای Qualified/Meeting، خروجی CSV با ستون‌های Scope/Selected Division/Notification Error.
- [ ] جزئیات هر Lead `/admin-panel/inquiries/<id>/`: نمایش Scope ساختاریافته، شماره تماس بدون تکرار کد کشور، دکمه ارسال مجدد اطلاع‌رسانی.
- [ ] بخش محتوا ← Selected Work: فیلدها و فیلتر «Public approved» و امکان تیک سریع در لیست جنگو ادمین `/admin/core/workitem/`.
- [ ] بخش محتوا ← Connect Documents و Connect Showreel: سالم بالا می‌آیند.
- [ ] تنظیمات سایت: فیلد Official Website ذخیره می‌شود.

## ۱۰. اسناد و Robots

- [ ] https://am-business-demo.ashkanmasoumian.com/sitemap.xml شامل `/connect/` است.
- [ ] https://am-business-demo.ashkanmasoumian.com/robots.txt در محیط demo همه چیز را Disallow کرده است (طبیعی).
- [ ] آیکون تب مرورگر (favicon.svg) نمایش داده می‌شود.

## ۱۱. لینک‌های سریع یک‌جا

| صفحه | لینک مستقیم |
|---|---|
| خانه | https://am-business-demo.ashkanmasoumian.com/ |
| درباره ما | https://am-business-demo.ashkanmasoumian.com/about/ |
| خدمات | https://am-business-demo.ashkanmasoumian.com/services/ |
| راهکارها | https://am-business-demo.ashkanmasoumian.com/solutions/ |
| نمونه‌کارها | https://am-business-demo.ashkanmasoumian.com/work/ |
| کانکت | https://am-business-demo.ashkanmasoumian.com/connect/ |
| تماس | https://am-business-demo.ashkanmasoumian.com/contact/ |
| فرم پروژه | https://am-business-demo.ashkanmasoumian.com/contact/#project-discussion |
| فرم Build | https://am-business-demo.ashkanmasoumian.com/contact/?cta=services-creative&division=creative#build-request |
| فرم عمومی | https://am-business-demo.ashkanmasoumian.com/contact/#general-contact |
| تماس مستقیم | https://am-business-demo.ashkanmasoumian.com/contact/#direct-contact |
| درباره ما فارسی | https://am-business-demo.ashkanmasoumian.com/about/?lang=fa |
| درباره ما عربی | https://am-business-demo.ashkanmasoumian.com/about/?lang=ar |
| کانکت فارسی | https://am-business-demo.ashkanmasoumian.com/connect/?lang=fa |
| کانکت عربی | https://am-business-demo.ashkanmasoumian.com/connect/?lang=ar |
| پنل مدیریت | https://am-business-demo.ashkanmasoumian.com/admin-panel/ |
| صندوق ورودی | https://am-business-demo.ashkanmasoumian.com/admin-panel/inquiries/ |
