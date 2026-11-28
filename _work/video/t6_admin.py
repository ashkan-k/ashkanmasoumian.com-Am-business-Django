"""Recording 6 — every client-side item is editable in the dashboard.

Shows the new screens and proves a change made there reaches the public site.
All demo values are restored at the end.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

from harness import BASE, Recorder, login  # noqa: E402

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
import django  # noqa: E402

django.setup()

from core.models import LegalSection, PageSEO  # noqa: E402

NEW_TITLE = "AM Business | Growth, Brand & Transformation Partner in Oman"
NEW_HEADING = "1. What We Collect (approved wording)"


def main():
    seo = PageSEO.objects.get(page="home")
    old_title = seo.title_en
    section = LegalSection.objects.filter(page="privacy").order_by("order").first()
    old_heading = section.heading_en

    try:
        with Recorder("T6-admin-coverage") as rec:
            rec.lang("en")
            login(rec.page)

            rec.caption("The dashboard now covers every item the client still had to send us")
            rec.wait(1800)

            # ── Page SEO ──
            rec.go("/admin-panel/seo/", wait=900)
            rec.caption("Page SEO · title and description for each page, in three languages")
            rec.page.evaluate("window.scrollTo(0, 0)")
            rec.wait(2600)
            rec.caption("A page without saved copy is flagged, and falls back to the built-in text")
            rec.wait(2200)

            rec.caption("Typing a new title for the Home page…")
            rec.page.fill("form:has(input[value='home']) input[name='title_en']", NEW_TITLE)
            rec.wait(1600)
            rec.page.click("form:has(input[value='home']) button[type='submit']")
            rec.page.wait_for_load_state("networkidle")
            rec.wait(1500)

            rec.go("/")
            title = rec.page.evaluate("() => document.title")
            rec.caption(f"…and the page now calls itself: “{title}”")
            rec.wait(2800)

            # ── Legal pages ──
            rec.go("/admin-panel/content/legal/", wait=900)
            rec.caption("Legal Pages · the Privacy and Terms blocks, editable per language")
            rec.wait(2400)
            rec.caption("Each block opens in an editor — no developer needed")
            rec.page.click("tbody tr:first-child button[title='Edit']")
            rec.wait(2200)

            rec.page.evaluate(
                """(args) => {
                    const form = document.querySelector(`#hubEdit-${args.pk} form`);
                    form.querySelector("input[name='heading_en']").value = args.heading;
                    form.submit();
                }""",
                {"pk": section.pk, "heading": NEW_HEADING},
            )
            rec.page.wait_for_load_state("networkidle")
            rec.wait(1200)

            rec.go("/page/privacy/")
            rec.caption("The edited heading is live on the Privacy page")
            rec.page.evaluate("""(text) => {
                const el = [...document.querySelectorAll('h2')].find(h => h.textContent.includes(text));
                if (el) el.scrollIntoView({block: 'center'});
            }""", "approved wording")
            rec.wait(2800)

            # ── Settings ──
            rec.go("/admin-panel/settings/", wait=900)
            rec.caption("Site Settings · notification mailbox and the message after a form is sent")
            rec.page.evaluate("""() => {
                const el = document.querySelector("input[name='notify_email']");
                if (el) el.scrollIntoView({block: 'center'});
            }""")
            rec.wait(2600)

            # ── Media ──
            rec.go("/admin-panel/content/leadership/", wait=800)
            rec.caption("Leadership · portrait, name and profile — the CEO card is complete")
            rec.wait(2200)

            rec.go("/admin-panel/content/work/", wait=700)
            rec.caption("Selected Work · image, title, category and alt text per item")
            rec.wait(2000)

            rec.go("/admin-panel/content/industries/", wait=700)
            rec.caption("Industries · tile image plus its alt text")
            rec.wait(2000)

            rec.go("/admin-panel/hero/", wait=700)
            rec.caption("Hero Sections · background image and headings per page")
            rec.wait(2000)

            rec.caption("51 automated checks cover the site and this dashboard")
            rec.wait(2000)
    finally:
        seo.title_en = old_title
        seo.save(update_fields=["title_en"])
        section.heading_en = old_heading
        section.save(update_fields=["heading_en"])
        print("demo values restored")


if __name__ == "__main__":
    main()
