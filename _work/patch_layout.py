"""Shared layout corrections: footer social list, copyright line, tel: link."""
import re
import sys

PATH = "templates/frontend/base.html"


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read().replace("\r\n", "\n")


def write(path, data):
    with open(path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(data)


data = read(PATH)

# 5.8 — the same LinkedIn / Instagram / WhatsApp set was printed twice.
old_social = '''                    <div class="am-footer-social">
                        {% if site_settings %}
                        {% if site_settings.footer_linkedin %}
                        <a href="https://linkedin.com/company/{{ site_settings.footer_linkedin }}" target="_blank" rel="noopener" aria-label="LinkedIn"><span class="icon-linkedin"></span></a>
                        {% endif %}
                        {% if site_settings.footer_instagram %}
                        <a href="https://instagram.com/{{ site_settings.footer_instagram }}" target="_blank" rel="noopener" aria-label="Instagram"><span class="icon-instagram"></span></a>
                        {% endif %}
                        {% if site_settings.footer_whatsapp %}
                        <a href="https://wa.me/{{ site_settings.footer_whatsapp|cut:' '|cut:'+' }}" target="_blank" rel="noopener" aria-label="WhatsApp"><span class="icon-whatsapp"></span></a>
                        {% endif %}
                        {% endif %}
                        {% for social in social_links %}
                        <a href="{{ social.url }}" target="_blank" rel="noopener" aria-label="{{ social.platform }}"><span class="{{ social.icon_class|default:'icon-globe' }}"></span></a>
                        {% endfor %}
                    </div>'''
new_social = '''                    <div class="am-footer-social">
                        {% for social in footer_socials %}
                        <a href="{{ social.url }}" target="_blank" rel="noopener" aria-label="{{ social.label }}"><span class="{{ social.icon }}"></span></a>
                        {% endfor %}
                    </div>'''
assert data.count(old_social) == 1, "social block not found"
data = data.replace(old_social, new_social)

# 4.5 — brand name and wording of the copyright line.
old_copy = '''                <p class="am-footer-copy">
                    &copy; {% now "Y" %} {% site_field "copyright_text" as footer_copyright %}{{ footer_copyright|default:"AM Business" }}
                </p>'''
new_copy = '''                <p class="am-footer-copy">
                    &copy; {% now "Y" %} {% site_field "site_name" as footer_site_name %}{{ footer_site_name|default:"AM Business" }}.
                    {% site_field "copyright_text" as footer_copyright %}{% if footer_copyright %}{{ footer_copyright }}{% else %}{% tr "All rights reserved." "همه حقوق محفوظ است." "جميع الحقوق محفوظة." %}{% endif %}
                </p>'''
assert data.count(old_copy) == 1, "copyright block not found"
data = data.replace(old_copy, new_copy)

# 5.10 — a phone number with spaces breaks tel: on some handsets.
old_tel = '''<a href="tel:{{ site_settings.footer_phone|default:'' }}" class="am-btn am-btn--outline">'''
new_tel = '''<a href="tel:{{ site_settings.footer_phone|default:''|cut:' ' }}" class="am-btn am-btn--outline">'''
assert data.count(old_tel) == 1, "mobile tel link not found"
data = data.replace(old_tel, new_tel)

write(PATH, data)
print("OK base.html")

# ── navbar.js: the mobile clone must not duplicate ids ──────────────────
JS = "static/frontend/js/navbar.js"
js = open(JS, encoding="utf-8").read()
old_js = """\t\tjsCloneNavs.forEach(nav => {
\t\t\tvar navCloned = nav.cloneNode(true);
\t\t\tnavCloned.setAttribute('class', 'site-nav-wrap');
\t\t\tsiteMobileMenuBody.appendChild(navCloned);
\t\t});"""
new_js = """\t\tjsCloneNavs.forEach(nav => {
\t\t\tvar navCloned = nav.cloneNode(true);
\t\t\t// A clone keeps the source ids, which would leave two elements with
\t\t\t// the same id in the document (and confuse every id selector).
\t\t\tnavCloned.removeAttribute('id');
\t\t\tnavCloned.querySelectorAll('[id]').forEach(el => el.removeAttribute('id'));
\t\t\tnavCloned.setAttribute('class', 'site-nav-wrap');
\t\t\tsiteMobileMenuBody.appendChild(navCloned);
\t\t});"""
assert js.count(old_js) == 1, "navbar clone block not found"
js = js.replace(old_js, new_js)
# Give the collapsible arrows a real label for screen readers.
js = js.replace(
    """\t\t\t\tnewElSpan.setAttribute('class', 'arrow-collapse collapsed');""",
    """\t\t\t\tnewElSpan.setAttribute('class', 'arrow-collapse collapsed');
\t\t\t\tnewElSpan.setAttribute('role', 'button');
\t\t\t\tnewElSpan.setAttribute('tabindex', '0');""",
)
open(JS, "w", encoding="utf-8", newline="\n").write(js)
print("OK navbar.js")
