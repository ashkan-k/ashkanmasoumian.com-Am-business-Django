"""Add a reusable, idempotent dashboard login to the harness."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness.py")
src = io.open(PATH, encoding="utf-8", newline="").read()

addition = '''

DASHBOARD_USER = "review.demo"
DASHBOARD_PASSWORD = "ReviewDemo!2026"


def login(page):
    """Sign in to the dashboard; a no-op when the session already exists."""
    page.goto(BASE + "/accounts/login/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(500)
    if page.query_selector("input[name='username']") is None:
        return False  # already signed in
    page.fill("input[name='username']", DASHBOARD_USER)
    page.fill("input[name='password']", DASHBOARD_PASSWORD)
    page.click("button[type='submit']")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)
    return True
'''

if "def login(page):" not in src:
    src = src.rstrip("\n") + "\n" + addition
    io.open(PATH, "w", encoding="utf-8", newline="").write(src)
    print("harness: login added")
else:
    print("harness: login already present")
