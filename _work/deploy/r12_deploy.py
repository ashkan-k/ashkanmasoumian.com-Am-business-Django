"""Rev 1.2 English deploy to the demo server.

Run in order:  python r12_deploy.py backup | upload | migrate | verify
The server keeps its own settings.py, database and media; only code, templates,
static sources and the two new migrations travel.
"""

import io
import os
import sys
import tarfile
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from ssh import connect, run  # noqa: E402

APP = "/var/www/am-business-demo"
PY = f"{APP}/venv/bin/python"
BACKUPS = "/var/www/backups"
STAMP_FILE = os.path.join(HERE, "r12_stamp.txt")

EXCLUDE_DIRS = {".git", ".venv", "venv", "_work", "deliverables", "__pycache__",
                "media", "staticfiles", ".freebuff", "node_modules",
                "screenshots", ".pytest_cache"}
EXCLUDE_FILES = {"db.sqlite3", "get_pip.py", "_probe.py", "_probe2.py",
                 "_probe2.txt", "pdf_handoff_text.txt", "test_dashboard.html",
                 "comprehensive_test.py", "_dev_manage.py"}
EXCLUDE_SUFFIX = (".pyc", ".log", ".mp4", ".bak", ".sqlite3")


def stamp():
    if os.path.exists(STAMP_FILE):
        return io.open(STAMP_FILE, encoding="utf-8").read().strip()
    value = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    io.open(STAMP_FILE, "w", encoding="utf-8").write(value)
    return value


def backup():
    s = stamp()
    with connect() as client:
        commands = [
            f"mkdir -p {BACKUPS}",
            (f"tar czf {BACKUPS}/am-code-{s}.tar.gz -C /var/www "
             f"--exclude='am-business-demo/venv' --exclude='am-business-demo/media' "
             f"--exclude='am-business-demo/staticfiles' --exclude='*.pyc' "
             f"am-business-demo"),
            f"cp -a {APP}/db.sqlite3 {BACKUPS}/db-{s}.sqlite3",
            f"cp -a {APP}/am_business/settings.py {BACKUPS}/settings.py.bak-{s}",
            f"ls -lh {BACKUPS} | tail -5",
            f"sqlite3 {APP}/db.sqlite3 'select count(*) from core_leadershiprole;' 2>/dev/null || echo 'no sqlite3 cli'",
        ]
        for command in commands:
            code, out, err = run(client, command)
            if code != 0:
                raise SystemExit(f"backup failed: {command}\n{err}")
    print("\nbackup stamp:", s)


def pack():
    target = os.path.join(HERE, "r12_upload.tar.gz")
    count = 0
    with tarfile.open(target, "w:gz") as tar:
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            rel_base = os.path.relpath(base, ROOT)
            if rel_base.startswith("tests" + os.sep + "screenshots"):
                dirs[:] = []
                continue
            for name in files:
                if name in EXCLUDE_FILES or name.endswith(EXCLUDE_SUFFIX):
                    continue
                full = os.path.join(base, name)
                rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
                tar.add(full, arcname=rel)
                count += 1
    size = os.path.getsize(target)
    print(f"packed {count} files, {size / 1024 / 1024:.1f} MB -> {target}")
    return target


def upload_and_extract():
    s = stamp()
    local = pack()
    remote_tar = f"/tmp/am-r12-{s}.tar.gz"

    client = connect()
    channel = client.get_transport().open_session()
    channel.exec_command(f"cat > {remote_tar}")
    sent = total = os.path.getsize(local)
    with io.open(local, "rb") as fh:
        while True:
            chunk = fh.read(256 * 1024)
            if not chunk:
                break
            channel.sendall(chunk)
    channel.shutdown_write()
    print("upload exit", channel.recv_exit_status())

    commands = [
        f"ls -lh {remote_tar}",
        f"cd {APP} && tar xzf {remote_tar} && echo extracted",
        # server-specific hosts/TLS/DB settings must win
        f"cp -a {BACKUPS}/settings.py.bak-{s} {APP}/am_business/settings.py",
        f"grep -n 'DEBUG =\\|am-business-demo.ashkanmasoumian.com' {APP}/am_business/settings.py | head -5",
        f"ls {APP}/core/migrations | tail -4",
        f"cd {APP} && venv/bin/python -c 'import django; print(django.get_version())'",
        f"chown -R www:www {APP} --exclude=venv 2>/dev/null || chown -R www:www {APP}",
    ]
    for command in commands:
        code, out, err = run(client, command)
        if code != 0:
            print("!! failed:", command, err)
    client.close()
    print("\nupload complete")


