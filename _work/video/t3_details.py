"""Recording 3 — forms and detail fixes (review page 5)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from harness import Recorder  # noqa: E402

GAP_JS = """
() => {
  const hero = document.querySelector('.am-hero');
  const inner = hero.querySelector('.am-hero__inner');
  const hb = hero.getBoundingClientRect();
  const ib = inner.getBoundingClientRect();
  return {
    hero: Math.round(hb.height),
    content: Math.round(ib.height),
    empty: Math.round(hb.bottom - ib.bottom),
  };
}
"""


def main():
    with Recorder("T3-forms-and-details") as rec:
        rec.lang("en")
        rec.go("/contact/")
        rec.scroll("#build-request")
        rec.caption("05-01 · step 2 shows the full division names — AM Marketing & Growth")
        rec.mark("#build-request .am-checkgroup")
        rec.wait(2600)

        rec.caption("05-03 · step 1 lists its options once, in the dropdown only")
        rec.mark("#build-request fieldset:first-of-type")
        rec.wait(2400)

        rec.caption("05-02 · step 4 carries the guide's quantities for video and graphic design")
        rec.page.evaluate(
            "() => document.querySelectorAll('#build-request fieldset')[3].scrollIntoView({block:'center'})")
        rec.wait(2800)

        rec.caption('05-05 · "Not Sure – Please Recommend" is the wording in every form')
        rec.page.select_option("#id_build-engagement", value="not_sure")
        rec.wait(2400)

        rec.caption("05-04 · the general form asks only for name, email and message")
        rec.scroll("#general-contact")
        rec.wait(2600)

        rec.caption("05-04 · submitting it empty flags exactly those three fields")
        rec.page.click("#general-contact button[type='submit']")
        rec.page.wait_for_load_state("networkidle")
        rec.page.wait_for_timeout(900)
        rec.page.evaluate("""() => {
            const first = document.querySelector('#general-contact .am-field.has-error');
            if (first) first.scrollIntoView({block: 'center'});
        }""")
        rec.wait(3000)

        rec.caption("05-06 · the four solutions are numbered 01 to 04")
        rec.go("/solutions/")
        rec.scroll("#solution-launch")
        rec.wait(2400)
        rec.caption("05-07 · the eyebrow no longer repeats the section title")
        rec.mark("#solution-launch .am-section-head")
        rec.wait(2400)

        rec.caption("05-08 · one set of social links in the footer")
        rec.go("/")
        rec.scroll(".am-footer")
        rec.mark(".am-footer-social")
        rec.wait(2400)

        rec.page.set_viewport_size({"width": 390, "height": 844})
        rec.go("/")
        rec.wait(1000)
        rec.caption("05-10 · the call button dials a clean number: tel:+96894749749")
        rec.page.evaluate("() => document.querySelector('.am-mobile-bar a[href^=\"tel:\"]')?.scrollIntoView()")
        rec.wait(2600)

        rec.page.evaluate("window.scrollTo(0, 0)")
        rec.wait(900)
        before = rec.page.evaluate(GAP_JS)
        rec.caption(f"05-09 · hero {before['hero']}px, content {before['content']}px — "
                    f"only {before['empty']}px of bottom padding is empty")
        rec.wait(2800)

        rec.caption("05-09 · the empty media panel that caused the dark band is gone")
        rec.page.evaluate("window.scrollTo(0, 900)")
        rec.wait(2600)
        rec.page.evaluate("window.scrollTo(0, 1900)")
        rec.wait(2400)

        rec.page.set_viewport_size({"width": 1440, "height": 900})
        rec.caption("31/31 automated checks pass — see the delivery report")
        rec.wait(2000)


if __name__ == "__main__":
    main()
