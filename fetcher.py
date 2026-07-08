"""
fetcher.py
Fetches articles from RSS feeds in feeds.yaml.
Only keeps articles from last 24 hours.
"""
 
import feedparser
import yaml
import logging
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
 
logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)
 
 
def load_feeds(yaml_path="feeds.yaml"):
    with open(yaml_path, "r") as f:
        return yaml.safe_load(f)
 
 
def parse_date(entry):
    for field in ("published", "updated"):
        value = entry.get(field)
        if value:
            try:
                return parsedate_to_datetime(value).astimezone(timezone.utc)
            except Exception:
                pass
    return datetime.now(timezone.utc)
 
 
def fetch_feeds(yaml_path="feeds.yaml"):
    feeds    = load_feeds(yaml_path)
    cutoff   = datetime.now(timezone.utc) - timedelta(hours=24)
    articles = []
 
    for category, urls in feeds.items():
        for url in urls:
            try:
                parsed = feedparser.parse(url, agent="NewsDigestBot/1.0")
                if parsed.bozo:
                    log.warning(f"   Warning: {url}")
 
                for entry in parsed.entries:
                    pub_date = parse_date(entry)
                    if pub_date < cutoff:
                        continue
                    articles.append({
                        "title":    entry.get("title", "").strip(),
                        "link":     entry.get("link", ""),
                        "summary":  entry.get("summary", "")[:500],
                        "date":     pub_date,
                        "category": category,
                        "source":   parsed.feed.get("title", url),
                    })
 
            except Exception as e:
                log.error(f"   Failed {url}: {e}")
                continue
 
    articles.sort(key=lambda x: x["date"], reverse=True)
    log.info(f"   Fetched {len(articles)} articles total")
    return articles
 