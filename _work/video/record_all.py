"""Re-record all five task videos with chapter marks."""
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

SCRIPTS = [
    "t1_urgent.py",
    "t2_profile.py",
    "t3_details.py",
    "t4_translations.py",
    "t5_scenarios.py",
]

for name in SCRIPTS:
    print(f"\n=== {name} ===")
    result = subprocess.run([PY, os.path.join(HERE, name)], cwd=os.path.dirname(os.path.dirname(HERE)))
    if result.returncode != 0:
        print("FAILED", name)
        sys.exit(result.returncode)
print("\nall recordings finished")
