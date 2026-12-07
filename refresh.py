import subprocess
import sys
import os
import json
import argparse
from pathlib import Path

folder = Path(__file__).resolve().parent

with open(folder / "sites.json", encoding="utf-8") as file:
    sites = json.load(file)

parser = argparse.ArgumentParser(
    description="SEO Intelligence Agent"
)

parser.add_argument(
    "--site",
    choices=list(sites.keys()),
    default="aida_beauty"
)

args = parser.parse_args()

environment = os.environ.copy()
environment["SEO_SITE"] = args.site

print(f"Selected website: {sites[args.site]['name']}")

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
        env=environment,
        check=True
    )

print("SEO Intelligence Agent completed successfully!")