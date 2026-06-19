import requests
from datetime import datetime, timezone

INGESTION_URL = "http://localhost:8787/api/v1/ingestion/submit" #replace with your actual API endpoint or live URL
INGESTION_TOKEN = "7fce312315fc830bd011a4456409962b"  # the token you share with him

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {INGESTION_TOKEN}"
}

def submit_article(row: dict):
    """
    Takes one row from the CSV and submits it to the backend ingestion API.
    """

    # Skip if no title or href
    if not row.get("title") or not row.get("href"):
        print(f"Skipping row — missing title or href")
        return None
    published = parse_date(row.get("date", ""))
    payload = {
    "schemaVersion": "1.0",
    "recordType": "NEWS_ARTICLE",
    "source": {
        "name": row.get("source_name", "Anthropic"),
        "url": row.get("source_url", "https://www.anthropic.com"),
        "isOfficial": True,
        "credibilityScore": float(row.get("credibilityScore", 0.98))
    },
    "content": {
        "title": str(row["title"]).strip(),
        "url": str(row["href"]).strip(),
        "summary": str(row.get("summary", "")).strip() or None,
        "rawText": str(row.get("rawText", "")).strip() or None,
        # only include publishedAt if we could parse it
        **({"publishedAt": published} if published else {})
    },
    "relatedEntities": [
        { "entityType": "STARTUP", "entityName": "Anthropic" }
    ],
    "extractedClaims": [],
    "collectedAt": get_collected_at(row)   # always valid now
    }

    try:
        response = requests.post(INGESTION_URL, headers=headers, json=payload, timeout=10)
        result = response.json()

        if response.status_code == 200 and result.get("success"):
            print(f"✓ Submitted: {row['title'][:60]}... → {result.get('action', 'processed')}")
        else:
            print(f"✗ Failed: {row['title'][:60]}... → {result}")

        return result

    except Exception as e:
        print(f"✗ Error submitting {row.get('title', '?')}: {e}")
        return None


def parse_date(date_str: str):
    """
    Converts Anthropic date formats to strict ISO 8601 with Z suffix.
    Handles: 'Jun 12, 2026' / 'June 12, 2026' / already ISO strings
    """
    if not date_str or not str(date_str).strip() or str(date_str).strip() in ["", "nan", "None"]:
        return None
    
    date_str = str(date_str).strip()
    
    # Already ISO format
    if "T" in date_str:
        # ensure it ends with Z
        if not date_str.endswith("Z") and "+" not in date_str:
            date_str = date_str.split(".")[0] + "Z"
        return date_str
    
    # Try common formats from Anthropic
    formats = [
        "%b %d, %Y",      # Jun 12, 2026
        "%B %d, %Y",      # June 12, 2026
        "%Y-%m-%d",       # 2026-06-12
        "%d %b %Y",       # 12 Jun 2026
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            continue
    
    print(f"  ⚠ Could not parse date: '{date_str}' — skipping publishedAt")
    return None


def get_collected_at(row: dict) -> str:
    """
    Always returns a valid ISO 8601 string for collectedAt.
    Falls back to now() if missing or unparseable.
    """
    raw = str(row.get("collectedAt", "")).strip()
    
    if not raw or raw in ["nan", "None", ""]:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    parsed = parse_date(raw)
    return parsed if parsed else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")