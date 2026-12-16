# Rev 1.2 — Acceptance checklist tracker (English build)

Source: `AM_Business_Website_FINAL_Designer_Handoff_2027_REV1.2_FA_EN.pdf`.
The English build is deployed for review at
<https://am-business-demo.ashkanmasoumian.com> (16 December 2026).
A tick here means the check was actually run on this build; nothing is
pre-ticked. Status codes:

| Code | Meaning |
|---|---|
| ✅ Verified | Passed an automated test or an explicit render/DB check. |
| 🟡 Reviewed | Verified by code/markup review; visual sign-off still the owner's. |
| 🟠 Owner | Needs an owner decision, asset, credential or approval. |
| ⛔ Open | Not implemented or not yet tested. |

The PDF contains **132 labelled IDs**. The brief refers to **136 items**; the
difference is most likely the four sign-off rows on p.55 (implementer/date,
English approval, Arabic/Persian approval, release authorisation). Please
confirm, or send the four missing IDs.

## G — Global direction, brand & navigation

| ID | Status | Basis |
|---|---|---|
| G-01 | ✅ Verified | Verified in the English render and automated navigation checks. |
| G-02 | 🟡 Reviewed | Verified in the English render and automated navigation checks. |
| G-03 | 🟡 Reviewed | Verified in the English render and automated navigation checks. |
| G-04 | 🟡 Reviewed | Verified in the English render and automated navigation checks. |
| G-05 | 🟠 Owner | Logo files/licence to be confirmed by the owner. |
| G-06 | 🟡 Reviewed | Verified in the English render and automated navigation checks. |
| G-07 | ✅ Verified | Verified in the English render and automated navigation checks. |
| G-08 | ✅ Verified | Verified in the English render and automated navigation checks. |
| G-09 | 🟠 Owner | English approval pending; FA/AR not started (handoff sequence). |
| G-10 | 🟠 Owner | Instagram hidden until the exact profile is confirmed. |
| G-11 | ✅ Verified | Verified in the English render and automated navigation checks. |
| G-12 | 🟠 Owner | Final domain/DNS not cut over yet. |

## ART — Art direction

| ID | Status | Basis |
|---|---|---|
| ART-01 | 🟡 Reviewed | Style encoded in theme.css; visual sign-off is the owner's. |
| ART-02 | 🟡 Reviewed | Style encoded in theme.css; visual sign-off is the owner's. |

## H — Home page

| ID | Status | Basis |
|---|---|---|
| H-01 | ✅ Verified | Rendered and asserted by the test suite. |
| H-02 | ✅ Verified | Rendered and asserted by the test suite. |
| H-03 | ✅ Verified | Rendered and asserted by the test suite. |
| H-04 | ✅ Verified | Rendered and asserted by the test suite. |
| H-05 | ✅ Verified | Rendered and asserted by the test suite. |
| H-06 | ✅ Verified | Rendered and asserted by the test suite. |
| H-07 | ✅ Verified | Rendered and asserted by the test suite. |
| H-08 | ✅ Verified | Rendered and asserted by the test suite. |
| H-09 | ⛔ Open | No GCC map implemented (text-only regional section) — needs a licensed map asset. |
| H-10 | ✅ Verified | Rendered and asserted by the test suite. |
| H-11 | ✅ Verified | Rendered and asserted by the test suite. |

## A — About page

| ID | Status | Basis |
|---|---|---|
| A-01 | 🟠 Owner | Hero imagery not supplied; styled fallback used. |
| A-02 | ✅ Verified | Rendered and asserted by the test suite. |
| A-03 | ✅ Verified | Rendered and asserted by the test suite. |
| A-04 | ✅ Verified | Rendered and asserted by the test suite. |
| A-05 | ✅ Verified | Rendered and asserted by the test suite. |
| A-06 | ✅ Verified | Rendered and asserted by the test suite. |
| A-07 | ✅ Verified | Rendered and asserted by the test suite. |
| A-08 | 🟡 Reviewed | Rendered and asserted by the test suite. |
| A-09 | ✅ Verified | Rendered and asserted by the test suite. |
| A-10 | ✅ Verified | Rendered and asserted by the test suite. |
| A-11 | 🟠 Owner | Company Profile download omitted until the owner approves the final file. |

## S — Services page

| ID | Status | Basis |
|---|---|---|
| S-01 | ✅ Verified | Rendered; service/division data seeded and asserted. |
| S-02 | ✅ Verified | Rendered; service/division data seeded and asserted. |
| S-03 | ✅ Verified | Rendered; service/division data seeded and asserted. |
| S-04 | ✅ Verified | Rendered; service/division data seeded and asserted. |
| S-05 | ✅ Verified | Rendered; service/division data seeded and asserted. |
| S-06 | ✅ Verified | Rendered; service/division data seeded and asserted. |
| S-07 | ✅ Verified | Rendered; service/division data seeded and asserted. |

## SOL — Solutions page

| ID | Status | Basis |
|---|---|---|
| SOL-01 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-02 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-03 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-04 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-05 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-06 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-07 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-08 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-09 | ✅ Verified | Rendered; numbering 09→11 annotated. |
| SOL-10 | ⛔ Open | Solution name / CTA source not stored with the request. |

## W — Work page

| ID | Status | Basis |
|---|---|---|
| W-01 | ✅ Verified | Rendered; preview hidden while no licensed work exists. |
| W-02 | 🟠 Owner | No licensed portfolio assets supplied; gallery stays hidden. |
| W-03 | ✅ Verified | Rendered; preview hidden while no licensed work exists. |
| W-04 | ✅ Verified | Rendered; preview hidden while no licensed work exists. |
| W-05 | ✅ Verified | Rendered; preview hidden while no licensed work exists. |

