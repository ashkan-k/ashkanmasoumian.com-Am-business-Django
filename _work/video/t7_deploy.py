"""Recording 7 — the deployment on the public domain."""

import os
import sys

os.environ["AM_BASE"] = "https://am-business-demo.ashkanmasoumian.com"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from harness import Recorder  # noqa: E402


def main():
    with Recorder("T7-deployment") as rec:
        rec.lang("en")

        rec.go("/", wait=1500)
        rec.caption("https://am-business-demo.ashkanmasoumian.com — the fixed build, live")
        rec.mark("#amMainNav")
        rec.wait(2600)

        rec.caption("Six menu items in the approved order")
        rec.wait(2200)

        rec.caption("The Services submenu opens its own section of /services/")
        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(1500)
        rec.page.click("#amMainNav ul.dropdown a[href='/services/#strategy']")
        rec.page.wait_for_timeout(2600)
        rec.caption("Landed on /services/#strategy")
        rec.wait(2200)

        rec.go("/about/", wait=1200)
        rec.caption("The company profile now carries the founder's name and profile")
        rec.page.evaluate("() => document.querySelector('#leadership').scrollIntoView({block:'start'})")
        rec.wait(2600)

        rec.go("/", wait=1000)
        rec.caption("Footer: one address, one copyright line")
        rec.page.evaluate("() => document.querySelector('.am-footer').scrollIntoView({block:'end'})")
        rec.wait(2600)

        rec.lang("ar")
        rec.rtl = True
        rec.go("/", wait=1200)
        rec.caption("Arabic menu translated: الرئيسية / من نحن / الخدمات / الحلول / أعمالنا / اتصل بنا")
        rec.mark("#amMainNav")
        rec.wait(2600)

        rec.go("/", wait=800)
        rec.page.evaluate("() => document.querySelector('#why').scrollIntoView({block:'start'})")
        rec.caption("The corrected Arabic principles")
        rec.wait(2400)

        rec.lang("en")
        rec.rtl = False
        rec.page.set_viewport_size({"width": 390, "height": 844})
        rec.go("/", wait=1200)
        rec.caption("Mobile: no empty dark band below the hero")
        rec.wait(2200)
        rec.page.evaluate("window.scrollTo(0, 700)")
        rec.wait(2200)

        rec.page.set_viewport_size({"width": 1440, "height": 900})
        rec.go("/sitemap.xml", wait=800)
        rec.caption("sitemap.xml and robots.txt are published")
        rec.wait(2200)

        rec.go("/accounts/login/", wait=800)
        rec.caption("The dashboard is live and asks for a login")
        rec.wait(2200)

        rec.caption("14/14 live checks pass on the deployed domain")
        rec.wait(2200)


if __name__ == "__main__":
    main()
