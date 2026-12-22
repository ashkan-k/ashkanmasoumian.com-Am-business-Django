# Rev 1.2 — English build status & consolidated findings

**Source of truth:** `AM_Business_Website_FINAL_Designer_Handoff_2027_REV1.2_FA_EN.pdf`
(Rev 1.2, 08 December 2026 — supersedes the v1.0 handoff).
**Scope of this pass:** English site only. Arabic/Persian approval is deliberately
held until the English version is signed off.
**Date:** 16 December 2026

The companion tracker is [`REV1.2-CHECKLIST.md`](REV1.2-CHECKLIST.md). It lists
all 132 labelled checklist IDs and marks only the checks that were actually run.

---

## 1. The five corrections

| # | Correction | Status | What changed |
|---|---|---|---|
| 01 | Official brand colours `#400A56` / `#EBCD6A` / accent `#B4751B` | ✅ Done | `static/frontend/css/theme.css` tokens and header rewritten; `style.css` and all hard-coded gold/plum values replaced; admin palette reordered; stored colours migrated. The handoff's own proposed `#281333` / `#C5A367` are gone from live CSS. |
| 02 | Homepage "How We Work" = Understand / Strategize / Create & Build / Measure & Grow (p.26) | ✅ Done | Copy moved into `core/content.py` (`HOME["steps"]`) as the single source; the old Research/Strategy/Execution/Measure block is removed. |
| 03 | LinkedIn showcase + WhatsApp approved; Instagram pending | ✅ Done, with one open confirmation | Footer and contact page now build links from one normaliser: `linkedin.com/showcase/ambusinessintl`, `wa.me/96894749749`. Instagram is hidden until `INSTAGRAM_CONFIRMED` is set to `True`; no old company URL remains. |
| 04 | Fix numbering inconsistencies | ✅ Done | Solutions shows 09 → 11 with an inline note that 10 is internal-only; Services 02 → 03–06 documented as the four divisions; Work 03 is annotated as the conditional snapshots section and the approved copy list's 02 → 04 jump is recorded as intentional. The PDF's own 12A/13/10/11/12 order is a document pagination issue, not a site issue. |
| 05 | Reword "مدیران فرضی" so it does not imply Mr. Payam is fictitious | ✅ Done | The "Functional Leadership" block and the two role cards were removed (A-06 scope decision). Only the Founder & CEO card remains. No "فرضی" wording exists anywhere. Code comments state explicitly that Mr. Payam is real and simply not introduced in this section. The card's legacy seed biography is also now replaced with the approved p.29 sentence. |

---

## 2. Additional English-side alignment

* **Work preview (W-04 / H-10).** The homepage no longer shows a "coming soon"
  tile or a "View Work" link while no licensed project exists; the Work page
  shows only the approved confidentiality copy. Real projects will appear as
  soon as they are added in the admin panel.
* **Contact page socials.** The "Direct contact" block used to hard-code the old
  LinkedIn company path and an unconfirmed Instagram link. It now renders the
  same normalised, de-duplicated list as the footer.
* **Seeding cannot regress the fixes.** `seed_data` previously rewrote the old
  LinkedIn handle and old palette on every run; it now invokes the canonical
  repairs afterwards, and `seed_handoff` seeds exactly one leadership card.
* **Form acceptance tests were red at `HEAD`.** The three contact forms are
  rendered with per-route prefixes (`project-`, `build-`, `general-`) so their
  inputs keep unique ids on the shared page. The old tests posted unprefixed
  field names and therefore failed. Tests now post through the real contract;
  this is a test fix, not a behaviour change.
* **Data migrations.** `0022_rev12_brand_linkedin` updates model defaults;
  `0023_rev12_repairs` applies the same idempotent repairs to existing
  databases; `0024_rev12_founder_bio` replaces the pre-1.2 founder biography
  with the approved p.29 sentence. All are applied on both the dev database and
  the demo server.

---

## 3. Verification evidence

| Check | Command | Result |
|---|---|---|
| Django system check | `python manage.py check` | No issues (0 silenced). |
| Test suite | `python manage.py test core` | **73 tests, all pass.** |
| Smoke test | `python tests/smoke_check.py` | **0 failures**; 29 known-limitation notes (see §4, item 7). |
| Repair idempotency | `python manage.py repair_review_findings --dry-run` | Nothing to change. |
| Migrations | `python manage.py showmigrations core` | `0022`, `0023`, `0024` applied. |
| Leadership data | DB query | Exactly one row: *Founder & CEO — Dr. Ashkan Masoumian* with the approved biography. |
| Rendered pages | EN/FA/AR crawl of all eight routes (home, about, services, solutions, work, contact, privacy, terms) | Approved steps, one founder card, showcase + WhatsApp links, no Instagram, no old hexes, no company LinkedIn URL. |

### 3.1 Live demo deployment

Deployed to **https://am-business-demo.ashkanmasoumian.com** on
16 December 2026.

| Step | Result |
|---|---|
| Backup | `/var/www/backups/am-code-20261216-063917.tar.gz`, `db-20261216-063917.sqlite3`, `settings.py.bak-20261216-063917` |
| Upload | 175 files (7.2 MB) extracted over `/var/www/am-business-demo`; the server's own `settings.py` (DEBUG off, real hosts/TLS) restored afterwards |
| Migrations | `0022`, `0023`, `0024` applied on the live database |
| Repairs | `repair_review_findings` reports nothing further to change |
| Static | `collectstatic` copied the two changed stylesheets (250 unchanged) |
| Service | `am-business-demo.service` restarted, `active`, gunicorn workers booted, no errors in the journal |
| Public crawl | **133 checks, 0 failures** across EN/FA/AR (routes 200, four approved steps, founder bio, showcase + WhatsApp, no Instagram, no legacy hexes) |
| Contact form | Live POST to `/contact/submit/project-discussion/` stored one `project_discussion` inquiry with the correct fields, then the probe row was deleted (1 genuine inquiry remains) |
| Dashboard | `/admin-panel/` responds (302 to login) |

