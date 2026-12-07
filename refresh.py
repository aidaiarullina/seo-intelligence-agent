import subprocess
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent

steps = [
    ("Collecting SEO data", "gsc_connection.py"),
    ("Collecting GA4 data", "ga4_connection.py"),
    ("Analyzing SEO data", "seo_analysis.py"),
    ("Updating dashboard", "dashboard.py")
]

for message, script in steps:
    print(f"{message}...")

    subprocess.run(
        [sys.executable, script],
        cwd=folder,
        check=True
    )

print("SEO Intelligence Agent completed successfully!")