import pandas as pd

from anthro_news_LLMconfig import chat
#---------------------------------------------------------------------------------------
#currently model being used is llama-3.1-8b-instant from groq , can be changed in config
#---------------------------------------------------------------------------------------
CSV_PATH = "url_queue.csv" # change file name here 

START = 0
END = 225
# if possible process in smaller batches , to avoid losing any work or hitting limit

df = pd.read_csv(CSV_PATH).fillna("")
# works on for CSV files
# csv follows the structure of payload in webscrape_anthropic

for i in range(START, min(END, len(df))):

    print(f"\n[{i}] Processing: {df.loc[i, 'title']}")

    # Skip if already summarized
    if str(df.loc[i, "summary"]).strip():
        print("Already summarized. Skipping.")
        continue

    raw_text = str(df.loc[i, "rawText"]).strip()

    if not raw_text:
        print("No raw text found.")
        continue

    prompt = f"""
Summarize this AI news article in 80-100 words.
Be factual and concise.
Do not speculate.
Return only the summary.

{raw_text}
"""
# for any bigger model for bigger articles , a more expanded prompt is preffered

    try:
        summary = chat(prompt)
        
        df.loc[i, "summary"] = summary
        print(f"\n Summary for article {i}:"+ "\n"*5)
        print(summary)
        print("✓ Saved")

        # Save after EVERY article
        df.to_csv(CSV_PATH, index=False)

    except Exception as e:
        print(f"Error: {e}")

print("\nBatch complete.")