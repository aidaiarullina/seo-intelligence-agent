import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent

with open(ROOT / "sites.json", encoding="utf-8") as file:
    sites = json.load(file)

SITE_ID = os.environ.get("SEO_SITE", "aida_beauty")

if SITE_ID not in sites:
    raise ValueError(f"Unknown website: {SITE_ID}")

SITE = sites[SITE_ID]

SITE_NAME = SITE["name"]
WEBSITE = SITE["website"]
GSC_PROPERTY = SITE["gsc_property"]
GA4_PROPERTY_ID = SITE["ga4_property_id"]

DATA_DIR = ROOT / "data" / SITE_ID