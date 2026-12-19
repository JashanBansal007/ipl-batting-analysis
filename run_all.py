"""Fresh-clone entry point: fetch data, build the database, run the analysis."""
import subprocess
import sys

STEPS = ["src/fetch.py", "src/build_db.py", "src/report.py"]
for step in STEPS:
    print(f"\n=== {step} ===", flush=True)
    result = subprocess.run([sys.executable, step])
    if result.returncode != 0:
        sys.exit(f"{step} failed")
