"""Create the per-task deliverable folders and move each video next to its reports."""
import io
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                 # _work/ -> project root
DELIV = os.path.join(ROOT, "deliverables")
VIDEOS = os.path.join(DELIV, "videos")

TASKS = ["T1-urgent-fixes", "T2-profile-alignment", "T3-forms-and-details",
         "T4-translations", "T5-scenario-simulation"]

for name in TASKS:
    target = os.path.join(DELIV, name)
    os.makedirs(target, exist_ok=True)
    for suffix in (".mp4", ".chapters.json"):
        src = os.path.join(VIDEOS, name + suffix)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(target, name + suffix))
            print("copied", name + suffix)
        else:
            print("missing", src)

if os.path.isdir(VIDEOS):
    shutil.rmtree(VIDEOS)
    print("removed", VIDEOS)

with io.open(os.path.join(DELIV, "reports", "review-check.json"), encoding="utf-8") as fh:
    data = json.load(fh)
print("checks:", data["passed"], "/", data["total"])
