"""Move the two new videos into their own task folders."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DELIV = os.path.join(ROOT, "deliverables")
VIDEOS = os.path.join(DELIV, "videos")

for name in ("T6-admin-coverage", "T7-deployment"):
    target = os.path.join(DELIV, name)
    os.makedirs(target, exist_ok=True)
    for suffix in (".mp4", ".chapters.json"):
        src = os.path.join(VIDEOS, name + suffix)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(target, name + suffix))
            print("copied", name + suffix)
        else:
            print("missing", src)

if os.path.isdir(VIDEOS) and not os.listdir(VIDEOS):
    os.rmdir(VIDEOS)
    print("removed empty videos folder")
else:
    print("videos folder still has:", os.listdir(VIDEOS) if os.path.isdir(VIDEOS) else "gone")
