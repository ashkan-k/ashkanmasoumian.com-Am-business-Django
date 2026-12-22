"""Bring an existing founder card onto the approved p.29 biography.

``0023`` already ran the roster repair, but at that point the repair only
replaced *blank* bios.  Databases seeded by the pre-1.2 commands therefore kept
the superseded sentence:

    Founder and CEO of AM Business. Leads strategic direction, corporate
    growth, business development, partnerships and GCC expansion.

Rev 1.2 approves a different sentence, so ``normalize_leadership_roster`` now
also recognises the legacy seed text (in all three languages) and replaces it.
This migration runs that repair once so existing databases match the handoff.
Idempotent: a clean database reports nothing and changes nothing.
"""

from django.db import migrations


def forwards(apps, schema_editor):
    from core import repairs

    repairs.normalize_leadership_roster(dry_run=False)


def backwards(apps, schema_editor):
    """Nothing to undo: the superseded seed sentence is not wanted back."""


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0023_rev12_repairs"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
