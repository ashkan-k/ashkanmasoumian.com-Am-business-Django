"""Recording 1 — the four urgent findings (review page 3).

The reviewed database is rebuilt first, so the video shows the defect, the
repair, and the result on the same machine.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

from harness import Recorder, login  # noqa: E402

PY = sys.executable


def run(cmd):
    print("  $", os.path.basename(cmd[1]))
    subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True)


def main():
    print("1/2  restoring the reviewed state…")
    run([PY, os.path.join(ROOT, "_work", "sim", "inject_defects.py")])

    print("2/2  recording…")
    with Recorder("T1-urgent-fixes") as rec:
        # ── BEFORE · the database behind the menu ──
        login(rec.page)
        rec.go("/admin-panel/navigation/", wait=1200)
        rec.caption("BEFORE · review 03-01 — twelve navigation rows for six pages")
        rec.wait(2600)
        rec.page.evaluate("window.scrollTo(0, 380)")
        rec.wait(1800)

        # ── BEFORE · what a visitor sees ──
        rec.go("/")
        rec.caption("BEFORE · review 03-02 — the Services submenu points elsewhere")
        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(2400)
        rec.caption("BEFORE · “Strategy & Advisory” opens the About page")
        rec.go("/about/")
        rec.wait(2400)

        rec.lang("fa")
        rec.rtl = True
        rec.go("/")
        rec.caption("BEFORE · review 06-02 — the Persian sub-item keeps the wrong wording")
        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(2600)

        # ── REPAIR ──
        rec.caption("Applying the repair — manage.py repair_review_findings")
        rec.wait(1400)
        run([PY, "_dev_manage.py", "repair_review_findings"])
        rec.wait(900)

        # ── AFTER · the database ──
        login(rec.page)
        rec.go("/admin-panel/navigation/", wait=1200)
        rec.caption("AFTER · six menu rows plus four sub-items — no duplicates")
        rec.wait(2800)
        rec.page.evaluate("window.scrollTo(0, 380)")
        rec.wait(1800)

        # ── AFTER · what a visitor sees ──
        rec.lang("en")
        rec.rtl = False
        rec.go("/")
        rec.caption("AFTER · Home / About / Services / Solutions / Work / Contact")
        rec.mark("#amMainNav")
        rec.wait(2200)

        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(1600)
        rec.caption("AFTER · every sub-item opens its own section of /services/")
        rec.page.click("#amMainNav ul.dropdown a[href='/services/#strategy']")
        rec.page.wait_for_timeout(2600)
        rec.caption("AFTER · “Strategy & Advisory” lands on /services/#strategy")
        rec.wait(2400)

        rec.lang("fa")
        rec.rtl = True
        rec.go("/")
        rec.caption("AFTER · Persian menu: one entry per page, approved wording")
        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(2400)

        rec.lang("ar")
        rec.go("/")
        rec.caption("AFTER · review 03-03 — the Arabic menu is translated")
        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(2600)

        # ── AFTER · no internal notes ──
        rec.lang("en")
        rec.rtl = False
        rec.go("/about/")
        rec.caption("AFTER · review 03-04 — the About page no longer carries an internal note")
        rec.scroll("#leadership")
        rec.wait(2000)

        rec.go("/page/privacy/")
        rec.caption("AFTER · Privacy is addressed to the visitor, not to the designer")
        rec.wait(2600)

        rec.go("/page/terms/")
        rec.caption("AFTER · Terms too — no draft badge and no instruction to the team")
        rec.wait(2400)

        rec.caption("31/31 automated checks pass — see the delivery report")
        rec.wait(2200)


if __name__ == "__main__":
    main()
