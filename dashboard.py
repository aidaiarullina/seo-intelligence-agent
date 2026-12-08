import json
import csv
from pathlib import Path
from html import escape
from site_config import DATA_DIR, SITE_NAME

latest = max(
    DATA_DIR.glob("*/Summary.csv"),
    key=lambda file: file.stat().st_mtime
)

folder = latest.parent

def read_csv(filename):
    with open(folder / filename, encoding="utf-8") as file:
        return list(csv.DictReader(file))

summary = read_csv("Summary.csv")

current = next(r for r in summary if r["Period"] == "Current")
previous = next(r for r in summary if r["Period"] == "Previous")

def number(value):
    return float(value.replace("%", ""))

def card(label):
    c = number(current[label])
    p = number(previous[label])
    change = c - p

    if label == "Position":
        color = "green" if change < 0 else "red"
        description = f"{change:+.2f} positions"

    elif label == "CTR":
        color = "green" if change > 0 else "red"
        description = f"{change:+.2f} pp"

    else:
        color = "green" if change > 0 else "red"
        description = (
            f"{change / p * 100:+.1f}%" if p else "N/A"
        )

    if change == 0:
        color = "gray"

    value = (
        f"{c:.2f}" if label == "Position"
        else current[label]
    )

    return f"""
    <div class="card">
        <p>{label}</p>
        <div class="value">{escape(value)}</div>
        <small style="color:{color}">{description}</small>
    </div>
    """

def make_table(filename, title):
    rows = read_csv(filename)

    if not rows:
        return f"<h2>{title}</h2><p>No data</p>"

    headers = rows[0].keys()

    headings = "".join(
        f"<th>{escape(h)}</th>" for h in headers
    )

    body = ""

    for row in rows:
        cells = "".join(
            f"<td>{escape(str(v or '—'))}</td>"
            for v in row.values()
        )
        body += f"<tr>{cells}</tr>"

    return f"""
    <h2>{title}</h2>
    <div class="table-wrap">
        <table>
            <thead><tr>{headings}</tr></thead>
            <tbody>{body}</tbody>
        </table>
    </div>
    """

def make_recommendations(filename="recommendations.json"):
    path = folder / filename

    if not path.exists():
        return "<p>No recommendations available for this report.</p>"

    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    output = ""

    for item in data["recommendations"]:
        evidence = "<br>".join(
            escape(line) for line in item["evidence"]
        )

        output += f"""
        <div class="card">
            <h3>{escape(item["id"])} — {escape(item["issue"])}</h3>
            <p><b>Priority:</b> {escape(item["priority"].upper())}</p>
            <p><b>Evidence:</b><br>{evidence}</p>
            <p><b>Action:</b> {escape(item["recommended_action"])}</p>
            <p><b>Confidence:</b> {escape(item["confidence"])}</p>
            <p><b>Verification:</b> {escape(item["verification_method"])}</p>
        </div>
        """

    return output
def make_ga4_section():

    if not (folder / "GA4_Summary.csv").exists():
        return "<p>GA4 data is not available for this report.</p>"

    rows = read_csv("GA4_Summary.csv")

    ga4_current = next(
        (r for r in rows if r["Period"] == "Current"),
        {}
    )

    ga4_previous = next(
        (r for r in rows if r["Period"] == "Previous"),
        {}
    )

    metrics = {
        "activeUsers": "Active Users",
        "sessions": "Sessions",
        "engagementRate": "Engagement Rate",
        "keyEvents": "Key Events"
    }

    output = '<div class="cards">'

    for key, label in metrics.items():

        current_value = ga4_current.get(key, "—")
        previous_value = ga4_previous.get(key, "—")

        output += f"""
        <div class="card">
            <p>{label}</p>
            <div class="value">{escape(current_value)}</div>
            <small>Previous: {escape(previous_value)}</small>
        </div>
        """

    output += "</div>"

    if (folder / "GA4_Traffic.csv").exists():
        output += make_table(
            "GA4_Traffic.csv",
            "Traffic Sources"
        )

    if (folder / "GA4_LandingPages.csv").exists():
        output += make_table(
            "GA4_LandingPages.csv",
            "Landing Page Performance"
        )

    return output

