"""Generate the four approved-copy Connect PDFs (Company Profile EN/AR,
Integrated One-Pager EN/AR) into private_documents/connect/.

Content is limited to the public, approved website copy: overview, divisions,
solutions, industries, standards and how we work. No pricing, internal or
confidential material is included.

Usage::

    python manage.py make_connect_docs
"""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from core.content import get_copy

LANGS = ("en", "fa", "ar")


def tr(path, lang):
    value = get_copy(path, lang, "")
    return value if value else ""


class Command(BaseCommand):
    help = "Generate EN/AR Company Profile and Integrated One-Pager PDFs in private storage"

    def handle(self, *args, **options):
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT, TA_RIGHT
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import (KeepTogether, ListFlowable, ListItem,
                                        PageBreak, Paragraph, SimpleDocTemplate,
                                        Spacer, Table, TableStyle)
        import arabic_reshaper
        from bidi.algorithm import get_display

        font_dir = Path("/usr/share/fonts/truetype/dejavu")
        pdfmetrics.registerFont(TTFont("DejaVu", str(font_dir / "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(font_dir / "DejaVuSans-Bold.ttf")))

        PURPLE = colors.HexColor("#400A56")
        DARK = colors.HexColor("#17121A")
        GOLD = colors.HexColor("#EBCD6A")
        BRONZE = colors.HexColor("#B4751B")
        IVORY = colors.HexColor("#F8F5F0")
        MUTED = colors.HexColor("#695E6D")

        base = getSampleStyleSheet()

        def styles_for(lang):
            rtl = lang == "ar"
            align = TA_RIGHT if rtl else TA_LEFT
            return {
                "title": ParagraphStyle("t", parent=base["Title"], fontName="DejaVu-Bold",
                                        fontSize=28, leading=34, textColor=PURPLE, alignment=align),
                "sub": ParagraphStyle("s", parent=base["Normal"], fontName="DejaVu",
                                      fontSize=12, leading=18, textColor=BRONZE, alignment=align),
                "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="DejaVu-Bold",
                                     fontSize=15, leading=20, textColor=PURPLE, alignment=align,
                                     spaceBefore=12, spaceAfter=5),
                "body": ParagraphStyle("b", parent=base["Normal"], fontName="DejaVu",
                                       fontSize=10.5, leading=16.5, textColor=DARK, alignment=align),
                "bullet": ParagraphStyle("bl", parent=base["Normal"], fontName="DejaVu",
                                         fontSize=10, leading=15.5, textColor=DARK, alignment=align),
                "small": ParagraphStyle("sm", parent=base["Normal"], fontName="DejaVu",
                                        fontSize=8.5, leading=12, textColor=MUTED, alignment=align),
            }

        def shape(text, lang):
            if lang != "ar" or not text:
                return text
            try:
                return get_display(arabic_reshaper.reshape(text))
            except Exception:
                return text

        def esc(text):
            return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        def para(text, style, lang):
            return Paragraph(esc(shape(text, lang)), style)

        def bullets(items, style, lang, rtl):
            rendered = []
            for item in items:
                rendered.append(ListItem(para(str(item), style, lang), leftIndent=4))
            return ListFlowable(rendered, bulletType="bullet", start="•",
                                bulletFontName="DejaVu", bulletFontSize=8,
                                bulletColor=BRONZE, leftIndent=14 if not rtl else 0,
                                rightIndent=0 if not rtl else 14)

        def page_chrome(lang, doc_label):
            def draw(canvas, doc):
                canvas.saveState()
                canvas.setFillColor(PURPLE)
                canvas.rect(0, A4[1] - 18 * mm, A4[0], 18 * mm, stroke=0, fill=1)
                canvas.setFillColor(GOLD)
                canvas.setFont("DejaVu-Bold", 10)
                canvas.drawString(18 * mm, A4[1] - 12 * mm, "AM BUSINESS")
                canvas.setFont("DejaVu", 8)
                canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 12 * mm, doc_label)
                canvas.setFillColor(IVORY)
                canvas.rect(0, 0, A4[0], 14 * mm, stroke=0, fill=1)
                canvas.setFillColor(MUTED)
                canvas.setFont("DejaVu", 7.5)
                canvas.drawString(18 * mm, 6 * mm, "AM Business · Muscat, Sultanate of Oman · info@ambusinessintl.com · ambusinessintl.com")
                canvas.drawRightString(A4[0] - 18 * mm, 6 * mm, str(canvas.getPageNumber()))
                canvas.restoreState()
            return draw

        out_dir = Path(settings.BASE_DIR) / "private_documents" / "connect"
        out_dir.mkdir(parents=True, exist_ok=True)
        generated = []

        specs = [
            ("company-profile-en", "en", "profile"),
            ("company-profile-ar", "ar", "profile"),
            ("one-pager-en", "en", "one_pager"),
            ("one-pager-ar", "ar", "one_pager"),
        ]

        for slug, lang, doc_type in specs:
            st = styles_for(lang)
            rtl = lang == "ar"
            labels = {
                "en": {"overview": "Company Overview", "divisions": "Four Integrated Divisions",
                       "solutions": "Business Solutions", "industries": "Selected Industry Focus",
                       "standards": "Our Standard", "commit": "How AM Business Works",
                       "footnote": "Generated from approved website copy (Rev 1.4). Contains no pricing or confidential information."},
                "ar": {"overview": "نظرة عامة على الشركة", "divisions": "أربعة أقسام متكاملة",
                       "solutions": "حلول الأعمال", "industries": "التركيز القطاعي المختار",
                       "standards": "معيارنا", "commit": "كيف تعمل إي إم بيزنس",
                       "footnote": "أُعدّ من المحتوى المعتمد للموقع (المراجعة 1.4). لا يحتوي على أسعار أو معلومات سرية."},
            }[lang]

            story = []
            story.append(Spacer(1, 14 * mm))
            story.append(para(tr("about.hero_eyebrow", lang), st["sub"], lang))
            story.append(Spacer(1, 3 * mm))
            story.append(para(tr("about.hero_title", lang), st["title"], lang))
            story.append(Spacer(1, 4 * mm))
            story.append(para(tr("about.hero_tagline", lang), st["sub"], lang))
            story.append(Spacer(1, 8 * mm))

            if doc_type == "profile":
                story.append(para(labels["overview"], st["h2"], lang))
                story.append(para(tr("about.hero_p1", lang), st["body"], lang))
                story.append(Spacer(1, 2 * mm))
                story.append(para(tr("about.hero_p2", lang), st["body"], lang))
                story.append(Spacer(1, 2 * mm))
                story.append(para(tr("about.who_p1", lang), st["body"], lang))
                story.append(Spacer(1, 2 * mm))
                story.append(para(tr("about.who_p2", lang), st["body"], lang))
                story.append(Spacer(1, 4 * mm))

                story.append(para(labels["commit"], st["h2"], lang))
                for path in ("about.model_eyebrow", "about.who_p3", "about.delivery_p1", "about.delivery_p2"):
                    story.append(para(tr(path, lang), st["body"], lang))
                    story.append(Spacer(1, 2 * mm))

                story.append(para(labels["divisions"], st["h2"], lang))
                divisions = get_copy("about.org_divisions", lang) or []
                for division in divisions:
                    story.append(Paragraph(f"<b>{esc(shape(division['name'], lang))}</b>", st["body"]))
                    story.append(bullets(division.get("items", []), st["bullet"], lang, rtl))
                    story.append(Spacer(1, 2 * mm))

                story.append(para(labels["solutions"], st["h2"], lang))
                solutions = get_copy("solutions.solutions", lang) or []
                for sol in solutions:
                    name = sol.get("name", "")
                    tagline = sol.get("tagline", "")
                    intro = sol.get("intro", "")
                    story.append(Paragraph(f"<b>{esc(shape(name, lang))}</b> — {esc(shape(tagline, lang))}", st["body"]))
                    story.append(para(intro, st["body"], lang))
                    story.append(Spacer(1, 2 * mm))

                story.append(para(labels["industries"], st["h2"], lang))
                industries = [item["name"] for item in (get_copy("about.industries_items", lang) or [])]
                story.append(bullets(industries, st["bullet"], lang, rtl))
                story.append(Spacer(1, 4 * mm))

                story.append(para(labels["standards"], st["h2"], lang))
                story.append(bullets(get_copy("about.standards_items", lang) or [], st["bullet"], lang, rtl))
            else:
                # Integrated One-Pager: concise single page overview
                story.append(para(labels["overview"], st["h2"], lang))
                story.append(para(tr("about.hero_p1", lang), st["body"], lang))
                story.append(Spacer(1, 2 * mm))
                story.append(para(tr("about.hero_p2", lang), st["body"], lang))
                story.append(Spacer(1, 3 * mm))
                story.append(para(labels["divisions"], st["h2"], lang))
                divisions = get_copy("about.org_divisions", lang) or []
                for division in divisions:
                    story.append(bullets([division["name"]], st["bullet"], lang, rtl))
                story.append(Spacer(1, 2 * mm))
                story.append(para(labels["solutions"], st["h2"], lang))
                solutions = get_copy("solutions.solutions", lang) or []
                for sol in solutions:
                    story.append(Paragraph(
                        f"<b>{esc(shape(sol.get('name', ''), lang))}</b> — {esc(shape(sol.get('tagline', ''), lang))}",
                        st["bullet"]))
                story.append(Spacer(1, 2 * mm))
                story.append(para(labels["standards"], st["h2"], lang))
                story.append(bullets(get_copy("about.standards_items", lang) or [], st["bullet"], lang, rtl))
                story.append(Spacer(1, 2 * mm))
                story.append(para(tr("about.closing_p2", lang), st["body"], lang))

            story.append(Spacer(1, 8 * mm))
            story.append(para(labels["footnote"], st["small"], lang))

            path = out_dir / f"{slug}.pdf"
            doc = SimpleDocTemplate(
                str(path), pagesize=A4,
                leftMargin=18 * mm, rightMargin=18 * mm,
                topMargin=24 * mm, bottomMargin=20 * mm,
                title="AM Business — " + ("Company Profile" if doc_type == "profile" else "Integrated One-Pager"),
                author="AM Business",
            )
            label = f"{'Company Profile' if doc_type == 'profile' else 'Integrated One-Pager'} · {lang.upper()}"
            doc.build(story, onFirstPage=page_chrome(lang, label), onLaterPages=page_chrome(lang, label))
            generated.append(str(path))

        self.stdout.write(self.style.SUCCESS(
            "Generated " + ", ".join(Path(p).name for p in generated)
        ))
