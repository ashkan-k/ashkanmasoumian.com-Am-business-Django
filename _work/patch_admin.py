"""Admin panel: localized footer location (§04-04)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

# ── views.py: persist the two new translated fields ──
sub("core/views.py",
    r'        obj\.footer_location = request\.POST\.get\("footer_location", obj\.footer_location\)\r?\n',
    '''        obj.footer_location = request.POST.get("footer_location", obj.footer_location)
        obj.footer_location_fa = request.POST.get("footer_location_fa", obj.footer_location_fa)
        obj.footer_location_ar = request.POST.get("footer_location_ar", obj.footer_location_ar)
''')

# ── template: one row with all three languages ──
sub("templates/admin_panel/site_settings.html",
    r'                    <div class="form-group">\r?\n                        <label class="form-label">\{% tr "Footer Location" "لوکیشن فوتر" "موقع التذييل" %\}</label>\r?\n                        <input type="text" name="footer_location" class="form-control" value="\{\{ settings\.footer_location \}\}">\r?\n                    </div>\r?\n',
    '''                    <div class="form-group">
                        <label class="form-label">{% tr "Footer Location (EN)" "لوکیشن فوتر (EN)" "موقع التذييل (EN)" %}</label>
                        <input type="text" name="footer_location" class="form-control" value="{{ settings.footer_location }}">
                        <small class="form-help">{% tr "City and country only — the exact office address is not published." "فقط شهر و کشور — آدرس دقیق دفتر منتشر نمی‌شود." "المدينة والدولة فقط — لا يُنشر عنوان المكتب الدقيق." %}</small>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label">{% tr "Footer Location (FA)" "لوکیشن فوتر (FA)" "موقع التذييل (FA)" %}</label>
                        <input type="text" name="footer_location_fa" class="form-control" dir="rtl" value="{{ settings.footer_location_fa }}">
                    </div>
                    <div class="form-group">
                        <label class="form-label">{% tr "Footer Location (AR)" "لوکیشن فوتر (AR)" "موقع التذييل (AR)" %}</label>
                        <input type="text" name="footer_location_ar" class="form-control" dir="rtl" value="{{ settings.footer_location_ar }}">
                    </div>
''')
