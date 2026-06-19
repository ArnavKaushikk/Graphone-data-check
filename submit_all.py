import pandas as pd
from submit_to_api import submit_article

CSV_PATH = "url_queue.csv"

df = pd.read_csv(CSV_PATH).fillna("")

print(f"Submitting {len(df)} articles...\n")

success = 0
failed = 0
skipped = 0

for i in range(len(df)):
    row = df.iloc[i].to_dict()

    if not str(row.get("summary", "")).strip():
        print(f"[{i}] Skipping — not summarized yet: {row.get('title', '?')[:50]}")
        skipped += 1
        continue

    result = submit_article(row)

    if result and result.get("success"):
        if result.get("action") == "skipped_duplicate":
            skipped += 1
        else:
            success += 1
    else:
        failed += 1

print(f"\n{'='*50}")
print(f"Done. ✓ {success} submitted | ✗ {failed} failed | ⟳ {skipped} skipped/duplicate")
