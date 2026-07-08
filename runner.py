"""
runner.py
 
Run manually anytime:
  python3 runner.py
 
Run automatically every day at 7am:
  python3 runner.py --schedule
"""
 
import sys
import os
import logging
import schedule
import time
import webbrowser
from datetime import datetime
 
from fetcher    import fetch_feeds
from dedup      import dedup_articles
from summariser import summarise_articles
from formatter  import save_digest
from mailer import send_email
 
logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)
 
 
def run_digest():
    print(f"\n{'='*54}")
    print(f"  NEWS DIGEST — {datetime.now().strftime('%d %B %Y %I:%M %p')}")
    print(f"{'='*54}\n")
 
    print("Step 1/4 — Fetching articles from RSS feeds...")
    articles = fetch_feeds()
    if not articles:
        print("   No articles found. Check internet connection.")
        return
 
    print(f"\nStep 2/4 — Removing duplicates...")
    articles = dedup_articles(articles)
 
    print(f"\nStep 3/4 — Summarising with Gemma 2 (offline AI)...")
    articles = summarise_articles(articles)
 
    print(f"\nStep 4/4 — Saving digest...")
    md_path, html_path = save_digest(articles)
    print(f"   Markdown saved : {md_path}")
    print(f"   HTML saved     : {html_path}")
 
    webbrowser.open(f"file://{os.path.abspath(html_path)}")
    print(f"   Opened in browser!")
 
    print(f"\n   Sending email...")
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()
    send_email(html_content, html_path)
 
    print(f"\nDone! Your digest is ready and emailed.\n")
 
 
if __name__ == "__main__":
    if "--schedule" in sys.argv:
        print("Scheduler started — digest will run at 7:00 AM daily.")
        print("Keep this terminal open. Press Ctrl+C to stop.\n")
        schedule.every().day.at("07:00").do(run_digest)
        while True:
            schedule.run_pending()
            time.sleep(30)
    else:
        run_digest()