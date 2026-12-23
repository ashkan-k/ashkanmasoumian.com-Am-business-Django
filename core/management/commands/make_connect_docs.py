"""Generate the four Connect PDFs (Company Profile EN/AR, Integrated One-Pager EN/AR).

The 16-page Company Profiles and aligned one-pagers are compiled only from
the public, approved website copy in core/content.py: overview, divisions,
solutions, industries, standards and how we work. No pricing, internal or
confidential material is included.

These generated files replace the earlier placeholder PDFs and must still be
reviewed and formally approved by management before being treated as the
official printed Company Profile.

Usage::

    python manage.py make_connect_docs
"""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from core.content import get_copy

LANGS = ("en", "ar")


def tr(path, lang):
    value = get_copy(path, lang, "")
    if not value:
        value = get_copy(path, "en", "")
    return value or ""


class Command(BaseCommand):
    help = "Generate EN/AR 16-page Company Profiles and 1-page One-Pagers in private storage"

    def handle(self, *args, **options):
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas as pdfcanvas
        from reportlab.platypus import Paragraph
        import arabic_reshaper
        from bidi.algorithm import get_display

        font_dir = Path("/usr/share/fonts/truetype/dejavu")
        for name, filename in (("DejaVu", "DejaVuSans.ttf"), ("DejaVu-Bold", "DejaVuSans-Bold.ttf")):
            path = font_dir / filename
            if not path.exists():
                raise CommandError(f"Font not found: {path}")
            pdfmetrics.registerFont(TTFont(name, str(path)))

        PURPLE = colors.HexColor("#400A56")
        PURPLE_DARK = colors.HexColor("#24082F")
        DARK = colors.HexColor("#221B25")
        GOLD = colors.HexColor("#EBCD6A")
        BRONZE = colors.HexColor("#B4751B")
        IVORY = colors.HexColor("#F8F5F0")
        WHITE = colors.HexColor("#FFFFFF")
        MUTED = colors.HexColor("#5B515F")
        BORDER = colors.HexColor("#DFD6E2")

        W, H = A4
        MARGIN_X = 42
        CONTENT_W = W - 2 * MARGIN_X
        TOP_Y = H - 78
        BOTTOM_Y = 68

        def shape(text, lang):
            text = "" if text is None else str(text)
            if lang != "ar" or not text:
                return text
            try:
                return get_display(arabic_reshaper.reshape(text))
            except Exception:
                return text

        def esc(text):
            return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        def style(name, lang, size, leading, color=DARK, bold=False, align=None, space=0):
            rtl = lang == "ar"
            if align is None:
                align = TA_RIGHT if rtl else TA_LEFT
            return ParagraphStyle(
                name, fontName="DejaVu-Bold" if bold else "DejaVu",
                fontSize=size, leading=leading, textColor=color, alignment=align,
                spaceAfter=space, wordWrap="CJK",
            )

        def style_set(lang):
            return {
                "h1": style("h1", lang, 25, 31, PURPLE, True),
                "h2": style("h2", lang, 15.5, 20, PURPLE, True),
                "h3": style("h3", lang, 11.5, 16, PURPLE, True),
                "body": style("body", lang, 10.2, 15.6, DARK),
                "small": style("small", lang, 8.8, 12.8, MUTED),
                "tiny": style("tiny", lang, 7.6, 10.5, MUTED),
                "bullet": style("bullet", lang, 9.7, 14.2, DARK),
                "label": style("label", lang, 8.2, 11, BRONZE, True),
                "tag": style("tag", lang, 10.5, 15, BRONZE, True),
                "white_title": style("wt", lang, 34, 40, GOLD, True),
                "white_sub": style("ws", lang, 13, 20, WHITE),
                "white_body": style("wb", lang, 10.5, 16, colors.HexColor("#EFE9F2")),
            }

        def para(text, pstyle, lang):
            return Paragraph(esc(shape(text, lang)), pstyle)

        def draw_rtl_para(c, text, pstyle, x, y, width):
            # Wrap logical Arabic words first, then shape/bidi each visual line,
            # because reportlab's line breaker splits already-reversed strings.
            lines = []
            for raw_block in str(text).split("\n"):
                words = raw_block.split()
                if not words:
                    lines.append("")
                    continue
                current = []
                for word in words:
                    trial = " ".join(current + [word])
                    if current and pdfmetrics.stringWidth(
                        shape(trial, "ar"), pstyle.fontName, pstyle.fontSize
                    ) > width:
                        lines.append(" ".join(current))
                        current = [word]
                    else:
                        current.append(word)
                if current:
                    lines.append(" ".join(current))
            c.setFont(pstyle.fontName, pstyle.fontSize)
            c.setFillColor(pstyle.textColor)
            baseline = y - pstyle.fontSize
            for line in lines:
                if line:
                    c.drawRightString(x + width, baseline, shape(line, "ar"))
                baseline -= pstyle.leading
            return y - len(lines) * pstyle.leading

        def draw_para(c, text, pstyle, x, y, width):
            if not text:
                return y
            if lang_current == "ar":
                return draw_rtl_para(c, text, pstyle, x, y, width)
            p = para(text, pstyle, lang_current)
            _, h = p.wrap(width, 2000)
            p.drawOn(c, x, y - h)
            return y - h

        def draw_bullet(c, text, pstyle, x, y, width, rtl):
            # Gold square marker + wrapped text.
            indent = 15
            marker = 4.5
            if rtl:
                c.setFillColor(BRONZE)
                c.rect(x + width - marker, y - 8.5, marker, marker, stroke=0, fill=1)
                ny = draw_para(c, text, pstyle, x, y, width - indent)
            else:
                c.setFillColor(BRONZE)
                c.rect(x + 2, y - 8.5, marker, marker, stroke=0, fill=1)
                ny = draw_para(c, text, pstyle, x + indent, y, width - indent)
            return ny - 4

        def draw_section_title(c, text, st, y, lang, x=MARGIN_X, width=CONTENT_W, rule=True):
            y = draw_para(c, text, st["h2"], x, y, width)
            if rule:
                c.setStrokeColor(GOLD)
                c.setLineWidth(2)
                y -= 7
                if lang == "ar":
                    c.line(x + width - 46, y, x + width, y)
                else:
                    c.line(x, y, x + 46, y)
                y -= 9
            return y

        def draw_card(c, x, y, w, h, fill=WHITE, border=BORDER):
            c.setFillColor(fill)
            c.setStrokeColor(border)
            c.setLineWidth(0.8)
            c.roundRect(x, y - h, w, h, 10, stroke=1, fill=1)
            return y - h

        def header_footer(c, lang, doc_label, page_no, total_pages):
            rtl = lang == "ar"
            c.setFillColor(PURPLE)
            c.rect(0, H - 54, W, 54, stroke=0, fill=1)
            c.setFillColor(GOLD)
            c.setFont("DejaVu-Bold", 11)
            if rtl:
                c.drawRightString(W - MARGIN_X, H - 33, "AM BUSINESS")
                c.setFont("DejaVu", 8.2)
                c.drawString(MARGIN_X, H - 33, shape(doc_label, lang))
            else:
                c.drawString(MARGIN_X, H - 33, "AM BUSINESS")
                c.setFont("DejaVu", 8.2)
                c.drawRightString(W - MARGIN_X, H - 33, doc_label)
            c.setFillColor(IVORY)
            c.rect(0, 0, W, 44, stroke=0, fill=1)
            c.setStrokeColor(BORDER)
            c.setLineWidth(0.5)
            c.line(0, 44, W, 44)
            c.setFillColor(MUTED)
            c.setFont("DejaVu", 7.2)
            contact = shape("AM Business · Muscat, Sultanate of Oman · info@ambusinessintl.com · ambusinessintl.com", lang)
            if rtl:
                c.drawRightString(W - MARGIN_X, 18, contact)
                c.drawString(MARGIN_X, 18, f"{page_no} / {total_pages}")
            else:
                c.drawString(MARGIN_X, 18, contact)
                c.drawRightString(W - MARGIN_X, 18, f"{page_no} / {total_pages}")

        # ── Page builders ────────────────────────────────────────────────
        def cover(c, lang, doc_type):
            rtl = lang == "ar"
            st = style_set(lang)
            c.setFillColor(PURPLE_DARK)
            c.rect(0, 0, W, H, stroke=0, fill=1)
            c.setFillColor(PURPLE)
            c.rect(0, 0, W * 0.58, H, stroke=0, fill=1)
            c.setStrokeColor(GOLD)
            c.setLineWidth(1.2)
            c.rect(36, 36, W - 72, H - 72, stroke=1, fill=0)
            c.setFillColor(GOLD)
            c.setFont("DejaVu-Bold", 15)
            if rtl:
                c.drawRightString(W - 64, H - 104, "AM BUSINESS")
            else:
                c.drawString(64, H - 104, "AM BUSINESS")
            c.setStrokeColor(GOLD)
            c.setLineWidth(2)
            if rtl:
                c.line(W - 112, H - 118, W - 64, H - 118)
            else:
                c.line(64, H - 118, 112, H - 118)

            if doc_type == "profile":
                title = "Company Profile" if lang == "en" else "ملف الشركة"
            else:
                title = "Integrated One-Pager" if lang == "en" else "نبذة متكاملة في صفحة"
            y = H - 210
            y = draw_para(c, title, st["white_title"], 64, y, W - 128)
            y -= 12
            y = draw_para(c, tr("home.hero_title", lang), st["white_sub"], 64, y, W - 128)
            y -= 18
            y = draw_para(c, tr("about.hero_p1", lang), st["white_body"], 64, y, W - 160)
            y -= 10
            y = draw_para(c, tr("about.hero_p2", lang), st["white_body"], 64, y, W - 160)
            y -= 28
            c.setFillColor(GOLD)
            c.setFont("DejaVu-Bold", 11)
            tag = shape("Oman-Based. GCC-Focused. · From Vision to Success.", lang)
            if rtl:
                c.drawRightString(W - 64, y, tag)
            else:
                c.drawString(64, y, tag)
            c.setFillColor(colors.HexColor("#CFC2D6"))
            c.setFont("DejaVu", 8)
            note = shape(
                "Generated from approved public website copy · Rev 1.5" if lang == "en"
                else "أُعِدّ من المحتوى العام المعتمد للموقع · المراجعة 1.5",
                lang,
            )
            if rtl:
                c.drawRightString(W - 64, 58, note)
            else:
                c.drawString(64, 58, note)
            c.showPage()

        def page_about(c, lang):
            st = style_set(lang)
            y = TOP_Y
            y = draw_section_title(c, tr("about.hero_title", lang), st, y, lang)
            for key in ("about.hero_p1", "about.hero_p2", "about.who_p1", "about.who_p2"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 10
            y -= 4
            y = draw_section_title(c, tr("about.role_title", lang), st, y, lang)
            for key in ("about.role_p1", "about.who_p3"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 10
            return y

        def page_role(c, lang):
            st = style_set(lang)
            y = TOP_Y
            y = draw_section_title(c, tr("about.role_title", lang), st, y, lang)
            for key in ("about.role_p1", "about.role_p2"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 10
            y -= 4
            y = draw_section_title(c, tr("services.hero_title", lang), st, y, lang)
            for key in ("services.hero_p1", "services.hero_p2"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 10
            y -= 4
            y = draw_section_title(c, tr("about.delivery_title", lang), st, y, lang)
            for key in ("about.delivery_p1", "about.delivery_note"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 8
            return y

        def page_vision(c, lang):
            st = style_set(lang)
            y = TOP_Y
            y = draw_section_title(c, tr("about.vm_vision_label", lang), st, y, lang)
            y = draw_para(c, tr("about.vm_vision", lang), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 16
            y = draw_section_title(c, tr("about.vm_mission_label", lang), st, y, lang)
            y = draw_para(c, tr("about.vm_mission", lang), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 18
            y = draw_section_title(c, tr("about.standards_title", lang), st, y, lang)
            rtl = lang == "ar"
            for item in get_copy("about.standards_items", lang) or []:
                y = draw_bullet(c, item, st["bullet"], MARGIN_X, y, CONTENT_W, rtl)
            y -= 6
            y = draw_para(c, tr("about.standards_note", lang), st["body"], MARGIN_X, y, CONTENT_W)
            return y

        def page_org(c, lang):
            st = style_set(lang)
            rtl = lang == "ar"
            y = TOP_Y
            y = draw_section_title(c, tr("about.org_title", lang), st, y, lang)
            y = draw_para(c, tr("about.org_intro", lang), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 12
            divisions = get_copy("about.org_divisions", lang) or []
            gap = 13
            card_w = (CONTENT_W - gap) / 2
            card_h = 150
            for idx, division in enumerate(divisions):
                col = idx % 2
                row = idx // 2
                x = MARGIN_X + col * (card_w + gap)
                top = y - row * (card_h + gap)
                draw_card(c, x, top, card_w, card_h, fill=WHITE, border=BORDER)
                c.setFillColor(PURPLE)
                c.roundRect(x, top - card_h, card_w, 5, 2, stroke=0, fill=1)
                tx = x + 13
                tw = card_w - 26
                ty = top - 18
                ty = draw_para(c, division.get("name", ""), st["h3"], tx, ty, tw)
                ty -= 8
                for item in division.get("items", []) or []:
                    ty = draw_bullet(c, item, st["small"], tx, ty, tw, rtl)
            y = y - 2 * card_h - gap - 8
            y = draw_para(c, tr("about.org_head_label", lang), st["label"], MARGIN_X, y, CONTENT_W)
            y -= 4
            y = draw_para(c, tr("about.org_head_desc", lang), st["small"], MARGIN_X, y, CONTENT_W)
            return y

        def division_page(c, lang, key):
            st = style_set(lang)
            rtl = lang == "ar"
            divisions = get_copy("services.divisions", lang) or []
            div = next((d for d in divisions if d.get("key") == key), None)
            if not div:
                return TOP_Y
            y = TOP_Y
            c.setFillColor(PURPLE)
            c.roundRect(MARGIN_X, y - 26, 40, 26, 5, stroke=0, fill=1)
            c.setFillColor(GOLD)
            c.setFont("DejaVu-Bold", 12)
            if rtl:
                c.drawCentredString(MARGIN_X + 20, y - 18, div.get("num", ""))
            else:
                c.drawCentredString(MARGIN_X + 20, y - 18, div.get("num", ""))
            y -= 40
            y = draw_para(c, div.get("name", ""), st["h1"], MARGIN_X, y, CONTENT_W)
            y -= 4
            y = draw_para(c, div.get("title", ""), st["tag"], MARGIN_X, y, CONTENT_W)
            y -= 12
            y = draw_para(c, div.get("intro", ""), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 14
            for group in div.get("groups", []) or []:
                y = draw_section_title(c, group.get("name", ""), st, y, lang, rule=False)
                y -= 2
                raw_items = group.get("items", "") or []
                if isinstance(raw_items, str):
                    raw_items = [part.strip() for part in raw_items.split(";") if part.strip()]
                for item in raw_items:
                    y = draw_bullet(c, item, st["bullet"], MARGIN_X, y, CONTENT_W, rtl)
                y -= 8
            note = div.get("note")
            if note:
                y -= 4
                y = draw_para(c, note, st["small"], MARGIN_X, y, CONTENT_W)
            return y

        def page_solutions_overview(c, lang):
            st = style_set(lang)
            rtl = lang == "ar"
            y = TOP_Y
            y = draw_section_title(c, tr("solutions.hero_title", lang), st, y, lang)
            for key in ("solutions.hero_p1", "solutions.hero_p2"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 10
            y -= 6
            y = draw_section_title(c, tr("solutions.situations_title", lang), st, y, lang)
            for situation in get_copy("solutions.situations", lang) or []:
                line = situation.get("line", "")
                solution = situation.get("solution", "")
                detail = situation.get("detail", "")
                y = draw_bullet(c, f"{line} — {solution}", st["bullet"], MARGIN_X, y, CONTENT_W, rtl)
                y = draw_para(c, detail, st["small"], MARGIN_X + (0 if rtl else 15), y, CONTENT_W - 15)
                y -= 8
            y -= 8
            y = draw_section_title(c, tr("solutions.recommend_title", lang), st, y, lang)
            y = draw_para(c, tr("solutions.recommend_intro", lang), st["body"], MARGIN_X, y, CONTENT_W)
            return y

        def solution_block(c, lang, sol, y):
            st = style_set(lang)
            rtl = lang == "ar"
            y = draw_para(c, f"{sol.get('num', '')} · {sol.get('name', '')}", st["h2"], MARGIN_X, y, CONTENT_W)
            y -= 3
            y = draw_para(c, sol.get("tagline", ""), st["tag"], MARGIN_X, y, CONTENT_W)
            y -= 5
            y = draw_para(c, sol.get("intro", ""), st["small"], MARGIN_X, y, CONTENT_W)
            y -= 7
            signals = sol.get("signals", []) or []
            if signals:
                y = draw_para(c, "Signals" if lang == "en" else "المؤشرات", st["label"], MARGIN_X, y, CONTENT_W)
                y -= 2
                for item in signals:
                    y = draw_bullet(c, item, st["small"], MARGIN_X, y, CONTENT_W, rtl)
                y -= 4
            flow = sol.get("flow", []) or []
            if flow:
                arrow = " ← " if rtl else " → "
                y = draw_para(c, arrow.join(flow), st["small"], MARGIN_X, y, CONTENT_W)
                y -= 5
            caps = sol.get("caps", []) or []
            if caps:
                label = "Core capabilities" if lang == "en" else "القدرات الأساسية"
                y = draw_para(c, f"{label}: " + " · ".join(caps), st["small"], MARGIN_X, y, CONTENT_W)
            return y

        def solutions_detail_page(c, lang, keys):
            st = style_set(lang)
            y = TOP_Y
            solutions = get_copy("solutions.solutions", lang) or []
            for i, key in enumerate(keys):
                sol = next((s for s in solutions if s.get("key") == key), None)
                if not sol:
                    continue
                y = solution_block(c, lang, sol, y)
                if i == 0:
                    y -= 12
                    c.setStrokeColor(BORDER)
                    c.setLineWidth(0.7)
                    c.line(MARGIN_X, y, MARGIN_X + CONTENT_W, y)
                    y -= 14
            return y

        def page_delivery(c, lang):
            st = style_set(lang)
            rtl = lang == "ar"
            y = TOP_Y
            y = draw_section_title(c, tr("about.delivery_title", lang), st, y, lang)
            for key in ("about.delivery_p1", "about.delivery_p2", "about.delivery_note"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 8
            y -= 8
            flow = get_copy("about.delivery_flow", lang) or []
            if flow:
                arrow = " ← " if rtl else " → "
                y = draw_para(c, arrow.join(flow), st["tag"], MARGIN_X, y, CONTENT_W)
                y -= 16
            y = draw_section_title(c, tr("solutions.recommend_title", lang), st, y, lang)
            for key in ("solutions.recommend_intro", "solutions.recommend_p2"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 8
            y -= 6
            for step in get_copy("solutions.recommend_steps", lang) or []:
                y = draw_para(c, f"{step.get('num', '')}  {step.get('name', '')}", st["h3"], MARGIN_X, y, CONTENT_W)
                y -= 1
                y = draw_para(c, step.get("text", ""), st["small"], MARGIN_X, y, CONTENT_W)
                y -= 7
            return y

        def page_gcc(c, lang):
            st = style_set(lang)
            rtl = lang == "ar"
            y = TOP_Y
            y = draw_section_title(c, tr("about.gcc_title", lang), st, y, lang)
            for key in ("about.gcc_p1", "about.gcc_p2"):
                y = draw_para(c, tr(key, lang), st["body"], MARGIN_X, y, CONTENT_W)
                y -= 10
            y = draw_para(c, tr("about.hero_line", lang), st["tag"], MARGIN_X, y, CONTENT_W)
            y -= 18
            y = draw_section_title(c, tr("about.industries_title", lang), st, y, lang)
            for item in get_copy("about.industries_items", lang) or []:
                y = draw_bullet(c, item.get("name", ""), st["bullet"], MARGIN_X, y, CONTENT_W, rtl)
            y -= 6
            y = draw_para(c, tr("about.industries_note", lang), st["small"], MARGIN_X, y, CONTENT_W)
            return y

        def page_engagement(c, lang):
            st = style_set(lang)
            y = TOP_Y
            y = draw_section_title(c, tr("services.engagement_title", lang), st, y, lang)
            for item in get_copy("services.engagement_items", lang) or []:
                y = draw_para(c, item.get("name", ""), st["h3"], MARGIN_X, y, CONTENT_W)
                y -= 1
                y = draw_para(c, item.get("text", ""), st["small"], MARGIN_X, y, CONTENT_W)
                y -= 8
            y = draw_para(c, tr("services.engagement_note", lang), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 16
            y = draw_section_title(c, tr("connect.policy_title", lang), st, y, lang)
            y = draw_para(c, tr("connect.policy_text", lang), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 12
            y = draw_para(c, tr("about.standards_note", lang), st["body"], MARGIN_X, y, CONTENT_W)
            return y

        def page_contact(c, lang):
            st = style_set(lang)
            rtl = lang == "ar"
            y = TOP_Y
            y = draw_section_title(c, tr("contact.closing_title", lang), st, y, lang)
            y = draw_para(c, tr("contact.closing_text", lang), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 16
            y = draw_section_title(c, tr("contact.next_title", lang), st, y, lang)
            for step in get_copy("contact.next_steps", lang) or []:
                y = draw_para(c, f"{step.get('num', '')}  {step.get('name', '')}", st["h3"], MARGIN_X, y, CONTENT_W)
                y -= 1
                y = draw_para(c, step.get("text", ""), st["small"], MARGIN_X, y, CONTENT_W)
                y -= 7
            y -= 10
            y = draw_section_title(c, tr("about.cta_title", lang), st, y, lang)
            y = draw_para(c, tr("about.cta_text", lang), st["body"], MARGIN_X, y, CONTENT_W)
            y -= 16
            box_h = 116
            draw_card(c, MARGIN_X, y, CONTENT_W, box_h, fill=PURPLE, border=PURPLE)
            tx = MARGIN_X + 16
            tw = CONTENT_W - 32
            ty = y - 16
            c.setFillColor(GOLD)
            c.setFont("DejaVu-Bold", 10)
            label = "AM Business · Muscat, Sultanate of Oman" if lang == "en" else "إي إم بيزنس · مسقط، سلطنة عُمان"
            c.drawString(tx, ty, shape(label, lang)) if not rtl else c.drawRightString(tx + tw, ty, shape(label, lang))
            ty -= 15
            c.setFillColor(WHITE)
            c.setFont("DejaVu", 9.3)
            lines = [
                "info@ambusinessintl.com  ·  www.ambusinessintl.com",
                "+968 94 749 749 (Phone / WhatsApp)  ·  @ambusinessintl",
            ]
            for line in lines:
                if rtl:
                    c.drawRightString(tx + tw, ty, shape(line, lang))
                else:
                    c.drawString(tx, ty, line)
                ty -= 14
            ty -= 4
            c.setFillColor(colors.HexColor("#EBCD6A"))
            c.setFont("DejaVu", 7.6)
            note = (
                "Public contact channels only · no pricing or confidential information in this document."
                if lang == "en" else "قنوات تواصل عامة فقط · لا أسعار أو معلومات سرية في هذه الوثيقة."
            )
            if rtl:
                c.drawRightString(tx + tw, ty, shape(note, lang))
            else:
                c.drawString(tx, ty, note)
            y = y - box_h
            return y

        def one_pager(c, lang):
            st = style_set(lang)
            rtl = lang == "ar"
            c.setFillColor(IVORY)
            c.rect(0, 0, W, H, stroke=0, fill=1)
            c.setFillColor(PURPLE)
            c.rect(0, H - 140, W, 140, stroke=0, fill=1)
            c.setFillColor(GOLD)
            c.setFont("DejaVu-Bold", 12)
            if rtl:
                c.drawRightString(W - MARGIN_X, H - 42, "AM BUSINESS")
            else:
                c.drawString(MARGIN_X, H - 42, "AM BUSINESS")
            title = "Integrated One-Pager" if lang == "en" else "نبذة متكاملة في صفحة"
            c.setFillColor(WHITE)
            c.setFont("DejaVu-Bold", 21)
            if rtl:
                c.drawRightString(W - MARGIN_X, H - 78, shape(title, lang))
            else:
                c.drawString(MARGIN_X, H - 78, title)
            c.setFillColor(GOLD)
            c.setFont("DejaVu", 10.5)
            tag = shape(tr("about.hero_line", lang), lang)
            if rtl:
                c.drawRightString(W - MARGIN_X, H - 104, tag)
            else:
                c.drawString(MARGIN_X, H - 104, tag)

            y = H - 168
            y = draw_para(c, tr("about.hero_p1", lang), st["small"], MARGIN_X, y, CONTENT_W)
            y -= 14
            c.setStrokeColor(GOLD)
            c.setLineWidth(1)
            c.line(MARGIN_X, y, MARGIN_X + CONTENT_W, y)
            y -= 16

            # Divisions — two columns
            y = draw_para(c, tr("about.org_title", lang), st["h3"], MARGIN_X, y, CONTENT_W)
            y -= 6
            divisions = get_copy("about.org_divisions", lang) or []
            col_gap = 16
            col_w = (CONTENT_W - col_gap) / 2
            start_y = y
            for idx, division in enumerate(divisions):
                col = idx % 2
                row = idx // 2
                x = MARGIN_X + col * (col_w + col_gap)
                top = start_y - row * 64
                c.setFillColor(PURPLE)
                c.rect(x, top - 4, 3, 46, stroke=0, fill=1)
                ty = draw_para(c, division.get("name", ""), style("d", lang, 9.6, 12.5, PURPLE, True), x + 9, top, col_w - 12)
                ty -= 2
                draw_para(c, " · ".join(division.get("items", []) or []), style("di", lang, 7.8, 10.8, DARK), x + 9, ty, col_w - 12)
            y = start_y - 2 * 64 - 8
            c.setStrokeColor(BORDER)
            c.line(MARGIN_X, y, MARGIN_X + CONTENT_W, y)
            y -= 14

            # Solutions 2x2
            y = draw_para(c, tr("solutions.hero_title", lang), st["h3"], MARGIN_X, y, CONTENT_W)
            y -= 6
            solutions = get_copy("solutions.solutions", lang) or []
            start_y = y
            for idx, sol in enumerate(solutions):
                col = idx % 2
                row = idx // 2
                x = MARGIN_X + col * (col_w + col_gap)
                top = start_y - row * 46
                ty = draw_para(c, f"{sol.get('name', '')} — {sol.get('tagline', '')}", style("s", lang, 8.8, 11.8, PURPLE, True), x, top, col_w)
                ty -= 1
                draw_para(c, sol.get("intro", ""), style("si", lang, 7.4, 10, DARK), x, ty, col_w)
            y = start_y - 2 * 46 - 6
            c.setStrokeColor(BORDER)
            c.line(MARGIN_X, y, MARGIN_X + CONTENT_W, y)
            y -= 14

            y = draw_para(c, tr("about.industries_title", lang) + ": " + " · ".join(
                item.get("name", "") for item in (get_copy("about.industries_items", lang) or [])), st["tiny"], MARGIN_X, y, CONTENT_W)
            y -= 10
            y = draw_para(c, tr("about.standards_title", lang) + " " + " · ".join(
                get_copy("about.standards_items", lang) or []), st["tiny"], MARGIN_X, y, CONTENT_W)
            y -= 16

            box_h = 66
            draw_card(c, MARGIN_X, min(y, BOTTOM_Y + 86 + box_h), CONTENT_W, box_h, fill=PURPLE, border=PURPLE)
            box_top = min(y, BOTTOM_Y + 86 + box_h)
            c.setFillColor(GOLD)
            c.setFont("DejaVu-Bold", 9)
            label = tr("about.cta_title", lang)
            if rtl:
                c.drawRightString(MARGIN_X + CONTENT_W - 14, box_top - 20, shape(label, lang))
            else:
                c.drawString(MARGIN_X + 14, box_top - 20, label)
            c.setFillColor(WHITE)
            c.setFont("DejaVu", 8.5)
            line = shape("info@ambusinessintl.com · www.ambusinessintl.com · +968 94 749 749 · @ambusinessintl", lang)
            if rtl:
                c.drawRightString(MARGIN_X + CONTENT_W - 14, box_top - 40, line)
            else:
                c.drawString(MARGIN_X + 14, box_top - 40, line)
            c.setFillColor(MUTED)
            c.setFont("DejaVu", 7.2)
            footnote = "REV 1.5 · Generated from approved public website copy"
            if rtl:
                c.drawRightString(MARGIN_X + CONTENT_W, 26, shape("REV 1.5 · أُعد من المحتوى العام المعتمد للموقع", lang))
            else:
                c.drawString(MARGIN_X, 26, footnote)
            c.showPage()

        out_dir = Path(settings.BASE_DIR) / "private_documents" / "connect"
        out_dir.mkdir(parents=True, exist_ok=True)
        generated = []

        pages = [
            ("about", page_about),
            ("role", page_role),
            ("vision", page_vision),
            ("organization", page_org),
            ("division-strategy", lambda c, l: division_page(c, l, "strategy")),
            ("division-creative", lambda c, l: division_page(c, l, "creative")),
            ("division-marketing", lambda c, l: division_page(c, l, "marketing")),
            ("division-digital", lambda c, l: division_page(c, l, "digital")),
            ("solutions-overview", page_solutions_overview),
            ("solutions-launch-boost", lambda c, l: solutions_detail_page(c, l, ("launch", "boost"))),
            ("solutions-next-icon", lambda c, l: solutions_detail_page(c, l, ("next", "icon"))),
            ("delivery", page_delivery),
            ("gcc-industries", page_gcc),
            ("engagement-policy", page_engagement),
            ("contact", page_contact),
        ]
        # Cover + 15 content pages = 16 pages.

        for slug, lang in ((s for s in (("company-profile-en", "en"), ("company-profile-ar", "ar")))):
            lang_current = lang
            path = out_dir / f"{slug}.pdf"
            c = pdfcanvas.Canvas(str(path), pagesize=A4)
            c.setTitle("AM Business — Company Profile" + (" (AR)" if lang == "ar" else ""))
            c.setAuthor("AM Business")
            c.setSubject("Generated from approved public website copy (Rev 1.5)")
            total = 16
            label = "Company Profile · AR" if lang == "ar" else "Company Profile · EN"
            cover(c, lang, "profile")
            drawn = 1
            for idx, (name, builder) in enumerate(pages, start=2):
                c.setFillColor(IVORY)
                c.rect(0, 0, W, H, stroke=0, fill=1)
                y_end = builder(c, lang)
                if y_end < BOTTOM_Y - 6:
                    raise CommandError(f"Page overflow in {slug} page {idx} ({name}): y={y_end:.1f} < {BOTTOM_Y}")
                header_footer(c, lang, label, idx, total)
                c.showPage()
                drawn += 1
            if drawn != total:
                raise CommandError(f"{slug}: expected {total} pages, got {drawn}")
            c.save()
            generated.append(str(path))

        for slug, lang in (("one-pager-en", "en"), ("one-pager-ar", "ar")):
            lang_current = lang
            path = out_dir / f"{slug}.pdf"
            c = pdfcanvas.Canvas(str(path), pagesize=A4)
            c.setTitle("AM Business — Integrated One-Pager" + (" (AR)" if lang == "ar" else ""))
            c.setAuthor("AM Business")
            c.setSubject("Generated from approved public website copy (Rev 1.5)")
            one_pager(c, lang)
            # one_pager() calls showPage() once, so the canvas has exactly 1 page.
            c.save()
            generated.append(str(path))

        self.stdout.write(self.style.SUCCESS(
            "Generated " + ", ".join(Path(p).name for p in generated)
        ))
