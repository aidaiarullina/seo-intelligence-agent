import os
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
import csv
from pathlib import Path
from site_config import GA4_PROPERTY_ID, DATA_DIR

SCOPES = [
    "https://www.googleapis.com/auth/analytics.readonly"
]

PROPERTY_ID = GA4_PROPERTY_ID

credentials = None

if os.path.exists("ga4_token.json"):
    credentials = Credentials.from_authorized_user_file(
        "ga4_token.json", SCOPES
    )

if not credentials or not credentials.valid:

    if credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
        except RefreshError:
            credentials = None

    if not credentials or not credentials.valid:

        if os.environ.get("SEO_SCHEDULED") == "1":
            raise SystemExit("GA4 authorization required.")

        flow = InstalledAppFlow.from_client_secrets_file(
            "credentials.json", SCOPES
        )

        credentials = flow.run_local_server(port=0)

    fd = os.open(
        "ga4_token.json",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o600
    )

    with os.fdopen(fd, "w") as token:
        token.write(credentials.to_json())

    os.chmod("ga4_token.json", 0o600)

service = build(
    "analyticsdata", "v1beta",
    credentials=credentials
)


latest = max(
    DATA_DIR.glob("*/Summary.csv"),
    key=lambda file: file.stat().st_mtime
)

folder = latest.parent

with open(latest, encoding="utf-8") as file:
    periods = list(csv.DictReader(file))

metrics = [
    "activeUsers",
    "sessions",
    "engagementRate",
    "keyEvents"
]

exports = {
    "GA4_Summary.csv": [],
    "GA4_Traffic.csv": ["sessionDefaultChannelGroup"],
    "GA4_LandingPages.csv": ["landingPage"]
}

for filename, dimensions in exports.items():

    with open(folder / filename, "w",
              newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Period", "Start Date", "End Date",
            *dimensions, *metrics
        ])

        for period in periods:

            report = service.properties().runReport(
                property=f"properties/{PROPERTY_ID}",
                body={
                    "dateRanges": [{
                        "startDate": period["Start Date"],
                        "endDate": period["End Date"]
                    }],
                    "dimensions": [
                        {"name": d} for d in dimensions
                    ],
                    "metrics": [
                        {"name": m} for m in metrics
                    ],
                    "limit": 10000
                }
            ).execute()

            for row in report.get("rows", []):

                dimension_values = [
                    v["value"]
                    for v in row.get("dimensionValues", [])
                ]

                metric_values = [
                    v["value"]
                    for v in row["metricValues"]
                ]

                metric_values[2] = (
                    f"{float(metric_values[2]):.2%}"
                )

                writer.writerow([
                    period["Period"],
                    period["Start Date"],
                    period["End Date"],
                    *dimension_values,
                    *metric_values
                ])

    print(f"Saved: {filename}")

print("GA4 data collection completed successfully!")