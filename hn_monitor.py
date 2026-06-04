import json
from pathlib import Path
import os
import smtplib
import schedule
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from hn_scraper import scrape_hn_newest

SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT     = 587
SMTP_USER     = "kidtroublesome4@gmail.com"
SMTP_PASSWORD = "wetqacnodhzhbzye"   
EMAIL_FROM    = "kidtroublesome4@gmail.com"
EMAIL_TO      = "wateneeuticus@gmail.com"


SNAPSHOT_FILE = Path("hn_snapshots.json")


def load_seen_ids() -> set:
    """Load previously seen story IDs from disk."""
    if not SNAPSHOT_FILE.exists():
        return set()

    with SNAPSHOT_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    seen_ids = set()
    for value in data.get("seen_ids", []):
        if str(value).isdigit():
            seen_ids.add(str(value))

    return seen_ids


def save_seen_ids(seen_ids: set) -> None:
    """Save seen story IDs to disk."""
    with SNAPSHOT_FILE.open("w", encoding="utf-8") as f:
        json.dump({
            "seen_ids":  list(seen_ids),
            "total":     len(seen_ids),
        }, f, indent=2, ensure_ascii=False)


def send_alert(new_stories: list) -> None:
    """Send a plain text notification email."""
    body = "The data in the site you are monitoring has changed, please reload to see the updated data."

    msg = MIMEText(body, "plain")
    msg["Subject"] = "HN Monitor: Site Changed"
    msg["From"]    = EMAIL_FROM
    msg["To"]      = EMAIL_TO

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())
        print(f" Alert sent to {EMAIL_TO} — {len(new_stories)} new stories!")
    except smtplib.SMTPException as e:
        print(f" Email failed: {e}")


def check_for_new_stories() -> None:
    """Main monitor cycle — scrape, compare, alert."""
    print("\nChecking HN...")

    stories  = scrape_hn_newest()
    if not stories:
        print("  No stories returned — check your connection.")
        return

    seen_ids     = load_seen_ids()
    is_first_run = len(seen_ids) == 0
    new_stories  = [s for s in stories if s["id"] not in seen_ids]

   
    for s in stories:
        seen_ids.add(s["id"])
    save_seen_ids(seen_ids)

    if is_first_run:
        print(f" Baseline saved — {len(stories)} stories recorded. Alerts start next cycle.")
        return

    print(f"Found {len(new_stories)} new stories out of {len(stories)} scraped.")

    if new_stories:
        send_alert(new_stories)
    else:
        print("No new stories since last check.")



check_for_new_stories()
schedule.every(3).minutes.do(check_for_new_stories)

while True:
    schedule.run_pending()
    time.sleep(30)