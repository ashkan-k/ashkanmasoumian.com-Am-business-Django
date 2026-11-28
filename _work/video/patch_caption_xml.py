"""Caption injection must survive XML documents (sitemap)."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness.py")
src = io.open(PATH, encoding="utf-8", newline="").read()

old = """({text, rtl}) => {
  let bar = document.getElementById('__am_caption');"""
new = """({text, rtl}) => {
  if (!document.body) return;
  let bar = document.getElementById('__am_caption');"""

assert old in src, "caption snippet not found"
src = src.replace(old, new)
io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("caption guarded")
