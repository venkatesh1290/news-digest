"""
fetch_date.py
Fetch news for any specific date.
 
Usage:
  python3 fetch_date.py 2026-06-27
"""
 
import sys
import os
import webbrowser
import feedparser
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
 
from dedup      import dedup_articles
from summariser import summarise_articles
from formatter  import save_digest
from fetcher    import load_feeds
from mailer     import send_email
 
 
def fetch_for_date(target_date_str: str):
    try:
        target = datetime.strptime(target_date_str, "%Y-%m-%d").replace(
            tzinfo=timezone.utc
        )
    except ValueError:
        print("Wrong format. Use YYYY-MM-DD like: 2026-06-27")
        sys.exit(1)
 
    day_start = target.replace(hour=0,  minute=0,  second=0)
    day_end   = target.replace(hour=23, minute=59, second=59)
 
    feeds    = load_feeds()
    articles = []
 
    print(f"\nFetching news for: {target.strftime('%A, %d %B %Y')}\n")
 
    for category, urls in feeds.items():
        for url in urls:
            try:
                parsed = feedparser.parse(url, agent="NewsDigestBot/1.0")
                for entry in parsed.entries:
                    pub = None
                    for field in ("published", "updated"):
                        val = entry.get(field)
                        if val:
                            try:
                                pub = parsedate_to_datetime(val).astimezone(
                                    timezone.utc
                                )
                                break
                            except Exception:
                                pass
                    if not pub:
                        continue
                    if day_start <= pub <= day_end:
                        articles.append({
                            "title":    entry.get("title", "").strip(),
                            "link":     entry.get("link", ""),
                            "summary":  entry.get("summary", "")[:500],
                            "date":     pub,
                            "category": category,
                            "source":   parsed.feed.get("title", url),
                        })
            except Exception as e:
                print(f"   Failed {url}: {e}")
 
    if not articles:
        print("No articles found for that date.")
        print("Note: Most RSS feeds only keep last 2-3 days of articles.")
        return
 
    print(f"Found {len(articles)} articles. Removing duplicates...")
    articles = dedup_articles(articles)
 
    print(f"Summarising {len(articles)} articles with Gemma 2...")
    articles = summarise_articles(articles)
 
    md_path, html_path = save_digest(articles)
 
    print(f"\nDigest saved: {html_path}")
 
    print("\nSending email...")
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()
    send_email(html_content, html_path)
 
    webbrowser.open(f"file://{os.path.abspath(html_path)}")
    print("Opened in browser and emailed!")
 
 
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Please provide a date.")
        print("Example: python3 fetch_date.py 2026-06-27")
        sys.exit(1)
 
    fetch_for_date(sys.argv[1])
 