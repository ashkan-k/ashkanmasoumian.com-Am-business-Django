"""Shared helpers for the review-test screen recordings.

Each recording is a real browser session against the running dev server; the
video is what the reviewer would see on a phone or laptop.  A caption bar
states the review item being demonstrated, so the video is readable without
narration.
"""

import json
import os
import shutil
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

BASE = os.environ.get("AM_BASE", "http://127.0.0.1:8011")
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "deliverables", "videos")

CAPTION_JS = """
({text, rtl}) => {
  if (!document.body || document.contentType.indexOf("html") === -1) return;
  let bar = document.getElementById('__am_caption');
  if (!bar) {
    bar = document.createElement('div');
    bar.id = '__am_caption';
    bar.style.cssText = [
      'position:fixed', 'z-index:2147483647', 'left:0', 'right:0', 'top:0',
      'padding:14px 22px', 'font:600 17px/1.45 Montserrat, Vazirmatn, sans-serif',
      'color:#fff', 'background:linear-gradient(90deg,#530E69,#8E1E4F 70%,#E2A83E)',
      'box-shadow:0 6px 22px rgba(0,0,0,.45)', 'letter-spacing:.01em'
    ].join(';');
    document.body.appendChild(bar);
  }
  bar.style.direction = rtl ? 'rtl' : 'ltr';
  bar.textContent = text;
}
"""

HIGHLIGHT_JS = """
(selector) => {
  document.querySelectorAll('.__am_mark').forEach(el => {
    el.style.outline = '';
    el.style.outlineOffset = '';
    el.classList.remove('__am_mark');
  });
  const el = document.querySelector(selector);
  if (!el) return false;
  el.classList.add('__am_mark');
  el.style.outline = '3px solid #E2A83E';
  el.style.outlineOffset = '4px';
  el.scrollIntoView({block: 'center', behavior: 'smooth'});
  return true;
}
"""


def ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if not exe:
        raise SystemExit("ffmpeg is required to produce mp4 files")
    return exe


class Recorder:
    """One browser session that produces one mp4."""

    def __init__(self, name, width=1440, height=900, mobile=False, rtl=False):
        self.name = name
        self.width = width
        self.height = height
        self.mobile = mobile
        self.rtl = rtl
        os.makedirs(RAW, exist_ok=True)
        os.makedirs(OUT, exist_ok=True)
        self.chapters = []
        self._started_at = None

    def __enter__(self):
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch()
        self.context = self.browser.new_context(
            viewport={"width": self.width, "height": self.height},
            is_mobile=self.mobile, has_touch=self.mobile,
            device_scale_factor=1, locale="en-US",
            record_video_dir=RAW,
            record_video_size={"width": self.width, "height": self.height},
        )
        self.page = self.context.new_page()
        self._started_at = time.time()
        return self

    def __exit__(self, *exc):
        video = self.page.video
        self.context.close()
        path = video.path() if video else None
        self.browser.close()
        self._pw.stop()
        if self.chapters:
            sidecar = os.path.join(OUT, f"{self.name}.chapters.json")
            with open(sidecar, "w", encoding="utf-8") as fh:
                json.dump(self.chapters, fh, ensure_ascii=False, indent=1)
            print(f"  chapters: {sidecar}")
        if path and os.path.exists(path):
            self._to_mp4(path)
        return False

    def _to_mp4(self, webm):
        target = os.path.join(OUT, f"{self.name}.mp4")
        cmd = [
            ffmpeg_exe(), "-y", "-loglevel", "error",
            "-i", webm, "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", target,
        ]
        subprocess.run(cmd, check=True)
        os.remove(webm)
        size = os.path.getsize(target) / 1024 / 1024
        print(f"  video: {target} ({size:.1f} MB)")

    # ── actions ─────────────────────────────────────────────────────────
    def lang(self, code):
        from urllib.parse import urlparse

        host = urlparse(BASE).hostname or "127.0.0.1"
        self.context.add_cookies([{
            "name": "django_language", "value": code,
            "domain": host, "path": "/",
        }])

    def go(self, path, wait=900):
        self.page.goto(BASE + path, wait_until="networkidle", timeout=60000)
        self.page.wait_for_timeout(wait)

    def caption(self, text, rtl=None):
        if self._started_at:
            self.chapters.append({"t": round(time.time() - self._started_at, 1), "text": text})
        self.page.evaluate(CAPTION_JS, {"text": text, "rtl": self.rtl if rtl is None else rtl})

    def mark(self, selector):
        return self.page.evaluate(HIGHLIGHT_JS, selector)

    def wait(self, ms=1200):
        self.page.wait_for_timeout(ms)

    def scroll(self, selector=None, dy=600):
        if selector:
            self.page.evaluate(
                "(s) => document.querySelector(s)?.scrollIntoView({block:'start',behavior:'smooth'})",
                selector)
        else:
            self.page.mouse.wheel(0, dy)
        self.page.wait_for_timeout(900)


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
