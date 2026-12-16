"""Apply the client-review repairs (27 Aban 1405) to the live database.

The review was written against the deployed demo, whose database was seeded
by two commands that disagreed about the menu and the footer.  This command
brings any existing installation in line with the approved content:

    python _dev_manage.py repair_review_findings --dry-run
    python _dev_manage.py repair_review_findings --backup-dir _work/backups

It is idempotent: running it on a clean database reports "no changes".
"""

import os

from django.core.management.base import BaseCommand

from core.repairs import repair_review_findings


class Command(BaseCommand):
    help = "Repair every finding from the AM Business client review (menu, footer, translations)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run", action="store_true",
            help="Report what would change and roll everything back.",
        )
        parser.add_argument(
            "--backup-dir", default=os.path.join("_work", "backups"),
            help="Where removed navigation rows are archived as JSON.",
        )
        parser.add_argument(
            "--keep-labels", action="store_true",
            help="Keep menu labels an editor changed by hand instead of "
                 "restoring the approved wording.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        report = repair_review_findings(
            dry_run=dry_run, backup_dir=options["backup_dir"] or None,
            force_labels=not options.get("keep_labels"),
        )

        prefix = "would change" if dry_run else "changed"

        strings = report["strings"]
        if strings:
            self.stdout.write(f"Text repairs: {len(strings)} field(s) {prefix}")
            for item in strings[:40]:
                self.stdout.write(
                    f"  - {item['model']}#{item['pk']}.{item['field']}: "
                    f"{item['before'][:60]!r} -> {item['after'][:60]!r}"
                )
            if len(strings) > 40:
                self.stdout.write(f"  … and {len(strings) - 40} more")
        else:
            self.stdout.write("Text repairs: none needed")

        nav = report["navigation"]
        self.stdout.write(
            "Navigation: created {c}, updated {u}, removed {d}, sub-items fixed {s}".format(
                c=len(nav["created"]), u=len(nav["updated"]),
                d=len(nav["deleted"]), s=len(nav["children_reset"]),
            )
        )
        for item in nav["created"]:
            self.stdout.write(f"  + {item}")
        for item in nav["updated"]:
            self.stdout.write(f"  ~ {item['url']} -> {', '.join(item['fields'])}")
        for item in nav["deleted"]:
            self.stdout.write(f"  - #{item['id']} {item['title_en']!r} {item['url']}")
        for item in nav["children_reset"]:
            self.stdout.write(f"  ~ sub {item['url']} -> {', '.join(item['fields'])}")

        site = report["site_settings"]
        self.stdout.write(
            "Site settings: " + (", ".join(site["updated"]) if site["updated"] else "none needed")
        )

        leader = report["leadership"]
        self.stdout.write(
            "Leadership profile: " + (", ".join(leader["updated"]) if leader["updated"] else "none needed")
        )

        roster = report["leadership_roster"]
        self.stdout.write(
            "Leadership roster: {u} field(s) updated, {d} legacy card(s) removed{created}".format(
                u=len(roster.get("updated") or []),
                d=len(roster.get("deleted") or []),
                created=", founder card created" if roster.get("created") else "",
            )
        )
        for item in roster.get("deleted") or []:
            self.stdout.write(f"  - #{item['id']} {item['title_en']!r}")

        colours = report["brand_colours"]["updated"]
        self.stdout.write(
            "Brand colours (Rev 1.2): " + (f"{len(colours)} value(s) {prefix}" if colours else "none needed")
        )

        social = report["social_profiles"]["updated"]
        self.stdout.write(
            "Social profiles (Rev 1.2): " + (", ".join(social) if social else "none needed")
        )

        solutions = report["solution_copy"]["updated"]
        self.stdout.write(
            "Solution copy (Rev 1.2): " + (", ".join(solutions) if solutions else "none needed")
        )

        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run — nothing was written."))
        else:
            self.stdout.write(self.style.SUCCESS("Review repairs applied."))
