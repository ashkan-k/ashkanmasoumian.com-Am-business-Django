"""Read the chapter sidecars and print a markdown table (UTF-8 safe)."""
import glob
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
VIDEOS = os.path.join(ROOT, "deliverables", "videos")

for path in sorted(glob.glob(os.path.join(VIDEOS, "*.chapters.json"))):
    name = os.path.basename(path).replace(".chapters.json", "")
    with io.open(path, encoding="utf-8") as fh:
        rows = json.load(fh)
    print(f"=== {name} ({len(rows)} chapters) ===")
    for row in rows:
        print(f"  {row['t']:>6.1f}  {row['text']}")
