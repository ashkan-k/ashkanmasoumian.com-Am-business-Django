"""Recording 2 — alignment with the company profile (review page 4)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from harness import Recorder  # noqa: E402


def main():
    with Recorder("T2-profile-alignment") as rec:
        rec.lang("en")
        rec.go("/")
        rec.caption("04-03 · the hero carries the full company title, including “Company”")
        rec.mark(".am-hero__eyebrow")
        rec.wait(2400)

        rec.caption("04-02 · section 09 of the homepage is back: a short work preview")
        rec.scroll("#work-preview")
        rec.wait(2400)

        rec.caption("04-02 · “View Work” opens the Work page, as the guide requires")
        rec.page.click("#work-preview a[href='/work/']")
        rec.page.wait_for_timeout(2200)
        rec.caption("Work page reached from the homepage preview")
        rec.wait(1600)

        rec.caption("04-01 · the Founder & CEO now carries the name, role and profile")
        rec.go("/about/")
        rec.mark("#leadership .am-leader--named")
        rec.wait(2600)

        rec.caption("04-01 · a portrait uploads into the same card; today it shows initials")
        rec.wait(2200)

        rec.caption("04-04 · one address everywhere — city and country, as the guide asks")
        rec.scroll(".am-footer")
        rec.wait(2400)

        rec.caption("04-05 · the copyright line names the brand once and reads correctly")
        rec.mark(".am-footer-copy")
        rec.wait(2400)

        rec.caption("04-04 · the contact page shows the same location as the footer")
        rec.go("/contact/")
        rec.scroll("#direct-contact")
        rec.wait(2400)

        rec.lang("fa")
        rec.rtl = True
        rec.go("/")
        rec.caption("04-04 · Persian footer: «مسقط، سلطنت عمان»")
        rec.scroll(".am-footer")
        rec.wait(2400)

        rec.lang("ar")
        rec.go("/")
        rec.caption("04-04 · Arabic footer: «مسقط، سلطنة عُمان»")
        rec.scroll(".am-footer")
        rec.wait(2400)

        rec.caption("The three sources now agree — footer, contact page and company profile")
        rec.wait(2200)


if __name__ == "__main__":
    main()
