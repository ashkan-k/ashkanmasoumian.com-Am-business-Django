"""Run the client-review repairs once the full schema exists.

Placed after ``0019`` (new columns) and ``0020`` (seeded legal blocks) so the
repair can read and write every model it touches.  Idempotent: on a database
that is already clean it reports nothing and changes nothing.
"""

from django.db import migrations


def forwards(apps, schema_editor):
    from core import repairs

    repairs.repair_review_findings(dry_run=False)


def backwards(apps, schema_editor):
    """Nothing to undo: the previous values were the defect the client reported."""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0020_seed_admin_content"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
