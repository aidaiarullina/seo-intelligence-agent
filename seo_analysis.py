import csv
import json
from pathlib import Path
from site_config import DATA_DIR

latest = max(
    DATA_DIR.glob("*/Summary.csv"),
    key=lambda file: file.stat().st_mtime
)

folder = latest.parent
recommendations = []

def read_csv(filename):
    with open(folder / filename, encoding="utf-8") as file:
        return list(csv.DictReader(file))

def add_recommendation(priority, issue, evidence, action, confidence):
    recommendations.append({
        "id": f"AUTO-{len(recommendations) + 1:03d}",
        "priority": priority,
        "issue": issue,
        "evidence": [evidence],
        "recommended_action": action,
        "confidence": confidence,
        "verification_method": "Compare the next 28-day report."
    })

# Check overall data volume

summary = read_csv("Summary.csv")
current = next(r for r in summary if r["Period"] == "Current")

if float(current["Impressions"]) < 100:
    add_recommendation(
        "high",
        "Limited SEO performance data",
        f'{current["Impressions"]} impressions in 28 days.',
        "Collect more data before making major SEO changes.",
        "high"
    )

# Analyze search queries

for row in read_csv("Queries.csv"):

    query = row["query"]

    if not row["Last 28 days Impressions"]:
        continue

    impressions = float(row["Last 28 days Impressions"])

    ctr = float(
        row["Last 28 days CTR"].replace("%", "")
    )

    position = float(row["Last 28 days Position"])

    if impressions >= 100 and ctr < 2:
        add_recommendation(
            "high",
            f"Low CTR: {query}",
            f"{impressions} impressions, CTR {ctr}%.",
            "Review search intent, title and description.",
            "medium"
        )

    if 4 <= position <= 20 and impressions >= 10:
        add_recommendation(
            "medium",
            f"Ranking opportunity: {query}",
            f"Average position {position:.2f}.",
            "Review content relevance and internal linking.",
            "medium"
        )

# Analyze page performance

for row in read_csv("Pages.csv"):

    if not row["Last 28 days Impressions"]:
        continue

    impressions = float(row["Last 28 days Impressions"])
    clicks = float(row["Last 28 days Clicks"])

    if impressions >= 10 and clicks == 0:
        add_recommendation(
            "low",
            "Exploratory page opportunity",
            f'{row["page"]}: {impressions} impressions, zero clicks.',
            "Investigate search intent before modifying the page.",
            "low"
        )

# GA4 analysis

if (folder / "GA4_Summary.csv").exists():

    for row in read_csv("GA4_Summary.csv"):

        if row["Period"] == "Current":

            if float(row["keyEvents"]) == 0:
                add_recommendation(
                    "medium",
                    "No recorded GA4 key events",
                    f'{row["sessions"]} sessions and zero key events.',
                    "Verify contact, booking and conversion tracking.",
                    "medium"
                )


# PageSpeed analysis

if (folder / "PageSpeed.csv").exists():

    for row in read_csv("PageSpeed.csv"):

        score = row.get("Performance", "")

        if score and float(score) < 90:
            add_recommendation(
                "medium",
                f'{row["Device"]} performance opportunity',
                f'Performance score: {score}/100.',
                "Review Lighthouse performance findings.",
                "medium"
            )


# Screaming Frog technical analysis

technical_urls = set()

if (folder / "Technical_Issues.csv").exists():

    for row in read_csv("Technical_Issues.csv"):

        technical_urls.add(row["URL"])

        add_recommendation(
            row["Priority"].lower(),
            row["Issue"],
            f'Imported Screaming Frog report: {row["URL"]}',
            row["Recommendation"],
            "medium"
        )


# Python crawler analysis

if (folder / "Crawler_Pages.csv").exists():

    for row in read_csv("Crawler_Pages.csv"):

        status = row.get("Status Code", "")
        url = row["URL"]

        if status.startswith(("4", "5")) and url not in technical_urls:

            add_recommendation(
                "medium",
                f"Crawler detected HTTP {status}",
                url,
                "Verify the response and investigate internal references.",
                "medium"
            )


# Sort recommendations by priority

priority_order = {
    "high": 0,
    "medium": 1,
    "low": 2
}

recommendations.sort(
    key=lambda item: priority_order.get(
        item["priority"], 3
    )
)

# Save automatic analysis

output = {
    "analysis_type": "Rule-based SEO analysis",
    "recommendations": recommendations
}

(folder / "automatic_recommendations.json").write_text(
    json.dumps(output, indent=4),
    encoding="utf-8"
)

print(f"Analysis complete: {len(recommendations)} recommendations.")