def make_pagespeed_section():

    if not (folder / "PageSpeed.csv").exists():
        return "<p>No PageSpeed data available.</p>"

    output = make_table(
        "PageSpeed.csv",
        "Mobile and Desktop Performance"
    )

    if (folder / "PageSpeed_Issues.csv").exists():
        output += make_table(
            "PageSpeed_Issues.csv",
            "Performance and SEO Opportunities"
        )

    return output


def make_technical_section():

    if not (folder / "Technical_Summary.csv").exists():
        return "<p>No technical SEO data available.</p>"

    output = make_table(
        "Technical_Summary.csv",
        "Technical SEO Overview"
    )

    if (folder / "Technical_Issues.csv").exists():
        output += make_table(
            "Technical_Issues.csv",
            "Detected Technical Issues"
        )

    return output

def make_crawler_section():

    if not (folder / "Crawler_Pages.csv").exists():
        return "<p>No crawler data available.</p>"

    return make_table(
        "Crawler_Pages.csv",
        "Discovered Website Pages"
    )

cards = "".join(
    card(metric) for metric in
    ["Clicks", "Impressions", "CTR", "Position"]
)

html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SEO Intelligence Agent</title>

<style>
* {{
    box-sizing: border-box;
}}
body {{
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #1e293b;
    max-width: 1600px;
    margin: auto;
    padding: 32px;
}}
h1 {{
    font-size: 36px;
    color: #0f172a;
    margin-bottom: 8px;
}}
h3 {{
    color: #475569;
}}
h2 {{
    margin-top: 40px;
    font-size: 23px;
    color: #0f172a;
}}
.cards {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 20px;
}}
.card {{
    background: white;
    padding: 24px;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    margin-bottom: 16px;
    box-shadow: 0 3px 12px #00000008;
}}
.value {{
    font-size: 36px;
    font-weight: bold;
    color: #2563eb;
    margin-bottom: 12px;
}}
.table-wrap {{
    overflow-x: auto;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}}
table {{
    width: 100%;
    background: white;
    border-collapse: collapse;
    font-size: 13px;
}}
th, td {{
    padding: 12px;
    border-bottom: 1px solid #e2e8f0;
    text-align: left;
}}
th {{
    background: #1e293b;
    color: white;
    min-width: 90px;
}}
th:first-child, td:first-child {{
    min-width: 200px;
    overflow-wrap: anywhere;
}}
tbody tr:nth-child(even) {{
    background: #f8fafc;
}}
tbody tr:hover {{
    background: #eff6ff;
}}
small {{
    font-weight: bold;
}}
</style>
</head>

<body>

<h1>SEO Intelligence Agent</h1>
<h3>{escape(SITE_NAME)} — Performance Dashboard</h3>

<p>Current: {current["Start Date"]} — {current["End Date"]}</p>
<p>Previous: {previous["Start Date"]} — {previous["End Date"]}</p>

<div class="cards">
    {cards}
</div>

{make_table("Queries.csv", "Keyword Performance")}
{make_table("Pages.csv", "Page Performance")}
{make_table("Devices.csv", "Device Performance")}

<h2>Google Analytics 4 — Website Performance</h2>
<p>All traffic channels</p>

{make_ga4_section()}
<h2>PageSpeed Insights — Technical Performance</h2>
<p>Simulated Lighthouse performance measurements</p>

{make_pagespeed_section()}
<h2>Technical SEO Audit — Screaming Frog</h2>
<p>Analysis of the latest manually imported crawl report.</p>

{make_technical_section()}
<h2>Automated Python SEO Crawler</h2>
<p>Lightweight technical monitoring of internal URLs.</p>

{make_crawler_section()}


<h2>Automatic SEO Recommendations</h2>
{make_recommendations("automatic_recommendations.json")}

<h2>AI SEO Recommendations</h2>
{make_recommendations()}

</body>
</html>
"""

(DATA_DIR / "dashboard.html").write_text(html, encoding="utf-8")

print("Dashboard updated successfully!")