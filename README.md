
# SEO Intelligence Agent

Version 2.0

A Python-based SEO automation and reporting application that combines organic search performance, website analytics, technical SEO auditing, website crawling, and automated recommendations.

## Project Objective

To reduce repetitive SEO reporting tasks and consolidate multiple SEO data sources into a single dashboard.


## Real-World Case Study — Aida Beauty

The SEO Intelligence Agent was developed and tested using
[Aida Beauty](https://www.aidahairandmakeup.com/),
a hair and makeup services website in Dublin, California.

The project demonstrates how SEO automation can support
a small local business through:

- Organic search performance monitoring
- Website traffic and engagement analysis
- Technical SEO auditing
- Mobile and desktop performance analysis
- Automated website crawling
- Identification of SEO opportunities
- Prioritized SEO recommendations
- Weekly performance reporting

### Verified Results

During the final end-to-end test on December 7, 2026:

- Five SEO data sources were successfully processed.
- Seven website URLs were crawled.
- Five technical SEO findings were reported.
- Eight automated recommendations were generated.
- The HTML dashboard was successfully updated.
- Background workflow execution was verified.

These results demonstrate the application's functionality,
rather than confirmed growth in organic traffic.


## Features

- Google Search Console API integration
- Google Analytics 4 API integration
- PageSpeed Insights API integration
- Screaming Frog CSV import
- Custom Python website crawler
- Multi-website configuration
- Current vs previous 28-day performance comparison
- Keyword, page and device performance analysis
- Traffic and engagement analysis
- Mobile and desktop performance analysis
- Technical SEO issue detection
- Rule-based SEO recommendations
- AI-assisted recommendations through manual review
- HTML performance dashboard
- Historical report storage
- Automated workflow execution
- macOS scheduling support
- Workflow error handling

## Data Sources

| Source | Purpose |
|---|---|
| Google Search Console | Organic search performance |
| Google Analytics 4 | Traffic, engagement and key events |
| PageSpeed Insights | Lighthouse performance and SEO analysis |
| Screaming Frog | Imported technical SEO audit data |
| Python Crawler | Automated HTML page inspection |

## Project Structure

- gsc_connection.py — Search Console data collection
- ga4_connection.py — Google Analytics data collection
- pagespeed_connection.py — Website performance analysis
- technical_analysis.py — Technical SEO report analysis
- seo_crawler.py — Website crawling
- seo_analysis.py — Automated SEO recommendations
- dashboard.py — HTML dashboard generation
- refresh.py — Complete workflow orchestration
- site_config.py — Website configuration
- sites.example.json — Example website configuration
- requirements.txt — Python dependencies

## Installation

Python 3.13 recommended.

Create a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

Copy the example website configuration:

    cp sites.example.json sites.json

Configure sites.json with your website, Search Console property and GA4 property ID.

Configure Google OAuth credentials and enable the required Google APIs.

Store the PageSpeed Insights API key locally in pagespeed_key.txt.

For Screaming Frog analysis, export internal_all.csv into:

    data/aida_beauty/technical_input/

Use the corresponding website identifier for other projects.

## Running the Application

    python refresh.py --site aida_beauty

The application collects data, performs analysis, generates recommendations and updates the dashboard.

## Workflow

1. Select website configuration.
2. Collect Google Search Console data.
3. Collect Google Analytics 4 data.
4. Analyze website performance using PageSpeed Insights.
5. Analyze imported Screaming Frog data.
6. Crawl website pages.
7. Generate SEO recommendations.
8. Update the HTML dashboard.
9. Save historical reports.

## Security

- Read-only Google OAuth permissions.
- Local credential and token storage.
- API keys excluded from version control.
- Private website configurations excluded from GitHub.
- Analytics reports excluded from GitHub.
- Website analysis does not modify the live website.

## QA Validation

Test date: December 7, 2026

Test website: Aida Beauty

- Python syntax validation: Passed
- Dependency validation: Passed
- Google API integrations: Passed
- Technical SEO analysis: Passed
- Website crawler: Passed
- Recommendation generation: Passed
- Dashboard generation: Passed
- End-to-end workflow: Passed

Latest test results:

- 7 crawled URLs
- 5 technical findings
- 8 automated recommendations

## Limitations

- Google data requires authorized property access.
- API quotas and authentication requirements apply.
- Screaming Frog reports require manual export.
- The Python crawler has a limited crawl scope and does not render JavaScript.
- Automated recommendations require human validation.
- Multi-website configuration is implemented but currently tested on one website.
- Scheduled execution requires local macOS configuration and valid credentials.

## Technologies

Python, Google APIs, OAuth 2.0, REST APIs, CSV, JSON, HTML, CSS, Git and GitHub.

## Author

Aida Iarullina

SEO Specialist | SEO Automation | Technical SEO | Web Analytics

## Development Status

Version 2.0 — End-to-end workflow tested successfully.
