"""Site Settings: notification mailbox + form success message."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "templates", "admin_panel", "site_settings.html")
src = io.open(PATH, encoding="utf-8", newline="").read()
crlf = "\r\n" in src
if crlf:
    src = src.replace("\r\n", "\n")

anchor = '''                    <div class="form-group">
                        <label class="form-label">{% tr "WhatsApp" "واتس اپ" "واتساب" %}</label>
                        <input type="text" name="footer_whatsapp" class="form-control" value="{{ settings.footer_whatsapp }}">
                    </div>
                </div>'''
assert src.count(anchor) == 1

addition = anchor + '''

                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label">{% tr "Inquiry Notification Email" "ایمیل اطلاع‌رسانی درخواست‌ها" "بريد إشعار الطلبات" %}</label>
                        <input type="email" name="notify_email" class="form-control" value="{{ settings.notify_email }}" placeholder="name@company.com">
                        <small class="form-help">{% tr "Every new website inquiry is e-mailed here. Leave empty to keep inquiries in the dashboard only. The outgoing mail server is configured on the hosting side." "هر درخواست جدید به این ایمیل فرستاده می‌شود. خالی بگذارید تا فقط در پنل بماند. سرور ارسال ایمیل در هاست تنظیم می‌شود." "يُرسل كل طلب جديد إلى هذا البريد. اتركه فارغاً ليبقى الطلب في اللوحة فقط. يُضبط خادم البريد على الاستضافة." %}</small>
                    </div>
                </div>

                <h4 style="margin:18px 0 10px;font-size:14px">{% tr "Message shown after a form is sent" "پیام بعد از ارسال فرم" "الرسالة بعد إرسال النموذج" %}</h4>
                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label">{% tr "Success Title (EN)" "عنوان موفقیت (EN)" "عنوان النجاح (EN)" %}</label>
                        <input type="text" name="form_success_title_en" class="form-control" value="{{ settings.form_success_title_en }}">
                    </div>
                    <div class="form-group">
                        <label class="form-label">{% tr "Success Title (FA)" "عنوان موفقیت (FA)" "عنوان النجاح (FA)" %}</label>
                        <input type="text" name="form_success_title_fa" class="form-control" dir="rtl" value="{{ settings.form_success_title_fa }}">
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">{% tr "Success Title (AR)" "عنوان موفقیت (AR)" "عنوان النجاح (AR)" %}</label>
                    <input type="text" name="form_success_title_ar" class="form-control" dir="rtl" value="{{ settings.form_success_title_ar }}">
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label">{% tr "Success Message (EN)" "متن موفقیت (EN)" "نص النجاح (EN)" %}</label>
                        <textarea name="form_success_text_en" class="form-control" rows="3">{{ settings.form_success_text_en }}</textarea>
                    </div>
                    <div class="form-group">
                        <label class="form-label">{% tr "Success Message (FA)" "متن موفقیت (FA)" "نص النجاح (FA)" %}</label>
                        <textarea name="form_success_text_fa" class="form-control" rows="3" dir="rtl">{{ settings.form_success_text_fa }}</textarea>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">{% tr "Success Message (AR)" "متن موفقیت (AR)" "نص النجاح (AR)" %}</label>
                    <textarea name="form_success_text_ar" class="form-control" rows="3" dir="rtl">{{ settings.form_success_text_ar }}</textarea>
                </div>'''

src = src.replace(anchor, addition)
if crlf:
    src = src.replace("\n", "\r\n")
io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("site settings template updated")
