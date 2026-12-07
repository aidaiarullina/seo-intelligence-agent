import requests
import csv
from pathlib import Path
from site_config import WEBSITE, DATA_DIR

API_KEY = Path("pagespeed_key.txt").read_text(
    encoding="utf-8"
).strip()

API_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

latest = max(
    DATA_DIR.glob("*/Summary.csv"),
    key=lambda file: file.stat().st_mtime
)

folder = latest.parent

results = []
issues = []

for strategy in ["mobile", "desktop"]:

    print(f"Analyzing {strategy} performance...")

    try:
        response = requests.get(
            API_URL,
            params={
                "key": API_KEY,
                "url": WEBSITE,
                "strategy": strategy,
                "category": [
                    "performance",
                    "seo",
                    "accessibility"
                ]
            },
            timeout=180
        )
    except requests.RequestException:
        raise SystemExit("PageSpeed connection failed.")

    if response.status_code != 200:
        raise SystemExit(
            f"PageSpeed API error: HTTP {response.status_code}"
        )

    data = response.json()
    lighthouse = data["lighthouseResult"]
    categories = lighthouse["categories"]
    audits = lighthouse["audits"]

    def get_score(name):
        score = categories.get(name, {}).get("score")
        return round(score * 100) if score is not None else ""

    def get_metric(name):
        return audits.get(name, {}).get("displayValue", "")

    results.append([
        strategy,
        get_score("performance"),
        get_score("accessibility"),
        get_score("seo"),
        get_metric("first-contentful-paint"),
        get_metric("largest-contentful-paint"),
        get_metric("cumulative-layout-shift"),
        get_metric("total-blocking-time"),
        get_metric("speed-index")
    ])

    for category_name, category in categories.items():

        for ref in category.get("auditRefs", []):

            audit = audits.get(ref["id"], {})
            score = audit.get("score")

            if score is not None and score < 0.9:

                issues.append([
                    strategy,
                    category_name,
                    audit.get("title", ""),
                    audit.get("displayValue", ""),
                    audit.get("description", "")
                ])

with open(folder / "PageSpeed.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Device", "Performance", "Accessibility",
        "SEO", "FCP", "LCP", "CLS", "TBT", "Speed Index"
    ])

    writer.writerows(results)

with open(folder / "PageSpeed_Issues.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Device", "Category", "Issue",
        "Value", "Recommendation"
    ])

    writer.writerows(issues)

print("Saved: PageSpeed.csv")
print("Saved: PageSpeed_Issues.csv")
print("PageSpeed analysis completed successfully!")