from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from datetime import date, timedelta
from site_config import GSC_PROPERTY, DATA_DIR

SCOPES = [
    "https://www.googleapis.com/auth/webmasters.readonly"
]

import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError

credentials = None

if os.path.exists("token.json"):
    credentials = Credentials.from_authorized_user_file(
        "token.json", SCOPES
    )

if not credentials or not credentials.valid:

    if credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
        except RefreshError:
            credentials = None

    if not credentials or not credentials.valid:

        if os.environ.get("SEO_SCHEDULED") == "1":
            raise SystemExit(
                "Google authorization required. Run refresh.py manually."
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            "credentials.json", SCOPES
        )
        credentials = flow.run_local_server(port=0)

    fd = os.open(
        "token.json",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o600
    )

    with os.fdopen(fd, "w") as token:
        token.write(credentials.to_json())

    os.chmod("token.json", 0o600)

service = build("searchconsole", "v1", credentials=credentials)

response = service.sites().list().execute()

print("Connection successful!")

for site in response.get("siteEntry", []):
    print(site["siteUrl"])

   

site_url = GSC_PROPERTY

end_date = date.today() - timedelta(days=3)
start_date = end_date - timedelta(days=27)

report = service.searchanalytics().query(
    siteUrl=site_url,
    body={
        "startDate": start_date.isoformat(),
        "endDate": end_date.isoformat(),
        "type": "web",
        "dataState": "final"
    }
).execute()

print("SEO Performance Report")
print(report)

import csv
from pathlib import Path
from datetime import datetime

previous_end = start_date - timedelta(days=1)
previous_start = previous_end - timedelta(days=27)

folder = DATA_DIR / datetime.now().strftime(
    "%Y-%m-%d_%H-%M-%S"
)
folder.mkdir(parents=True, exist_ok=True)

exports = {
    "query": "Queries.csv",
    "page": "Pages.csv",
    "device": "Devices.csv"
}

def get_data(dimension, start, end):
    result = service.searchanalytics().query(
        siteUrl=site_url,
        body={
            "startDate": start.isoformat(),
            "endDate": end.isoformat(),
            "dimensions": [dimension],
            "type": "web",
            "dataState": "final",
            "rowLimit": 25000
        }
    ).execute()

    return {
        row["keys"][0]: row
        for row in result.get("rows", [])
    }

for dimension, filename in exports.items():

    current = get_data(dimension, start_date, end_date)
    previous = get_data(dimension, previous_start, previous_end)

    keys = sorted(set(current) | set(previous))

    with open(folder / filename, "w", newline="",
              encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            dimension,
            "Last 28 days Clicks",
            "Previous 28 days Clicks",
            "Last 28 days Impressions",
            "Previous 28 days Impressions",
            "Last 28 days CTR",
            "Previous 28 days CTR",
            "Last 28 days Position",
            "Previous 28 days Position"
        ])

        for key in keys:
            c = current.get(key, {})
            p = previous.get(key, {})

            writer.writerow([
                key,
                c.get("clicks", ""),
                p.get("clicks", ""),
                c.get("impressions", ""),
                p.get("impressions", ""),
                f'{c["ctr"]:.2%}' if c else "",
                f'{p["ctr"]:.2%}' if p else "",
                c.get("position", ""),
                p.get("position", "")
            ])

    print(f"Saved: {filename}")

print(f"Reports saved in: {folder}")
print(f"Current period: {start_date} to {end_date}")
print(f"Previous period: {previous_start} to {previous_end}")

with open(folder / "Summary.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Period", "Start Date", "End Date",
        "Clicks", "Impressions", "CTR", "Position"
    ])

    periods = [
        ("Current", start_date, end_date),
        ("Previous", previous_start, previous_end)
    ]

    for name, start, end in periods:

        result = service.searchanalytics().query(
            siteUrl=site_url,
            body={
                "startDate": start.isoformat(),
                "endDate": end.isoformat(),
                "type": "web",
                "dataState": "final"
            }
        ).execute()

        for row in result.get("rows", []):
            writer.writerow([
                name,
                start,
                end,
                row["clicks"],
                row["impressions"],
                f'{row["ctr"]:.2%}',
                row["position"]
            ])

print("Saved: Summary.csv")