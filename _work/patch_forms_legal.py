"""forms.py + content.localize_form + legal page template."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

# ── forms.py ──────────────────────────────────────────────────────────────
F = "core/forms.py"

# §05-05: the same wording as the other "not sure" option.
sub(F, r'    \("not_sure", "Not Sure — Please Recommend"\),',
    '    ("not_sure", "Not Sure – Please Recommend"),')

# §05-01: the Divisions step showed only "Marketing" because the value
# "marketing" also exists as a *need* option.  A per-field prefix keeps the
# two lookups apart without changing the stored values.
sub(F, r'    def __init__\(self, \*args, \*\*kwargs\):\r?\n        super\(\).__init__\(\*args, \*\*kwargs\)\r?\n        self\._all_service_choices = self\._flatten_service_choices\(\)\r?\n',
    '''    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The division labels are looked up under "division_*" so the value
        # "marketing" (also a need option, labelled "Marketing") cannot win.
        self.fields["divisions"].choice_prefix = "division_"
        self._all_service_choices = self._flatten_service_choices()
''')

# ── content.localize_form ────────────────────────────────────────────────
C = "core/content.py"
sub(C, r'                    else:\r?\n                        out\.append\(\(value, get_copy\(f"choice\.\{value\}", lang, ""\) or text\)\)\r?\n',
    '''                    else:
                        prefix = getattr(field, "choice_prefix", "")
                        label_text = (get_copy(f"choice.{prefix}{value}", lang, "")
                                      or get_copy(f"choice.{value}", lang, "")
                                      or text)
                        out.append((value, label_text))
''')

# ── page.html: the notice is now visitor-facing copy ─────────────────────
P = "templates/frontend/page.html"
sub(P, r'        \{% if legal_draft_notice %\}\r?\n        <div class="am-note am-mb-3">\r?\n            <div class="am-note__icon">i</div>\r?\n            <div><p class="am-note__text">\{\{ legal_draft_notice \}\}</p></div>\r?\n        </div>\r?\n        \{% endif %\}\r?\n',
    '''        {% if legal_notice %}
        <div class="am-note am-mb-3">
            <div class="am-note__icon">i</div>
            <div><p class="am-note__text">{{ legal_notice }}</p></div>
        </div>
        {% endif %}
''')

# ── views_frontend: same rename ─────────────────────────────────────────
V = "core/views_frontend.py"
sub(V, r'        "legal_draft_notice": get_copy\("legal\.draft_notice", lang\) if is_legal else "",',
    '        "legal_notice": get_copy("legal.notice", lang) if is_legal else "",')
