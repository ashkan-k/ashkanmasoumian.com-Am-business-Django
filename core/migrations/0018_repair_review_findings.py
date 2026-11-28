"""Apply the client-review repairs to every existing database.

The review (27 Aban 1405 / Nov 2026) was written against the deployed demo,
whose rows came from two seed commands that disagreed.  A fresh install gets
the corrected content from code, but an installation that already has rows
needs this data migration — and the same routines are exposed as
``manage.py repair_review_findings`` for later re-runs.

The repair itself runs in ``0021``: it reads the current Site Settings model,
which gains columns in ``0019``, so running it here would fail on a server
that has not applied ``0019`` yet.
"""

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0017_review_fixes"),
    ]

    operations = []
