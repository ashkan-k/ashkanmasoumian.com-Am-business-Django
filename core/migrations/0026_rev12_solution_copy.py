"""Repair leftover Arabic solution copy on existing databases.

Two AM solution rows still carried unfinished or misplaced Arabic:
AM Launch used a Services menu label as its tagline, AM Boost showed an
unfinished-translation marker, and AM Launch signals listed homepage
"Why AM Business" bullets.  The approved translations already live in
``core.content``; this migration writes them only over those known leftovers.
"""

from django.db import migrations


def forwards(apps, schema_editor):
    from core import repairs

    repairs.normalize_solution_copy(dry_run=False)


def backwards(apps, schema_editor):
    """Nothing to undo: the previous values were the defect being corrected."""


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0025_rev12_lead_context"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
