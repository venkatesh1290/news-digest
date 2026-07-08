"""
dedup.py
Removes duplicate articles using 3 layers:
1. Exact URL match
2. Exact title match
3. Similar title match (80% similarity)
"""
 
import re
import logging
from difflib import SequenceMatcher
 
log = logging.getLogger(__name__)
 
 
def clean(text: str) -> str:
    return re.sub(r"[^\w\s]", "", text.lower().strip())
 
 
def similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()
 
 
def dedup_articles(articles: list) -> list:
    seen_urls   = set()
    seen_titles = []
    unique      = []
 
    for article in articles:
        url   = article["link"]
        title = clean(article["title"])
 
        # Layer 1 — exact URL
        if url in seen_urls:
            continue
 
        # Layer 2 and 3 — exact or similar title
        is_dup = False
        for seen in seen_titles:
            if title == seen or similar(title, seen) > 0.8:
                is_dup = True
                break
 
        if not is_dup:
            unique.append(article)
            seen_urls.add(url)
            seen_titles.append(title)
 
    removed = len(articles) - len(unique)
    log.info(f"   Removed {removed} duplicates — {len(unique)} unique articles kept")
    return unique
 