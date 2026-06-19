import feedparser
import csv
import os
import json
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
    {"url": "https://www.anthropic.com/rss.xml", "source_name": "Anthropic", "source_url": "https://www.anthropic.com", "isOfficial": True, "credibilityScore": 1.0},
    {"url": "https://openai.com/blog/rss.xml", "source_name": "OpenAI", "source_url": "https://openai.com", "isOfficial": True, "credibilityScore": 1.0},
    {"url": "https://deepmind.google/blog/rss.xml", "source_name": "Google DeepMind", "source_url": "https://deepmind.google", "isOfficial": True, "credibilityScore": 1.0},
    {"url": "https://huggingface.co/blog/feed.xml", "source_name": "Hugging Face", "source_url": "https://huggingface.co", "isOfficial": True, "credibilityScore": 1.0},
    {"url": "https://www.deeplearning.ai/the-batch/feed/", "source_name": "The Batch", "source_url": "https://www.deeplearning.ai", "isOfficial": True, "credibilityScore": 0.95},
    {"url": "https://techcrunch.com/category/artificial-intelligence/feed/", "source_name": "TechCrunch", "source_url": "https://techcrunch.com", "isOfficial": False, "credibilityScore": 0.90},
    {"url": "https://venturebeat.com/category/ai/feed/", "source_name": "VentureBeat", "source_url": "https://venturebeat.com", "isOfficial": False, "credibilityScore": 0.90},
]

FIELDNAMES = ["schemaVersion", "recordType", "source_name", "source_url", "isOfficial", "credibilityScore", "title", "date", "category", "href", "summary", "rawText", "relatedEntities", "extractedClaims", "collectedAt"]

LIMIT = 10
QUEUE_FILE = "url_queue.csv"
LAST_RUN_FILE = "last_run.json"


def load_last_run():
    if not os.path.exists(LAST_RUN_FILE):
        return {}
    with open(LAST_RUN_FILE, "r") as f:
        return json.load(f)


def save_last_run(last_run):
    with open(LAST_RUN_FILE, "w") as f:
        json.dump(last_run, f, indent=2)


def parse_entry_date(entry):
    for field in ["published", "updated"]:
        raw = entry.get(field, "")
        if not raw:
            continue
        try:
            return parsedate_to_datetime(raw).astimezone(timezone.utc)
        except Exception:
            pass
    return None


def append_to_queue(entries):
    file_exists = os.path.exists(QUEUE_FILE)
    with open(QUEUE_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerows(entries)


def collect():
    last_run = load_last_run()
    new_entries = []
    updated_last_run = {}

    for feed in FEEDS:
        try:
            parsed = feedparser.parse(feed["url"])
            source_name = feed["source_name"]
            last_dt = None

            if source_name in last_run:
                last_dt = datetime.fromisoformat(last_run[source_name]).astimezone(timezone.utc)

            count = 0
            latest_dt = last_dt

            for entry in parsed.entries:
                if count >= LIMIT:
                    break

                href = entry.get("link", "").strip()
                title = entry.get("title", "").strip()

                if not href:
                    continue

                entry_dt = parse_entry_date(entry)

                if last_dt and entry_dt and entry_dt <= last_dt:
                    continue

                new_entries.append({
                    "schemaVersion": "1.0",
                    "recordType": "NEWS_ARTICLE",
                    "source_name": source_name,
                    "source_url": feed["source_url"],
                    "isOfficial": feed["isOfficial"],
                    "credibilityScore": feed["credibilityScore"],
                    "title": title,
                    "date": entry.get("published", ""),
                    "category": "",
                    "href": href,
                    "summary": "",
                    "rawText": "",
                    "relatedEntities": "[]",
                    "extractedClaims": "[]",
                    "collectedAt": datetime.utcnow().isoformat(),
                })

                if entry_dt and (latest_dt is None or entry_dt > latest_dt):
                    latest_dt = entry_dt

                count += 1

            updated_last_run[source_name] = latest_dt.isoformat() if latest_dt else last_run.get(source_name, "")
            print(f"[{source_name}] {count} new URLs collected")

        except Exception as e:
            print(f"Error fetching {feed['url']}: {e}")

    if new_entries:
        append_to_queue(new_entries)
        print(f"\nTotal new URLs added to queue: {len(new_entries)}")
    else:
        print("\nNo new URLs found.")

    save_last_run(updated_last_run)


collect()
