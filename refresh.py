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
    ("Analyzing PageSpeed", "pagespeed_connection.py"),
    ("Analyzing technical SEO", "technical_analysis.py"),
    ("Crawling website", "seo_crawler.py"),
    ("Analyzing SEO data", "seo_analysis.py"),
    ("Updating dashboard", "dashboard.py")
]

for message, script in steps:

    print(f"{message}...", flush=True)

    result = subprocess.run(
        [sys.executable, script],
        cwd=folder,
        env=environment
    )

    if result.returncode != 0:

        if script in [
            "pagespeed_connection.py",
            "technical_analysis.py",
            "seo_crawler.py"
        ]:
            print(f"Warning: {script} unavailable. Continuing...")
        else:
            raise SystemExit(f"Workflow failed: {script}")

print("SEO Intelligence Agent completed successfully!")