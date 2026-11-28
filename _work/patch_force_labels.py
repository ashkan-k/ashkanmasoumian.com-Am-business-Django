"""Enforce the approved menu labels, not just the row order."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, pairs):
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8", newline="").read()
    crlf = "\r\n" in src
    if crlf:
        src = src.replace("\r\n", "\n")
    for old, new in pairs:
        assert src.count(old) == 1, (path, src.count(old), old[:70])
        src = src.replace(old, new)
    if crlf:
        src = src.replace("\n", "\r\n")
    io.open(full, "w", encoding="utf-8", newline="").write(src)
    print("patched", path)


# ── repairs: force the approved labels on canonical destinations ─────────
patch("core/repairs.py", [
    ('''def normalize_navigation(dry_run=False, backup_dir=None):
    """Make the menu exactly the approved six items + four Services anchors.

    Idempotent: a correct menu is left untouched.  Deleted rows are written to
    ``backup_dir`` as JSON before removal, so nothing is lost silently.
    """''',
     '''def normalize_navigation(dry_run=False, backup_dir=None, force_labels=True):
    """Make the menu exactly the approved six items + four Services anchors.

    ``force_labels`` rewrites the three labels of every canonical destination
    to the wording the client approved.  The deployed demo called /work/
    "Portfolio" and /contact/ "Contact Us"; both are the same pages, so the
    label is what has to change.  Pass ``force_labels=False`` to keep labels
    an editor has since changed by hand.

    Idempotent: a correct menu is left untouched.  Deleted rows are written to
    ``backup_dir`` as JSON before removal, so nothing is lost silently.
    """'''),

    ('''        keep, extras = rows[0], rows[1:]
        field_changes = []
        if keep.title_en != item["en"] and _is_placeholder(keep.title_en):
            keep.title_en = item["en"]
            field_changes.append("title_en")
        if (not keep.title_ar) or _is_placeholder(keep.title_ar):
            keep.title_ar = item["ar"]
            field_changes.append("title_ar")
        if (not keep.title_fa) or _is_placeholder(keep.title_fa):
            keep.title_fa = item["fa"]
            field_changes.append("title_fa")''',
     '''        keep, extras = rows[0], rows[1:]
        field_changes = []
        for lang in ("en", "fa", "ar"):
            field = f"title_{lang}"
            current = (getattr(keep, field) or "").strip()
            wanted = item[lang]
            replace = force_labels or (not current) or _is_placeholder(current)
            if replace and current != wanted:
                setattr(keep, field, wanted)
                field_changes.append(field)'''),
])

# ── command: --keep-labels ──────────────────────────────────────────────
patch("core/management/commands/repair_review_findings.py", [
    ('''        parser.add_argument(
            "--backup-dir", default=os.path.join("_work", "backups"),
            help="Where removed navigation rows are archived as JSON.",
        )''',
     '''        parser.add_argument(
            "--backup-dir", default=os.path.join("_work", "backups"),
            help="Where removed navigation rows are archived as JSON.",
        )
        parser.add_argument(
            "--keep-labels", action="store_true",
            help="Keep menu labels an editor changed by hand instead of "
                 "restoring the approved wording.",
        )'''),
    ('''        report = repair_review_findings(
            dry_run=dry_run, backup_dir=options["backup_dir"] or None
        )''',
     '''        report = repair_review_findings(
            dry_run=dry_run, backup_dir=options["backup_dir"] or None,
            force_labels=not options.get("keep_labels"),
        )'''),
])

# ── thread the flag through ─────────────────────────────────────────────
patch("core/repairs.py", [
    ('''@transaction.atomic
def repair_review_findings(dry_run=False, backup_dir=None):
    """Run every repair; safe to call on every deploy."""
    if dry_run:
        # Don't let a dry run touch the database at all.
        with transaction.atomic():
            report = _run_all(dry_run=True, backup_dir=backup_dir)
            transaction.set_rollback(True)
        return report
    return _run_all(dry_run=False, backup_dir=backup_dir)''',
     '''@transaction.atomic
def repair_review_findings(dry_run=False, backup_dir=None, force_labels=True):
    """Run every repair; safe to call on every deploy."""
    if dry_run:
        # Don't let a dry run touch the database at all.
        with transaction.atomic():
            report = _run_all(dry_run=True, backup_dir=backup_dir,
                              force_labels=force_labels)
            transaction.set_rollback(True)
        return report
    return _run_all(dry_run=False, backup_dir=backup_dir, force_labels=force_labels)'''),
    ('''def _run_all(dry_run=False, backup_dir=None):
    return {
        "strings": apply_string_fixes(dry_run=dry_run),
        "navigation": normalize_navigation(dry_run=dry_run, backup_dir=backup_dir),''',
     '''def _run_all(dry_run=False, backup_dir=None, force_labels=True):
    return {
        "strings": apply_string_fixes(dry_run=dry_run),
        "navigation": normalize_navigation(dry_run=dry_run, backup_dir=backup_dir,
                                           force_labels=force_labels),'''),
])
