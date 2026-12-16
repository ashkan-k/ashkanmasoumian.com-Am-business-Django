"""Fill leftover English capability labels on FA/AR solution rows.

The four solution records stored the English capability names in
``capabilities_fa`` and ``capabilities_ar``.  The approved translations now
live in ``core.content``; this migration writes them only where the stored
value is blank or still identical to the English list.
"""

from django.db import migrations


def forwards(apps, schema_editor):
    from core import repairs

    repairs.normalize_solution_copy(dry_run=False)


def backwards(apps, schema_editor):
    """Nothing to undo: the previous values were the untranslated leftovers."""


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0026_rev12_solution_copy"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
