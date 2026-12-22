"""Three forms on one page shared input ids — labels pointed at the wrong form."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, old, new, count=1):
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8", newline="").read()
    if "\r\n" in src:
        old = old.replace("\n", "\r\n")
        new = new.replace("\n", "\r\n")
    assert src.count(old) == count, (path, src.count(old), old[:70])
    io.open(full, "w", encoding="utf-8", newline="").write(src.replace(old, new))
    print("patched", path)


# ── 1. views: one prefix per route ───────────────────────────────────────
patch("core/views_frontend.py", '''def frontend_contact(request):
    """Contact page — three routes, three forms, one CRM inbox."""
    ctx = frontend_context(request)
    lang = ctx["lang"]

    project_form = localize_form(INQUIRY_FORMS["project_discussion"](), lang)
    build_form = localize_form(INQUIRY_FORMS["build_request"](), lang)
    general_form = localize_form(INQUIRY_FORMS["general_contact"](), lang)''',
      '''#: One prefix per route.  All three forms live on one page, so without it
#: every input would carry the same id ("id_name" three times) and each label
#: would point at the first form's field instead of its own.
FORM_PREFIXES = {
    "project_discussion": "project",
    "build_request": "build",
    "general_contact": "general",
}


def frontend_contact(request):
    """Contact page — three routes, three forms, one CRM inbox."""
    ctx = frontend_context(request)
    lang = ctx["lang"]

    project_form = localize_form(
        INQUIRY_FORMS["project_discussion"](prefix=FORM_PREFIXES["project_discussion"]), lang)
    build_form = localize_form(
        INQUIRY_FORMS["build_request"](prefix=FORM_PREFIXES["build_request"]), lang)
    general_form = localize_form(
        INQUIRY_FORMS["general_contact"](prefix=FORM_PREFIXES["general_contact"]), lang)''')

patch("core/views_frontend.py", '''    form = form_class(request.POST)''',
      '''    form = form_class(request.POST, prefix=FORM_PREFIXES.get(form_type))''')

patch("core/views_frontend.py", '''    forms = {name: localize_form(INQUIRY_FORMS[name](), lang) for name in INQUIRY_FORMS}
    forms[form_type] = localize_form(form, lang)''',
      '''    forms = {
        name: localize_form(INQUIRY_FORMS[name](prefix=FORM_PREFIXES.get(name)), lang)
        for name in INQUIRY_FORMS
    }
    forms[form_type] = localize_form(form, lang)''')

# ── 2. the hand-built services group must follow the prefix ──────────────
patch("templates/frontend/partials/_service_groups.html",
      '''{% with field.services.value as selected %}''',
      '''{% with field.services.value as selected %}{% with field.services.html_name as svc_name %}''')
patch("templates/frontend/partials/_service_groups.html",
      '''            <label class="am-check" for="id_services_{{ forloop.parentloop.counter }}_{{ forloop.counter }}">
                <input type="checkbox" name="services" value="{{ value }}"
                       id="id_services_{{ forloop.parentloop.counter }}_{{ forloop.counter }}"''',
      '''            <label class="am-check" for="id_{{ svc_name }}_{{ forloop.parentloop.counter }}_{{ forloop.counter }}">
                <input type="checkbox" name="{{ svc_name }}" value="{{ value }}"
                       id="id_{{ svc_name }}_{{ forloop.parentloop.counter }}_{{ forloop.counter }}"''')
patch("templates/frontend/partials/_service_groups.html",
      '''    {% if field.services.errors %}<ul class="am-errorlist">{% for error in field.services.errors %}<li>{{ error }}</li>{% endfor %}</ul>{% endif %}
</div>
{% endwith %}''',
      '''    {% if field.services.errors %}<ul class="am-errorlist">{% for error in field.services.errors %}<li>{{ error }}</li>{% endfor %}</ul>{% endif %}
</div>
{% endwith %}{% endwith %}''')
