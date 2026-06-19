import pandas as pd
import trafilatura

QUEUE_FILE = "url_queue.csv"


def scrape():

    df = pd.read_csv(QUEUE_FILE , encoding ="cp1252").fillna("")

    for i in range(len(df)):

        url = str(df.loc[i, "href"]).strip()

        if not url:
            print(f"[{i}] No URL found")
            continue

        # Skip if rawText already exists
        if str(df.loc[i, "rawText"]).strip():
            print(f"[{i}] Already scraped")
            continue

        print(f"\n{'=' * 80}")
        print(f"[{i}] URL: {url}")
        print(f"{'=' * 80}\n")

        try:

            html = trafilatura.fetch_url(url)

            if not html:
                print("Could not download page")
                continue

            text = trafilatura.extract(html)

            if not text:
                print("No content extracted")
                continue

            df.loc[i, "rawText"] = text

            print(f"Extracted {len(text)} characters")

            # Save progress immediately
            df.to_csv(QUEUE_FILE, index=False)

            print("Saved")

        except Exception as e:
            print(f"Error: {e}")

    print("\nFinished processing queue.")


scrape()