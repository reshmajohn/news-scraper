# News Scraper

Scrapes the Hacker News front page and saves articles to a JSON file with a terminal summary printed on each run.

**Target:** https://news.ycombinator.com/  
HN was chosen because it's purely static HTML - no JS rendering, no aggressive bot detection, and the selectors have been stable for years.

---

## Project structure

```
news-scraper/
├── execution/
│   └── scraper.py     ← entry point
├── directives/        ← SOP-style guidance docs
├── .tmp/              ← temp files, safe to delete
├── .env               ← secrets / env vars (gitignored)
├── .gitignore
├── requirements.txt
├── articles.json      ← generated on first run
└── README.md
```

---

## Setup

```bash
# Create and activate a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
```

---

## Run

```bash
python execution/scraper.py
```

Sample output:

```
[INFO] Fetching https://news.ycombinator.com/ ...
[INFO] Parsing articles ...
[INFO] Found 30 articles.

==================================================================================
  HACKER NEWS - FRONT PAGE  (30 articles)
==================================================================================

   1. Show HN: I built a tool to visualize Python imports
       Score  : 342 points
       Posted : 2024-01-15T10:32:00
       URL    : https://github.com/...

  ...

  Saved 30 articles → articles.json
```

---

## Output format — `articles.json`

```json
{
  "scraped_at": "2024-01-15T15:32:00Z",
  "source": "https://news.ycombinator.com/",
  "count": 30,
  "articles": [
    {
      "headline": "Show HN: I built a tool to visualize Python imports",
      "url": "https://github.com/...",
      "published_time": "2024-01-15T10:32:00",
      "score": "342 points",
      "summary": null
    }
  ]
}
```

`summary` is always `null` - HN's listing page doesn't include article summaries. Getting them would require a separate request to each article URL.

---

## Updating selectors

If HN changes its markup and the scraper breaks, find the `SELECTORS` dict in `scraper.py` and update the relevant CSS selectors:

```python
SELECTORS = {
    "story_row":  "tr.athing",
    "title_link": ".titleline > a",
    "subtext":    "td.subtext",
    "score":      ".score",
    "age":        ".age",
}
```

To find the new selectors: open HN in your browser, right-click a headline -> **Inspect**, and locate the updated class or element name. Nothing else in the code needs to change.

---

## Adapting to a different site

1. Change `TARGET_URL` in `scraper.py`
2. Update `SELECTORS` to match the new site's HTML
3. Adjust `parse_articles()` if the page structure is significantly different

If the target site relies on JavaScript to render content, an RSS feed is worth considering instead - most news sites publish one and it's far simpler to parse.

---

## Dependencies

| Package        | Purpose       |
|----------------|---------------|
| requests       | HTTP requests |
| beautifulsoup4 | HTML parsing  |
