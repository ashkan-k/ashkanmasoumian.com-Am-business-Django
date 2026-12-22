"""Language cookie must follow the base URL's host (public domain included)."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness.py")
src = io.open(PATH, encoding="utf-8", newline="").read()

old = '''    def lang(self, code):
        self.context.add_cookies([{
            "name": "django_language", "value": code,
            "domain": "127.0.0.1", "path": "/",
        }])'''
new = '''    def lang(self, code):
        from urllib.parse import urlparse

        host = urlparse(BASE).hostname or "127.0.0.1"
        self.context.add_cookies([{
            "name": "django_language", "value": code,
            "domain": host, "path": "/",
        }])'''

assert old in src, "lang() not found"
src = src.replace(old, new)
io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("language cookie now follows the host")
