"""Apply the Rev 1.2 corrections to data that already exists.

Rev 1.2 changed three things that live in the database rather than in code:

* the official brand colours (the handoff's proposed hexes are superseded by
  the Company Profile palette);
* the leadership section (only the Founder & CEO is presented);
* the social destinations (LinkedIn showcase + WhatsApp are approved).

``core.repairs`` already owns the canonical logic, so this migration runs the
three data-only repairs the command exposes (brand colours, founder roster,
social profiles).  It deliberately does not rerun the copy/string repairs: those
are handled by ``0021`` and by approved copy in ``core/content.py``.  Idempotent:
a clean database reports nothing and changes nothing.
"""

from django.db import migrations


def forwards(apps, schema_editor):
    from core import repairs

    repairs.normalize_brand_colours(dry_run=False)
    repairs.normalize_leadership_roster(dry_run=False)
    repairs.normalize_social_profiles(dry_run=False)


def backwards(apps, schema_editor):
    """Nothing to undo: the previous values were the defect being corrected."""


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0022_rev12_brand_linkedin"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