def migrate():
    with connect() as client:
        commands = [
            ("check", f"cd {APP} && {PY} manage.py check"),
            ("pending", f"cd {APP} && {PY} manage.py showmigrations core | tail -4"),
            ("migrate", f"cd {APP} && {PY} manage.py migrate --noinput"),
            ("repairs", f"cd {APP} && {PY} manage.py repair_review_findings"),
            ("collectstatic", f"cd {APP} && {PY} manage.py collectstatic --noinput | tail -3"),
            ("restart", "systemctl restart am-business-demo.service && sleep 5 && systemctl is-active am-business-demo.service"),
            ("health", "curl -sS -o /dev/null -w 'root:%{http_code}\\n' http://127.0.0.1:8010/"),
            ("pages", "for p in about services solutions work contact page/privacy page/terms sitemap.xml robots.txt; "
                      "do printf '%-16s ' $p; curl -sS -o /dev/null -w '%{http_code}\\n' http://127.0.0.1:8010/$p; done"),
            ("log", "journalctl -u am-business-demo.service -n 15 --no-pager | tail -15"),
        ]
        for label, command in commands:
            print(f"\n===== {label} =====")
            code, out, err = run(client, command)
            if code != 0 and label not in ("log",):
                print("!! failed", label, code, err[:400])


PROBE = (
    "from core.models import SiteSettings, LeadershipRole, SocialLink\n"
    "print('leadership', list(LeadershipRole.objects.values_list('title_en','name_en')), "
    "'roles', LeadershipRole.objects.count())\n"
    "s = SiteSettings.objects.first()\n"
    "print('linkedin', repr(s.footer_linkedin), '| instagram', repr(s.footer_instagram))\n"
    "print('socials', list(SocialLink.objects.values_list('platform','url')))\n"
    "print('address', repr(s.address_en), '| copy', repr(s.copyright_text_en))\n"
)


def verify():
    with connect() as client:
        commands = [
            ("data", f"cd {APP} && {PY} manage.py shell -c \"{PROBE}\""),
            ("home how-we-work", "curl -sS http://127.0.0.1:8010/ "
                                 "| grep -o 'am-step__title\">[^<]*' | sed 's/.*>//'"),
            ("footer socials", "curl -sS http://127.0.0.1:8010/ "
                               "| grep -o 'https://wa.me/[0-9]*\\|linkedin.com/showcase/[a-z0-9]*\\|instagram.com/[a-zA-Z0-9_.]*' | sort -u"),
            ("brand hexes in css", "grep -o '#400a56\\|#ebcd6a\\|#b4751b' "
                                   f"{APP}/staticfiles/frontend/css/theme.css | sort -u"),
            ("old hexes in css", "grep -c '#281333\\|#c5a367\\|#530e69\\|#e2a83e' "
                                 f"{APP}/staticfiles/frontend/css/style.css || true"),
            ("founder copy", "curl -sS http://127.0.0.1:8010/about/ "
                             "| grep -o 'Founder[^<]*\\|Dr\\. Ashkan Masoumian' | sort -u | head -5"),
            ("public https", "curl -sS -o /dev/null -w '%{http_code}\\n' -m 25 "
                             "https://am-business-demo.ashkanmasoumian.com/"),
        ]
        for label, command in commands:
            print(f"\n===== {label} =====")
            run(client, command)


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "backup"
    {"backup": backup, "upload": upload_and_extract,
     "migrate": migrate, "verify": verify}[action]()
