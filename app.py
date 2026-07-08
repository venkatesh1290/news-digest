"""
app.py
News Digest Agent — Web Dashboard
Run:  python3 app.py
Open: http://localhost:5000
"""
 
import os
import json
import threading
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, jsonify, request
import yaml
import schedule
import time
 
 
def run_scheduler():
    schedule.every().day.at("07:00").do(run_agent_task)
    while True:
        schedule.run_pending()
        time.sleep(30)


app = Flask(__name__)
 
BASE_DIR    = Path(__file__).parent
DIGESTS_DIR = BASE_DIR / "digests"
FEEDS_FILE  = BASE_DIR / "feeds.yaml"
LOG_FILE    = BASE_DIR / "digest.log"
 
log_buffer    = []
agent_running = False
 
 
def load_feeds():
    with open(FEEDS_FILE, "r") as f:
        return yaml.safe_load(f)
 
 
def get_past_digests():
    digests = []
    if not DIGESTS_DIR.exists():
        return digests
    for f in sorted(DIGESTS_DIR.glob("digest_*.html"), reverse=True):
        date_str = f.stem.replace("digest_", "")
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            display  = date_obj.strftime("%d %B %Y")
            is_today = date_str == datetime.now().strftime("%Y-%m-%d")
            content  = f.read_text(encoding="utf-8")
            count    = content.count("Read full article")
            digests.append({
                "date":     date_str,
                "display":  display,
                "is_today": is_today,
                "count":    count,
                "filename": f.name,
            })
        except Exception:
            continue
    return digests
 
 
def get_stats():
    digests     = get_past_digests()
    today_count = 0
    today_dupes = 0
 
    if digests and digests[0]["is_today"]:
        today_count = digests[0]["count"]
 
    if LOG_FILE.exists():
        log = LOG_FILE.read_text(encoding="utf-8")
        for line in reversed(log.splitlines()):
            if "Removed" in line and "duplicates" in line:
                try:
                    today_dupes = int(
                        line.strip().split("Removed")[1]
                        .split("duplicates")[0].strip()
                    )
                except Exception:
                    pass
                break
 
    feeds       = load_feeds()
    total_feeds = sum(len(v) for v in feeds.values())
 
    return {
        "today_count":   today_count,
        "today_dupes":   today_dupes,
        "total_feeds":   total_feeds,
        "total_digests": len(digests),
    }
 
 
def get_today_content():
    today = datetime.now().strftime("%Y-%m-%d")
    path  = DIGESTS_DIR / f"digest_{today}.html"
    if path.exists():
        content = path.read_text(encoding="utf-8")
        # Extract just the body content
        if "<body" in content:
            start = content.find("<body")
            start = content.find(">", start) + 1
            end   = content.find("</body>")
            return content[start:end].strip()
        return content
    return None
 
 
def run_agent_task(date_str=None):
    global log_buffer, agent_running
    agent_running = True
    log_buffer    = []
 
    def log(msg):
        log_buffer.append(msg)
        # Also write to log file
        with open(LOG_FILE, "a") as f:
            f.write(msg + "\n")
 
    try:
        log("=" * 52)
        log(f"NEWS DIGEST — {datetime.now().strftime('%d %B %Y %I:%M %p')}")
        log("=" * 52)
 
        if date_str:
            log(f"Fetching news for: {date_str}")
            cmd = [sys.executable, str(BASE_DIR / "fetch_date.py"), date_str]
        else:
            log("Step 1/4 — Fetching articles...")
            cmd = [sys.executable, str(BASE_DIR / "runner.py")]
 
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=str(BASE_DIR),
        )
 
        for line in process.stdout:
            line = line.rstrip()
            if line:
                log(line)
 
        process.wait()
 
        if process.returncode == 0:
            log("✅ All done! Check your inbox.")
        else:
            log("❌ Something went wrong. Check your settings.")
 
    except Exception as e:
        log(f"❌ Error: {e}")
    finally:
        agent_running = False
 
 
# ── Routes ────────────────────────────────────────────────────────────────────
 
@app.route("/")
def index():
    feeds        = load_feeds()
    digests      = get_past_digests()
    stats        = get_stats()
    today_html   = get_today_content()
    return render_template(
        "index.html",
        feeds        = feeds,
        digests      = digests,
        stats        = stats,
        today_html   = today_html,
        agent_running = agent_running,
        today        = datetime.now().strftime("%Y-%m-%d"),
        today_display = datetime.now().strftime("%d %B %Y"),
        now          = datetime.now().strftime("%d %B %Y"),
    )
 
 
@app.route("/run", methods=["POST"])
def run_now():
    global agent_running
    if agent_running:
        return jsonify({"status": "already_running"})
    t = threading.Thread(target=run_agent_task)
    t.daemon = True
    t.start()
    return jsonify({"status": "started"})
 
 
@app.route("/run-date", methods=["POST"])
def run_date():
    global agent_running
    if agent_running:
        return jsonify({"status": "already_running"})
    data     = request.get_json()
    date_str = data.get("date", "")
    if not date_str:
        return jsonify({"status": "error", "message": "No date"})
    t = threading.Thread(target=run_agent_task, args=(date_str,))
    t.daemon = True
    t.start()
    return jsonify({"status": "started"})
 
 
@app.route("/logs")
def get_logs():
    return jsonify({
        "logs":    log_buffer,
        "running": agent_running,
    })
 
 
@app.route("/digest/<filename>")
def open_digest(filename):
    path = DIGESTS_DIR / filename
    if path.exists():
        return path.read_text(encoding="utf-8")
    return "Digest not found", 404
 
 
@app.route("/stats")
def get_stats_api():
    return jsonify(get_stats())
 
 
if __name__ == "__main__":
    print("\n" + "=" * 52)
    print("  NEWS DIGEST AGENT — DASHBOARD")
    print("  Open in browser: http://localhost:5000")
    print("=" * 52 + "\n")
 
    # Start scheduler in background
    scheduler_thread = threading.Thread(target=run_scheduler)
    scheduler_thread.daemon = True
    scheduler_thread.start()
    print("  Scheduler started — digest runs at 7:00 AM daily")
 
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)