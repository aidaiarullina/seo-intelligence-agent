import requests
import csv
import time

from collections import deque
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
from site_config import WEBSITE, DATA_DIR

MAX_URLS = 30
USER_AGENT = "SEOIntelligenceAgent/2.0"

headers = {"User-Agent": USER_AGENT}

base = urlsplit(WEBSITE)

robots_url = urljoin(WEBSITE, "/robots.txt")

robots = RobotFileParser()
response = requests.get(
    robots_url,
    headers=headers,
    timeout=15,
    allow_redirects=False
)

if response.status_code == 200:
    robots.parse(response.text.splitlines())
elif response.status_code == 404:
    robots.parse(["User-agent: *", "Disallow:"])
else:
    raise SystemExit("Unable to verify robots.txt.")


class PageParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.title = ""
        self.description = ""
        self.h1_count = 0
        self.canonical = ""
        self.links = []
        self.inside_title = False

    def handle_starttag(self, tag, attrs):

        attrs = dict(attrs)

        if tag == "title":
            self.inside_title = True

        if tag == "h1":
            self.h1_count += 1

        if tag == "meta":
            if attrs.get("name", "").lower() == "description":
                self.description = attrs.get("content", "")

        if tag == "link":
            if "canonical" in attrs.get("rel", "").lower().split():
                self.canonical = attrs.get("href", "")

        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.inside_title = False

    def handle_data(self, data):
        if self.inside_title:
            self.title += data


def normalize_url(url):

    parts = urlsplit(url)

    if parts.scheme != base.scheme or parts.netloc != base.netloc:
        return None

    return urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path or "/",
        "",
        ""
    ))


queue = deque([normalize_url(WEBSITE)])
visited = set()
results = []

delay = max(1, robots.crawl_delay(USER_AGENT) or 1)

while queue and len(visited) < MAX_URLS:

    url = queue.popleft()

    if not url or url in visited:
        continue

    visited.add(url)

    if not robots.can_fetch(USER_AGENT, url):
        results.append([url, "Blocked by robots.txt", "", "", "", ""])
        continue

    print(f"Crawling: {url}")

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=15,
            allow_redirects=False
        )

        parser = PageParser()

        if (
            response.status_code == 200
            and "text/html" in response.headers.get("Content-Type", "")
        ):
            parser.feed(response.text)

            for link in parser.links:
                target = normalize_url(urljoin(url, link))

                if target and target not in visited and target not in queue:
                    queue.append(target)

        results.append([
            url,
            response.status_code,
            parser.title.strip(),
            parser.description,
            parser.h1_count,
            parser.canonical
        ])

    except requests.RequestException:
        results.append([url, "Request error", "", "", "", ""])

    time.sleep(delay)


latest = max(
    DATA_DIR.glob("*/Summary.csv"),
    key=lambda file: file.stat().st_mtime
)

with open(latest.parent / "Crawler_Pages.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "URL", "Status Code", "Title",
        "Meta Description", "H1 Count", "Canonical"
    ])

    writer.writerows(results)

print(f"Crawl completed: {len(results)} URLs.")
print("Saved: Crawler_Pages.csv")