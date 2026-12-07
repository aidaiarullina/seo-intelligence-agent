import csv
from collections import Counter
from site_config import DATA_DIR
from datetime import datetime

source = DATA_DIR / "technical_input" / "internal_all.csv"

if not source.exists():
    raise SystemExit("No Screaming Frog report available.")

latest = max(
    DATA_DIR.glob("*/Summary.csv"),
    key=lambda file: file.stat().st_mtime
)

folder = latest.parent

with open(source, encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

issues = []

def add_issue(url, category, issue, priority, recommendation):

    issues.append([
        url,
        category,
        issue,
        priority,
        recommendation
    ])

status_counts = Counter(
    row.get("Status Code", "") for row in rows
)

html_pages = [
    row for row in rows
    if "text/html" in row.get("Content Type", "").lower()
    and row.get("Status Code") == "200"
]

indexable_pages = [
    row for row in html_pages
    if row.get("Indexability") == "Indexable"
]

titles = Counter(
    row.get("Title 1", "").strip()
    for row in indexable_pages
    if row.get("Title 1", "").strip()
)

for row in rows:

    url = row.get("Address", "")
    status = row.get("Status Code", "")

    if status.startswith(("4", "5")):
        add_issue(
            url,
            "HTTP Status",
            f"HTTP {status}",
            "High",
            "Investigate the error and verify active references."
        )

for row in indexable_pages:

    url = row.get("Address", "")
    title = row.get("Title 1", "").strip()

    if "Title 1" in row and not title:
        add_issue(
            url,
            "Metadata",
            "Missing title tag",
            "High",
            "Create a unique descriptive title."
        )

    if title and titles[title] > 1:
        add_issue(
            url,
            "Metadata",
            "Duplicate title tag",
            "Medium",
            "Review page intent and title uniqueness."
        )

    if "Meta Description 1" in row and not row["Meta Description 1"].strip():
        add_issue(
            url,
            "Metadata",
            "Missing meta description",
            "Medium",
            "Write a relevant meta description."
        )

    if "H1-1" in row and not row["H1-1"].strip():
        add_issue(
            url,
            "Headings",
            "Missing H1",
            "Medium",
            "Review the page's main heading."
        )

with open(folder / "Technical_Summary.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerows([
        ["Metric", "Value"],
        ["Data Source", "Screaming Frog"],
        ["Source File Modified", datetime.fromtimestamp(
            source.stat().st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S")],
        ["Discovered URLs", len(rows)],
        ["Successful HTML Pages", len(html_pages)],
        ["Indexable HTML Pages", len(indexable_pages)],
        ["HTTP 200", status_counts["200"]],
        ["HTTP 301", status_counts["301"]],
        ["HTTP 404", status_counts["404"]],
        ["Detected Issues", len(issues)]
    ])
# Duplicate meta descriptions

descriptions = Counter(
    row.get("Meta Description 1", "").strip()
    for row in indexable_pages
    if row.get("Meta Description 1", "").strip()
)

for row in indexable_pages:

    url = row.get("Address", "")
    description = row.get("Meta Description 1", "").strip()

    if description and descriptions[description] > 1:
        add_issue(
            url,
            "Metadata",
            "Duplicate meta description",
            "Medium",
            "Review and create a unique description."
        )

# Canonical target errors

status_by_url = {
    row.get("Address", ""): row.get("Status Code", "")
    for row in rows
}

for row in html_pages:

    url = row.get("Address", "")
    canonical = row.get("Canonical Link Element 1", "").strip()

    target_status = status_by_url.get(canonical, "")

    if canonical and target_status.startswith(("4", "5")):
        add_issue(
            url,
            "Canonical",
            f"Canonical target returns HTTP {target_status}",
            "High",
            "Verify and correct the canonical target."
        )

# Potential duplicate content

hashes = Counter(
    row.get("Hash", "").strip()
    for row in html_pages
    if row.get("Hash", "").strip()
)

for row in html_pages:

    page_hash = row.get("Hash", "").strip()

    if page_hash and hashes[page_hash] > 1:
        add_issue(
            row.get("Address", ""),
            "Duplicate Content",
            "Matching page content hash",
            "Medium",
            "Review canonicalization and URL consolidation."
        )

# Internal linking opportunities

for row in indexable_pages:

    inlinks = row.get("Unique Inlinks", "").strip()

    if inlinks.isdigit() and int(inlinks) < 2:
        add_issue(
            row.get("Address", ""),
            "Internal Linking",
            f"Only {inlinks} unique internal inlinks",
            "Low",
            "Review opportunities for relevant internal links."
        )

with open(folder / "Technical_Issues.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "URL", "Category", "Issue",
        "Priority", "Recommendation"
    ])

    writer.writerows(issues)

print("Saved: Technical_Summary.csv")
print("Saved: Technical_Issues.csv")
print(f"Technical analysis complete: {len(issues)} issues.")