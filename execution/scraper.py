import io
import json
import os
import sys
from datetime import datetime

import requests
from bs4 import BeautifulSoup

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


TARGET_URL = "https://news.ycombinator.com/"

OUTPUT_FILE = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "articles.json")
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; NewsScraper/1.0; "
        "+https://github.com/your-username/news-scraper)"
    )
}

REQUEST_TIMEOUT = 10

# CSS selectors for HN's page structure. Update these if the scraper breaks.
SELECTORS = {
    "story_row":  "tr.athing",
    "title_link": ".titleline > a",
    "subtext":    "td.subtext",
    "score":      ".score",
    "age":        ".age",
}


def fetch_page(url: str) -> BeautifulSoup | None:
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.exceptions.Timeout:
        print(f"[ERROR] Request timed out after {REQUEST_TIMEOUT}s: {url}")
    except requests.exceptions.HTTPError as e:
        print(f"[ERROR] HTTP {e.response.status_code}: {url}")
    except requests.exceptions.ConnectionError:
        print(f"[ERROR] Could not connect to {url}. Check your internet connection.")
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Unexpected error: {e}")
    return None


def parse_articles(soup: BeautifulSoup) -> list[dict]:
    articles = []

    story_rows = soup.select(SELECTORS["story_row"])
    if not story_rows:
        print("[WARN] No story rows found. Selectors may need updating.")
        return articles

    for row in story_rows:
        title_tag = row.select_one(SELECTORS["title_link"])
        if not title_tag:
            continue

        headline = title_tag.get_text(strip=True)
        url = title_tag.get("href", "").strip()

        # HN uses relative URLs for Ask/Show HN posts
        if url.startswith("item?"):
            url = "https://news.ycombinator.com/" + url

        score = None
        published_time = None
        summary = None  # front page listings don't include summaries

        # score and timestamp live in the next <tr> below the story row
        subtext_row = row.find_next_sibling("tr")
        if subtext_row:
            subtext = subtext_row.select_one(SELECTORS["subtext"])
            if subtext:
                score_tag = subtext.select_one(SELECTORS["score"])
                if score_tag:
                    score = score_tag.get_text(strip=True)

                age_tag = subtext.select_one(SELECTORS["age"])
                if age_tag:
                    # prefer the ISO timestamp in the title attr over the relative text
                    published_time = (
                        age_tag.get("title") or age_tag.get_text(strip=True)
                    )

        articles.append({
            "headline":       headline,
            "url":            url,
            "published_time": published_time,
            "score":          score,
            "summary":        summary,
        })

    return articles


def save_to_json(articles: list[dict], path: str) -> None:
    payload = {
        "scraped_at": datetime.utcnow().isoformat() + "Z",
        "source":     TARGET_URL,
        "count":      len(articles),
        "articles":   articles,
    }
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        print(f"\n  Saved {len(articles)} articles → {path}")
    except OSError as e:
        print(f"[ERROR] Could not write file {path}: {e}")


def print_summary(articles: list[dict]) -> None:
    if not articles:
        print("No articles to display.")
        return

    width = 82
    divider = "=" * width
    print("\n" + divider)
    print(f"  HACKER NEWS - FRONT PAGE  ({len(articles)} articles)")
    print(divider)

    for i, article in enumerate(articles, start=1):
        headline = article["headline"]
        url      = article["url"]
        time_str = article.get("published_time") or "N/A"
        score    = article.get("score")          or "N/A"

        display_headline = headline if len(headline) <= 74 else headline[:71] + "..."
        # strip non-ASCII so the terminal doesn't choke on Windows
        safe_headline = display_headline.encode("ascii", errors="replace").decode("ascii")

        print(f"\n  {i:>2}. {safe_headline}")
        print(f"       Score  : {score}")
        print(f"       Posted : {time_str}")
        print(f"       URL    : {url}")

    print("\n" + divider + "\n")


def main():
    print(f"[INFO] Fetching {TARGET_URL} ...")
    soup = fetch_page(TARGET_URL)
    if soup is None:
        print("[FATAL] Page could not be retrieved. Exiting.")
        sys.exit(1)

    print("[INFO] Parsing articles ...")
    articles = parse_articles(soup)

    if not articles:
        print("[WARN] No articles were parsed. Check SELECTORS at the top of the script.")
        sys.exit(1)

    print(f"[INFO] Found {len(articles)} articles.")
    print_summary(articles)
    save_to_json(articles, OUTPUT_FILE)


if __name__ == "__main__":
    main()
