"""Templates + model property for the CEO profile and required markers."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

# ── index.html: the work-preview eyebrow repeated its own title (§05-07) ──
sub("templates/frontend/index.html",
    r'            <span class="am-eyebrow">\{% tr "Selected Creative Work" "آثار خلاقانه منتخب" "أعمال إبداعية مختارة" %\}</span>\r?\n            <h2 class="am-section-title am-section-title--wide">\r?\n                \{% tr "Selected Creative Work"',
    '''            <span class="am-eyebrow">{% tr "Portfolio" "نمونه‌کارها" "الأعمال" %}</span>
            <h2 class="am-section-title am-section-title--wide">
                {% tr "Selected Creative Work"''')

# ── about.html: leadership carries the name, profile and photo (§04-01) ──
sub("templates/frontend/about.html",
    r'            \{% for role in leadership_roles %\}\r?\n            <article class="am-pillar">\r?\n                <h3 class="am-pillar__title">\{% tget role "title" %\}</h3>\r?\n                <p class="am-pillar__text">\{% tget role "responsibilities" %\}</p>\r?\n            </article>\r?\n',
    '''            {% for role in leadership_roles %}
            <article class="am-pillar am-leader{% if role.has_profile %} am-leader--named{% endif %}">
                {% if role.photo %}
                {% tget role "name" as leader_photo_alt %}
                <img class="am-leader__photo" src="{{ role.photo.url }}" alt="{{ leader_photo_alt|default:role.title_en }}" loading="lazy">
                {% elif role.has_profile and role.monogram %}
                <span class="am-leader__monogram" aria-hidden="true">{{ role.monogram }}</span>
                {% endif %}
                {% tget role "name" as leader_name %}
                {% if leader_name %}<h3 class="am-leader__name">{{ leader_name }}</h3>{% endif %}
                <h4 class="am-pillar__title">{% tget role "title" %}</h4>
                {% tget role "bio" as leader_bio %}
                {% if leader_bio %}<p class="am-leader__bio">{{ leader_bio }}</p>{% endif %}
                <p class="am-pillar__text">{% tget role "responsibilities" %}</p>
            </article>
''')

# ── partials: the asterisk follows the field's own required flag ─────────
sub("templates/frontend/partials/_field.html",
    r'    <label for="\{\{ field\.id_for_label \}\}">\{\{ field\.label \}\}</label>\r?\n',
    '''    <label for="{{ field.id_for_label }}">{{ field.label }}{% if field.field.required %} <span class="am-req" aria-hidden="true">*</span><span class="am-visually-hidden">{% tr "required" "اجباری" "مطلوب" %}</span>{% endif %}</label>
''')

sub("templates/frontend/partials/_checkgroup.html",
    r'    <span class="am-label">\{\{ field\.label \}\}</span>\r?\n',
    '''    <span class="am-label">{{ field.label }}{% if field.field.required %} <span class="am-req" aria-hidden="true">*</span>{% endif %}</span>
''')

sub("templates/frontend/partials/_service_groups.html",
    r'    <span class="am-label">\{\{ field\.services\.label \}\}</span>\r?\n',
    '''    <span class="am-label">{{ field.services.label }}{% if field.services.field.required %} <span class="am-req" aria-hidden="true">*</span>{% endif %}</span>
''')

# ── models.py: initials for the portrait placeholder ─────────────────────
sub("core/models.py",
    r'    @property\r?\n    def has_profile\(self\):\r?\n        """True when this row describes a named person\."""\r?\n        return bool\(self\.name_en or self\.name_fa or self\.name_ar\)\r?\n',
    '''    @property
    def has_profile(self):
        """True when this row describes a named person."""
        return bool(self.name_en or self.name_fa or self.name_ar)

    @property
    def monogram(self):
        """Initials used when a named person has no portrait uploaded yet."""
        name = (self.name_en or self.name_fa or self.name_ar or "").replace("Dr.", "").replace("دکتر", "")
        parts = [part for part in name.split() if part]
        return "".join(part[0] for part in parts[:2]).upper()
''')
