set -e
 
echo "=== Step 1: Collecting URLs ==="
python Webscraper_RSSfeed.py
 
echo "=== Step 2: Scraping article text ==="
python scrapeURLtext.py
 
echo "=== Step 3: Summarising articles ==="
python news_summariser.py
 
echo "=== Step 4: Submitting to API ==="
python submit_all.py
 
echo "=== Pipeline complete ==="