"""Append the client-review layer to theme.css (single, dated block)."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "static", "frontend", "css", "theme.css")

BLOCK = """
/* ══════════════════════════════════════════════════════════════════════
   34. Client review — 27 Aban 1405 (November 2026)
   Fixes raised by AM Business after reviewing the demo build.
   ══════════════════════════════════════════════════════════════════════ */

/* §05-04  A required marker that follows each field's own flag instead of
   being hard-coded into the label text. */
.am-req {
    color: var(--am-gold);
    font-weight: 700;
    margin-inline-start: 2px;
}

.am-visually-hidden {
    position: absolute !important;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
}

/* §05-09  On a phone the 100vh hero left a tall empty band below the fold
   before the next section started.  Mobile heroes now size to their content;
   desktop keeps the full-height treatment, using the small-viewport unit so
   the mobile browser toolbar cannot stretch it. */
.am-hero {
    min-height: 100vh;
    min-height: 100svh;
}

@media (max-width: 991.98px) {
    .am-hero {
        min-height: auto;
        padding: 132px 0 72px;
    }

    .am-hero--compact {
        min-height: auto;
        padding: 118px 0 56px;
    }

    /* Room for the sticky mobile action bar (§05-10). */
    body.has-mobile-bar .am-page-footer-gap,
    body.has-mobile-bar .am-footer {
        margin-bottom: 0;
    }
}

/* §04-02  Homepage work preview: one calm, full-width placeholder instead of
   four empty tiles while approved project material is pending. */
.am-work-tile--pending {
    grid-column: 1 / -1;
    aspect-ratio: auto;
    min-height: 190px;
    border-style: dashed;
}

.am-work-tile--pending .am-work-tile__placeholder {
    position: static;
    min-height: 190px;
    font-size: 13px;
    line-height: 1.7;
    letter-spacing: 0.02em;
    text-transform: none;
}

/* §04-01  Leadership card that can carry a name, a portrait and a profile. */
.am-leader {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
}

.am-leader__photo {
    width: 84px;
    height: 84px;
    object-fit: cover;
    border-radius: 50%;
    border: 1px solid var(--am-line);
    margin-bottom: 0.35rem;
}

.am-leader__monogram {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 64px;
    height: 64px;
    border-radius: 50%;
    border: 1px solid var(--am-gold);
    color: var(--am-gold);
    font-weight: 700;
    letter-spacing: 0.06em;
    font-size: 20px;
    margin-bottom: 0.35rem;
}

.am-leader__name {
    font-size: 19px;
    font-weight: 700;
    margin: 0;
    color: #fff;
}

.am-leader__bio {
    font-size: 14px;
    line-height: 1.75;
    color: var(--am-text-muted);
    margin: 0 0 0.35rem;
}

.am-leader--named .am-pillar__title {
    font-size: 12px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--am-gold);
    font-weight: 700;
    margin: 0 0 0.25rem;
}

.am-leader--named .am-pillar__text {
    font-size: 13px;
    line-height: 1.7;
}
"""

with io.open(PATH, "r", encoding="utf-8", newline="") as fh:
    src = fh.read()

marker = "34. Client review — 27 Aban 1405"
if marker in src:
    print("already appended")
else:
    with io.open(PATH, "a", encoding="utf-8", newline="") as fh:
        fh.write(BLOCK)
    print("appended", len(BLOCK), "chars")
