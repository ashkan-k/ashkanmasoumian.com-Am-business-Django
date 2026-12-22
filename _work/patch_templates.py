"""Apply the client review corrections to the frontend templates.

Every replacement is asserted to match exactly once, so a silent drift in a
template fails the script instead of half-patching it.  Files are read and
written with their existing CRLF endings preserved.

Run from the Django project root:  python _work/patch_templates.py
"""
import sys

ROOT = "templates/frontend/"


def patch(path, pairs):
    full = ROOT + path
    with open(full, encoding="utf-8", newline="") as fh:
        raw = fh.read()
    data = raw.replace("\r\n", "\n")
    for old, new in pairs:
        count = data.count(old)
        if count != 1:
            print(f"FAIL {path}: {count} matches for -> {old[:90]!r}")
            sys.exit(1)
        data = data.replace(old, new)
    with open(full, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(data)
    print(f"OK   {path}: {len(pairs)} edits")


# ── index.html ──────────────────────────────────────────────────────────
patch("index.html", [
    # 4.3 — the closing word of the approved line was missing.
    (
        '<span class="am-hero__eyebrow">{% tr "Integrated Business Growth & Transformation" '
        '"رشد و تحول یکپارچه کسب\u200cوکار" "نمو الأعمال وتحويلها المتكامل" %}</span>',
        '<span class="am-hero__eyebrow">{% tr "Integrated Business Growth & Transformation Company" '
        '"شرکت یکپارچه رشد و تحول کسب\u200cوکار" "شركة متكاملة لنمو الأعمال وتحويلها" %}</span>',
    ),
    # 6 — Persian typo repeated twice on the home page.
    (
        "در سراسخ کشورهای خلیج فارس خدمات ارائه می\u200cدهد.",
        "در سراسر کشورهای خلیج فارس خدمات ارائه می\u200cدهد.",
    ),
    (
        "و رشد در سراسخ خلیج فارس فعالیت می\u200cکند.",
        "و رشد در سراسر خلیج فارس فعالیت می\u200cکند.",
    ),
    # 5.7 — eyebrow and heading were the same words.
    (
        '            <span class="am-eyebrow">{% tr "Business Solutions" '
        '"راهکارهای کسب\u200cوکار" "حلول الأعمال" %}</span>\n'
        '            <h2 class="am-section-title am-section-title--wide">\n'
        '                {% tr "Business Solutions" "راهکارهای کسب\u200cوکار" "حلول الأعمال" %}',
        '            <span class="am-eyebrow">{% tr "Four Solutions" '
        '"چهار راهکار" "أربع حلول" %}</span>\n'
        '            <h2 class="am-section-title am-section-title--wide">\n'
        '                {% tr "Business Solutions" "راهکارهای کسب\u200cوکار" "حلول الأعمال" %}',
    ),
    (
        '            <span class="am-eyebrow">{% tr "Why AM Business" '
        '"چرا ای ام بیزینس" "لماذا إي إم بيزنس" %}</span>\n'
        '            <h2 class="am-section-title" style="margin-left:auto;margin-right:auto;">\n'
        '                {% tr "Why AM Business" "چرا ای ام بیزینس" "لماذا إي إم بيزنس" %}',
        '            <span class="am-eyebrow">{% tr "Our Principles" '
        '"اصول ما" "مبادئنا" %}</span>\n'
        '            <h2 class="am-section-title" style="margin-left:auto;margin-right:auto;">\n'
        '                {% tr "Why AM Business" "چرا ای ام بیزینس" "لماذا إي إم بيزنس" %}',
    ),
    (
        '            <span class="am-eyebrow">{% tr "Who We Work With" '
        '"با چه کسانی کار می\u200cکنیم" "مع من نعمل" %}</span>\n'
        '            <h2 class="am-section-title am-section-title--wide">\n'
        '                {% tr "Who We Work With" "با چه کسانی کار می\u200cکنیم" "مع من نعمل" %}',
        '            <span class="am-eyebrow">{% tr "Our Clients" '
        '"مشتریان ما" "عملاؤنا" %}</span>\n'
        '            <h2 class="am-section-title am-section-title--wide">\n'
        '                {% tr "Who We Work With" "با چه کسانی کار می\u200cکنیم" "مع من نعمل" %}',
    ),
    # 6 — Arabic grammar corrections (home pillars + process step).
    (
        '"البحث قبل على التوصية"',
        '"البحث قبل التوصية"',
    ),
    (
        '"الاستراتيجية قبل على التنفيذ"',
        '"الاستراتيجية قبل التنفيذ"',
    ),
    (
        '"اتجاه واضح قبل من الفعل."',
        '"اتجاه واضح قبل الفعل."',
    ),
    (
        '"اجمع التخصصات ذات الصلة حيث تخلق التكامل قيمة أكبر."',
        '"اجمع التخصصات ذات الصلة حيث يخلق التكامل قيمة أكبر."',
    ),
    (
        '{% tr "Strategize & Define" "استراتژی و تعریف" "استراتيجي وحدد" %}',
        '{% tr "Strategize & Define" "استراتژی و تعریف" "ضع الاستراتيجية وحدد" %}',
    ),
    # 6 — Persian "entering the GCC" line was missing its verb.
    (
        '"شرکت\u200cهای بین\u200cالمللی ورود به خلیج فارس"',
        '"شرکت\u200cهای بین\u200cالمللی در حال ورود به بازار خلیج فارس"',
    ),
    # 4.2 — section 09 (Selected Creative Work) must exist even before
    # approved project images arrive; it links to the Work page.
    (
        "<!-- ══════════════ 09 — WORK PREVIEW ══════════════ -->\n"
        "{% if work_items %}\n"
        '<section class="am-section am-surface-darker" id="work-preview">',
        "<!-- ══════════════ 09 — WORK PREVIEW ══════════════ -->\n"
        '<section class="am-section am-surface-darker" id="work-preview">',
    ),
    (
        "            {% endfor %}\n"
        "        </div>\n"
        "\n"
        '        <div class="am-mt-3">\n'
        '            <a href="{% url \'frontend_work\' %}" class="am-textlink">'
        '{% tr "View Work" "مشاهده نمونه\u200cکارها" "عرض الأعمال" %}</a>\n'
        "        </div>\n"
        "    </div>\n"
        "</section>\n"
        "{% endif %}",
        "            {% empty %}\n"
        '            <article class="am-work-tile am-work-tile--pending">\n'
        '                <div class="am-work-tile__placeholder">'
        '{% tr "Approved project material is published here as it is released." '
        '"مواد پروژه تأییدشده به\u200cتدریج که برای انتشار آزاد شود، اینجا منتشر می\u200cشود." '
        '"تُنشر مواد المشاريع المعتمدة هنا عند الإفراج عنها." %}'
        "</div>\n"
        "            </article>\n"
        "            {% endfor %}\n"
        "        </div>\n"
        "\n"
        '        <div class="am-mt-3">\n'
        '            <a href="{% url \'frontend_work\' %}" class="am-textlink">'
        '{% tr "View Work" "مشاهده نمونه\u200cکارها" "عرض الأعمال" %}</a>\n'
        "        </div>\n"
        "    </div>\n"
        "</section>",
    ),
    # The work section is now always rendered, so its body needs a fallback
    # subtitle target that exists even with an empty WorkItem table.
    (
        '            <p class="am-section-subtitle">\n'
        '                {% tr "A curated selection of creative and production work from AM Creative Studio." '
        '"گزیده\u200cای از آثار خلاقانه و تولیدی استودیو خلاقیت ای ام." '
        '"مجموعة مختارة من أعمال الإبداع والإنتاج من استوديو إي إم الإبداعي." %}\n'
        "            </p>",
        '            <p class="am-section-subtitle">\n'
        '                {% tr "A curated selection of creative and production work from AM Creative Studio." '
        '"گزیده\u200cای از آثار خلاقانه و تولیدی استودیو خلاقیت ای ام." '
        '"مجموعة مختارة من أعمال الإبداع والإنتاج من استوديو إي إم الإبداعي." %}\n'
        "            </p>\n"
        '            <p class="am-section-subtitle">\n'
        '                {% tr "Some engagements cannot be published for confidentiality reasons; relevant examples are shared in a qualified business discussion." '
        '"برخی همکاری\u200cها به دلایل محرمانگی قابل انتشار نیستند؛ نمونه\u200cهای مرتبط در گفتگوی تجاری واجد شرایط به اشتراک گذاشته می\u200cشود." '
        '"لا يمكن نشر بعض التعاقدات لأسباب تتعلق بالسرية؛ وتُشارك الأمثلة ذات الصلة في مناقشة أعمال مؤهلة." %}\n'
        "            </p>",
    ),
])

# ── about.html ──────────────────────────────────────────────────────────
patch("about.html", [
    # 5.7 — "Who We Are" printed twice, one above the other.
    (
        '            <div class="am-split__body">\n'
        '                <span class="am-eyebrow">{% txt "about.who_title" %}</span>\n'
        '                <h2 class="am-section-title">'
        '{% tr "Connected Around One Business Model." "پیوسته حول یک مدل کسب\u200cوکار." '
        '"مترابطة حول نموذج أعمال واحد." %}</h2>',
        '            <div class="am-split__body">\n'
        '                <span class="am-eyebrow">{% txt "about.model_eyebrow" %}</span>\n'
        '                <h2 class="am-section-title">'
        '{% tr "Connected Around One Business Model." "پیوسته حول یک مدل کسب\u200cوکار." '
        '"مترابطة حول نموذج أعمال واحد." %}</h2>',
    ),
    # 3.4 — the tag was an internal reminder, not visitor-facing copy.
    (
        '                    <li class="am-tag am-tag--gold">'
        '{% tr "Roles, not named individuals" "نقش\u200cها، نه افراد نام\u200cبرده" "أدوار لا أفراد بعينهم" %}</li>',
        '                    <li class="am-tag am-tag--gold">'
        '{% tr "One accountable leadership team" "یک تیم رهبری پاسخ\u200cگو" "فريق قيادة واحد مسؤول" %}</li>',
    ),
])

# ── contact.html ────────────────────────────────────────────────────────
patch("contact.html", [
    # 5.7 — duplicate eyebrow / heading.
    (
        '            <span class="am-eyebrow">{% txt "contact.paths_title" %}</span>',
        '            <span class="am-eyebrow">{% tr "Three Routes" "سه مسیر" "ثلاثة مسارات" %}</span>',
    ),
    # 5.3 — the dropdown options were printed a second time underneath.
    (
        '                    {% include "frontend/partials/_field.html" with field=build_form.engagement %}\n'
        '                    <p class="am-scope__text" style="font-size:12px;">'
        '{% txt "contact.build_step1" %}</p>',
        '                    {% include "frontend/partials/_field.html" with field=build_form.engagement %}',
    ),
])