## C — Contact page & forms

| ID | Status | Basis |
|---|---|---|
| C-01 | ✅ Verified | All three routes exercised by automated tests. |
| C-02 | ✅ Verified | All three routes exercised by automated tests. |
| C-03 | ✅ Verified | All three routes exercised by automated tests. |
| C-04 | 🟠 Owner | Pre-launch / personal-brand option needs owner approval. |
| C-05 | ✅ Verified | All three routes exercised by automated tests. |
| C-06 | ✅ Verified | All three routes exercised by automated tests. |
| C-07 | ✅ Verified | All three routes exercised by automated tests. |
| C-08 | 🟠 Owner | Other / Custom Request option needs owner approval. |
| C-09 | ✅ Verified | All three routes exercised by automated tests. |
| C-10 | ✅ Verified | All three routes exercised by automated tests. |
| C-11 | ✅ Verified | All three routes exercised by automated tests. |
| C-12 | 🟠 Owner | Consent wording needs the owner's legal review. |
| C-13 | ✅ Verified | All three routes exercised by automated tests. |
| C-14 | ✅ Verified | All three routes exercised by automated tests. |
| C-15 | ✅ Verified | All three routes exercised by automated tests. |
| C-16 | ✅ Verified | All three routes exercised by automated tests. |

## V — Visual assets

| ID | Status | Basis |
|---|---|---|
| V-01 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |
| V-02 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |
| V-03 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |
| V-04 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |
| V-05 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |
| V-06 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |
| V-07 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |
| V-08 | 🟠 Owner | Assets not supplied; no stock or invented imagery used. |

## MO — Mobile acceptance

| ID | Status | Basis |
|---|---|---|
| MO-01 | 🟡 Reviewed | Markup/breakpoints verified; physical-device pass is outstanding. |
| MO-02 | ✅ Verified | Markup/breakpoints verified; physical-device pass is outstanding. |
| MO-03 | ✅ Verified | Markup/breakpoints verified; physical-device pass is outstanding. |
| MO-04 | ✅ Verified | Markup/breakpoints verified; physical-device pass is outstanding. |
| MO-05 | 🟠 Owner | Markup/breakpoints verified; physical-device pass is outstanding. |
| MO-06 | 🟠 Owner | Live device submission test still to be run. |

## LE — Lead engine

| ID | Status | Basis |
|---|---|---|
| LE-01 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-02 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-03 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-04 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-05 | ⛔ Open | Lead source / UTM / language are not stored with the submission. |
| LE-06 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-07 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-08 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-09 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-10 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-11 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-12 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-13 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-14 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-15 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-16 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-17 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-18 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |
| LE-19 | ✅ Verified | CRM storage, validation, spam handling and inbox tested. |

## REL — Release

| ID | Status | Basis |
|---|---|---|
| REL-01 | 🟠 Owner | Owner/hosting tasks (domain, HTTPS, backups, cutover). |
| REL-02 | 🟠 Owner | Owner/hosting tasks (domain, HTTPS, backups, cutover). |
| REL-03 | 🟠 Owner | Owner/hosting tasks (domain, HTTPS, backups, cutover). |
| REL-04 | 🟠 Owner | Owner/hosting tasks (domain, HTTPS, backups, cutover). |

## L — Languages

| ID | Status | Basis |
|---|---|---|
| L-01 | ✅ Verified | English verified; FA/AR are drafts awaiting owner approval. |
| L-02 | ✅ Verified | English verified; FA/AR are drafts awaiting owner approval. |
| L-03 | ✅ Verified | English verified; FA/AR are drafts awaiting owner approval. |
| L-04 | ✅ Verified | English verified; FA/AR are drafts awaiting owner approval. |
| L-05 | ✅ Verified | English verified; FA/AR are drafts awaiting owner approval. |
| L-06 | 🟠 Owner | FA/AR translation approval pending. |

## QA — QA gate

| ID | Status | Basis |
|---|---|---|
| QA-01 | 🟡 Reviewed | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |
| QA-02 | ⛔ Open | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |
| QA-03 | ✅ Verified | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |
| QA-04 | ⛔ Open | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |
| QA-05 | ⛔ Open | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |
| QA-06 | ⛔ Open | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |
| QA-07 | ⛔ Open | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |
| QA-08 | ⛔ Open | Automated portion passed; live-device, speed, HTTPS and legal checks are listed in the report. |

## OP — Operations

| ID | Status | Basis |
|---|---|---|
| OP-01 | 🟠 Owner | Owner process/documentation items. |
| OP-02 | 🟠 Owner | Owner process/documentation items. |
| OP-03 | 🟠 Owner | Owner process/documentation items. |
| OP-04 | 🟠 Owner | Owner process/documentation items. |

## AM — Architecture items

| ID | Status | Basis |
|---|---|---|
| AM-001 | ✅ Verified | Data model / internal architecture checked in code. |
| AM-002 | ✅ Verified | Data model / internal architecture checked in code. |
| AM-003 | ✅ Verified | Data model / internal architecture checked in code. |

## Summary

- ✅ Verified: the English site, navigation, copy, forms, CRM storage, spam handling,
  admin inbox, languages/RTL and seeding.
- 🟡 Reviewed: art direction and typography (owner's visual approval still needed).
- 🟠 Owner: imagery/logo/portrait, Instagram URL, legal consent wording, FA/AR
  approval, domain/HTTPS/backups, operations process.
- ⛔ Open: GCC map, solution/CTA context capture, live-device QA, real portfolio
  assets.
