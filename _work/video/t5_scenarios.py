"""Recording 5 — end-to-end simulation of real visitor and staff scenarios."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from harness import Recorder, login  # noqa: E402

BASE = "http://127.0.0.1:8011"


def inbox_rows(page):
    page.goto(BASE + "/admin-panel/inquiries/", wait_until="networkidle")
    page.wait_for_timeout(400)
    return len(page.query_selector_all("table tbody tr:has(td code)"))


def main():
    with Recorder("T5-scenario-simulation") as rec:
        rec.lang("en")
        login(rec.page)
        start = inbox_rows(rec.page)

        # ── 1. a founder discusses a project ──
        rec.go("/contact/#project-discussion")
        rec.caption(f"1 · a founder opens “Discuss Your Project” — the inbox holds {start}")
        rec.page.fill("#id_project-name", "Nadia Al Harthy")
        rec.page.fill("#id_project-company", "Al Harthy Holding")
        rec.page.fill("#id_project-role", "Managing Director")
        rec.page.fill("#id_project-email", "nadia@alharthy.example")
        rec.page.select_option("#id_project-country_code", value="+968")
        rec.page.fill("#id_project-phone", "9123 4567")
        rec.page.fill("#id_project-country", "Oman")
        rec.page.fill("#id_project-goal",
                      "We want to enter the Saudi market with our retail brand and need a clear entry strategy.")
        rec.page.check("#id_project-needs_1")
        rec.page.select_option("#id_project-engagement", label="Ongoing / Monthly Support")
        rec.page.select_option("#id_project-timeline", label="1–3 Months")
        rec.page.check("#id_project-consent")
        rec.wait(2000)

        rec.caption("1 · submit — the visitor returns to the page with a confirmation")
        rec.page.click("#project-discussion button[type='submit']")
        rec.page.wait_for_load_state("networkidle")
        rec.wait(2600)

        # ── 2. a client builds a request ──
        rec.caption("2 · “Build Your Request”: engagement, divisions, services, scope")
        rec.go("/contact/#build-request")
        rec.page.select_option("#id_build-engagement", label="One-Time Project")
        rec.page.check("#id_build-divisions_1")
        rec.page.check("#id_build-divisions_2")
        rec.page.check("input[name='build-services'][value='reels']")
        rec.page.check("input[name='build-services'][value='graphic_design']")
        rec.page.fill("#id_build-scope", "6 reels + 10 social designs for the launch")
        rec.page.fill("#id_build-name", "Omar Said")
        rec.page.fill("#id_build-company", "Said Retail")
        rec.page.fill("#id_build-email", "omar@saidretail.example")
        rec.page.select_option("#id_build-country_code", value="+968")
        rec.page.fill("#id_build-phone", "99887766")
        rec.page.fill("#id_build-country", "Oman")
        rec.page.select_option("#id_build-timeline", label="As Soon As Possible")
        rec.page.check("#id_build-consent")
        rec.wait(2000)

        rec.caption("2 · submit — divisions and services are stored together")
        rec.page.click("#build-request button[type='submit']")
        rec.page.wait_for_load_state("networkidle")
        rec.wait(2400)

        # ── 3. the shortest legitimate path ──
        rec.caption("3 · general contact with no company and no country")
        rec.go("/contact/#general-contact")
        rec.page.fill("#id_general-name", "Layla Nasser")
        rec.page.fill("#id_general-email", "layla@example.com")
        rec.page.fill("#id_general-message", "I would like to discuss a partnership for the Omani market.")
        rec.page.check("#id_general-consent")
        rec.wait(1800)
        rec.page.click("#general-contact button[type='submit']")
        rec.page.wait_for_load_state("networkidle")
        rec.wait(2400)

        # ── 4. an incomplete submission ──
        rec.caption("4 · an incomplete submission is refused and the values are kept")
        rec.go("/contact/#general-contact")
        rec.page.fill("#id_general-name", "Test")
        rec.page.check("#id_general-consent")
        rec.page.click("#general-contact button[type='submit']")
        rec.page.wait_for_load_state("networkidle")
        rec.wait(2800)

        # ── 5. the honeypot ──
        filled = inbox_rows(rec.page)
        rec.go("/contact/#general-contact")
        rec.page.fill("#id_general-name", "Bot")
        rec.page.fill("#id_general-email", "bot@example.com")
        rec.page.fill("#id_general-message", "buy cheap traffic")
        rec.page.check("#id_general-consent")
        rec.page.evaluate("""() => {
            document.querySelector("input[name='general-website_url']").value = 'http://spam.example';
        }""")
        rec.caption("5 · a bot fills the hidden field and presses submit")
        rec.page.click("#general-contact button[type='submit']")
        rec.page.wait_for_load_state("networkidle")
        rec.wait(1600)
        after = inbox_rows(rec.page)
        rec.caption(f"5 · the bot sees a success page; the inbox stays at {after} (was {filled})")
        rec.wait(2600)

        # ── 6. the staff side ──
        rec.caption(f"6 · the CRM inbox lists the {after} real inquiries")
        rec.wait(2400)
        rec.page.click("table tbody tr:nth-child(1) a[href^='/admin-panel/inquiries/']")
        rec.page.wait_for_load_state("networkidle")
        rec.caption("6 · each inquiry keeps its goal, selections and consent record")
        rec.wait(2800)

        # ── 7. language switching ──
        rec.go("/")
        rec.caption("7 · switching language keeps the visitor on the same page")
        rec.page.click("#amMainNav .am-lang-switch > a")
        rec.wait(900)
        rec.page.click("#amMainNav .am-lang-switch ul a[href='/set-language/ar/']")
        rec.page.wait_for_load_state("networkidle")
        rec.wait(2600)

        # ── 8. unknown page ──
        rec.caption("8 · an unknown address returns the site’s own error page")
        rec.go("/this-page-does-not-exist/")
        rec.wait(2200)

        # ── 9. the API ──
        rec.caption("9 · the public API still serves the four solutions")
        rec.go("/api/v1/solutions/?format=json")
        rec.wait(2400)

        # ── 10. the mobile contact page ──
        rec.lang("en")
        rec.page.set_viewport_size({"width": 390, "height": 844})
        rec.go("/contact/")
        rec.caption("10 · the contact page on a 390 px phone")
        rec.wait(2000)
        rec.page.evaluate("() => document.querySelector('#general-contact').scrollIntoView()")
        rec.wait(2200)

        rec.caption(f"{after - start} real inquiries stored · the bot added none")
        rec.wait(2200)


if __name__ == "__main__":
    main()
