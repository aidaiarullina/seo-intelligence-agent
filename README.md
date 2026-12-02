# SEO Intelligence Agent

An SEO automation application combining Python,
Google Search Console API, rule-based analysis,
and AI-assisted SEO recommendations.

## Features

- Google Search Console API integration
- OAuth 2.0 read-only authorization
- Automated SEO data collection
- Comparative 28-day performance analysis
- Keyword, page, and device reporting
- Historical report storage
- Automated SEO recommendations
- AI-assisted SEO analysis
- HTML performance dashboard
- One-command workflow execution
- Local weekly scheduled reporting

## Technologies

Python, HTML, CSS, REST API, OAuth 2.0,
CSV, JSON, Git, Google Search Console,
ChatGPT and Screaming Frog.

## Project Structure

| File | Purpose |
|---|---|
| gsc_connection.py | Collects SEO data |
| seo_analysis.py | Generates rule-based recommendations |
| dashboard.py | Creates the HTML dashboard |
| refresh.py | Coordinates the automated workflow |
| requirements.txt | Python dependencies |

## Getting Started

Requires Python 3.13 and access to a verified
Google Search Console property.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Configure Google Cloud OAuth credentials and
set your Search Console property in gsc_connection.py.

Run the application:

```bash
python refresh.py
```

Open dashboard.html to view the generated report.

## Security

- Read-only Google Search Console access.
- Credentials and authorization tokens are excluded from Git.
- Private SEO reports are stored locally.
- No automatic website modifications.

## Current Limitations

- Advanced AI recommendations are manually imported.
- Scheduled reporting requires a running Mac and valid authorization.
- Technical SEO analysis uses separate Screaming Frog exports.
- SEO recommendations require human review.

## Author

Aida

SEO Specialist | SEO Automation | Software Quality Assurance