Rollback, if ever needed: `tar xzf /var/www/backups/am-code-<stamp>.tar.gz -C /var/www`
plus `cp /var/www/backups/db-<stamp>.sqlite3 /var/www/am-business-demo/db.sqlite3`
and restart the service.

Note on FA/AR: the *changed strings* carry Persian/Arabic translations so the
site never falls back to English, but those translations are drafts and are not
part of this approval.

---

## 4. Consolidated limitations / extra-cost list

This is the single list of what is **not** covered by the current build, as
required before further execution.

| # | Item | Impact | Proposed resolution | Effort / cost |
|---|---|---|---|---|
| 1 | **Instagram profile unconfirmed** | Instagram is hidden on the footer and contact page (by design). | Owner confirms the exact profile URL; flip `INSTAGRAM_CONFIRMED = True` in `core/views_frontend.py`. | ~5 minutes, no cost. |
| 2 | **Outbound email needs a mailbox** | Inquiries are stored and readable in the CRM inbox, but no notification email leaves the server until SMTP credentials exist. Delivery currently fails silently by design. | Provide SMTP host/user/password (or a transactional-email account); set `EMAIL_*` in settings. | Hosting/mailbox cost only. |
| 3 | **GCC map not built (H-09 / A-08 / V-06)** | The regional section is text-only. The handoff asks for a real six-country map with no fictitious branches. | Supply a brand-approved map asset (SVG preferred) or commission one; then embed with translated labels. | Design asset + ~4 h build. |
| 4 | **Photography and portfolio imagery not supplied (A-01, V-01…V-07, H-10, W-02)** | Styled fallback panels are used; no stock or invented work is shown. The Work gallery stays hidden. | Owner supplies licensed images (hero, four divisions, four solutions, six industries, work covers) or approves a stock licence. | Licensing/photography cost; owner decision. |
| 5 | **Founder portrait not supplied (A-06)** | A monogram fallback is rendered instead of a photo. | Upload the official portrait in the admin panel. | ~5 minutes once supplied. |
| 6 | **Company Profile download omitted (A-11)** | No download link is shown. The handoff makes it conditional on the owner's approval of the final file. | Approve the PDF and provide the file; add a link on the About page. | ~30 minutes. |
| 7 | **Legacy "Sections" headings have no effect on the public pages** | The dashboard still offers title/subheading fields for section styles, but the six public pages render approved copy from `core/content.py`. This predates Rev 1.2 (the smoke test already failed these checks at `HEAD`). | Either hide/relabel those fields, or wire them back into the templates. Recommended: hide headings for the six pages so editors are not misled. | ~2–4 h. |
| 8 | **Lead source / UTM / language not stored (LE-05, OP-01, SOL-10)** | The CRM records the form type, contact data, request, consent and timestamp, but not `source_page`, `cta_id`, `selected_solution` or submission language. | Add four fields + hidden inputs on CTAs + admin columns, with a migration. | ~4–6 h. |
| 9 | **Legal consent wording (C-12)** | The consent text and privacy flow are implemented, but the wording still needs the owner's/legal adviser's approval. | Owner review; text lives in the legal pages and form copy. | Owner/legal time. |
| 10 | **Live QA gate (QA-02, QA-04…QA-08)** | Automated markup, RTL, forms, SEO tags and breakpoints pass; real 360/390/430 device passes, production HTTPS, speed, backups and restore drills have not been run. | Run the p.55 QA gate on the staging domain before release. | ~4 h + hosting access. |
| 11 | **Release tasks (REL-01…REL-04)** | Final domain/DNS, HTTPS, demo no-index and handover are pending. | Execute at cutover; checklist in the handoff p.55–56. | Hosting/DNS access. |
| 12 | **PDF numbering order** | The handoff document itself places 12A before 13 and lists 10/11/12 out of order. No site change is possible or needed; recorded so the document is not mistaken for a site defect. | Note for the next handoff revision. | None. |

Two related notes, not defects:

* The legacy `SiteSettings.address_*` and copyright fields are normalised by the
  repair routine to the approved "Muscat, Sultanate of Oman" / "All rights
  reserved." lines, so the admin panel matches the public copy.
* Service "Features" rows (Research/Strategy/Execution) still exist in the
  database but are not rendered by the Rev 1.2 homepage.

---

## 5. Checklist status

The tracker marks 132 IDs: **85 verified**, **9 reviewed**, **29 owner
decisions/assets**, and **9 open implementation/QA gaps** (GCC map, lead context
capture, live-device QA). See
[`REV1.2-CHECKLIST.md`](REV1.2-CHECKLIST.md).

The brief refers to **136 items**, but the PDF exposes **132 labelled IDs**.
The four-row difference is most likely the p.55 sign-off block (implementer/date,
English approval, Arabic/Persian approval, release authorisation). Please confirm
this interpretation or send the four missing IDs so the tracker is complete.

---

## 6. What is needed to approve English

The build is live for review at
**<https://am-business-demo.ashkanmasoumian.com>**.

1. Confirm the exact Instagram profile URL (the only outstanding brand/link item).
2. Confirm the 136-vs-132 checklist count.
3. Review the p.55 QA gate on the live demo (real devices, HTTPS, speed).
4. Decide on the optional items in §4: GCC map, imagery, UTM/source capture,
   "Sections" admin cleanup.

Once English is approved in writing, the Arabic/Persian pass starts: translation
review, RTL visual QA, and the language-specific form/error strings.
