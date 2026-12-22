"""Recording 4 — Arabic and Persian copy (review page 6)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from harness import Recorder  # noqa: E402


def main():
    with Recorder("T4-translations") as rec:
        rec.rtl = True
        rec.lang("ar")
        rec.go("/")
        rec.caption("06-01 · Arabic home — the five “Why AM Business” principles are corrected")
        rec.scroll("#why")
        rec.wait(2800)

        rec.caption("«البحث قبل التوصية» · «الاستراتيجية قبل التنفيذ» · «اتجاه واضح قبل الفعل»")
        rec.wait(2600)

        rec.caption("06-01 · step 2 of the method now reads «ضع الاستراتيجية وحدد»")
        rec.scroll("#how-we-work")
        rec.wait(2600)

        rec.caption("06-01 · the strategy sub-item is «الاستراتيجية والاستشارات»")
        rec.go("/")
        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(2600)

        rec.caption("06-01 · the solutions page no longer mixes in «إدارة الأصول»")
        rec.go("/solutions/")
        rec.scroll("#solution-launch")
        rec.wait(2800)
        rec.caption("06-03 · and the footer address is Arabic, not English")
        rec.scroll(".am-footer")
        rec.wait(2400)

        # ── Persian ──
        rec.lang("fa")
        rec.go("/")
        rec.caption("06-02 · Persian home — «سراسر کشورهای خلیج فارس»")
        rec.scroll("#about")
        rec.wait(2800)

        rec.caption("06-02 · the GCC card reads «در حال ورود به بازار خلیج فارس»")
        rec.scroll("#who-we-work-with")
        rec.wait(2800)

        rec.caption("06-02 · the sub-item reads «بازاریابی و رشد · راهکارهای دیجیتال»")
        rec.go("/")
        rec.page.hover("#amMainNav a[href='/services/']")
        rec.wait(2800)

        rec.caption("Persian and Arabic now hold the wording the reviewer asked for")
        rec.wait(2000)


if __name__ == "__main__":
    main()
