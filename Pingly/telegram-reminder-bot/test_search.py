import dateparser.search
import re

tests = [
	"remind in after 2 min I have to go pee",
	"remind me tomorrow 6pm pay bill",
	"in 3 hours call mom",
	"next friday gym",
	"10:30 medicine",
	"after 15 min gas off",
    "tomorrow 6 remind bill",
    "next monday interview",
    "remind me 8pm medicine",
    "in 2 mins gas off"
]

def preprocess(text):
    text = re.sub(r'\bmin(?:s)?\b', 'minutes', text, flags=re.IGNORECASE)
    text = re.sub(r'\bhr(?:s)?\b', 'hours', text, flags=re.IGNORECASE)
    text = re.sub(r'\btmrw\b', 'tomorrow', text, flags=re.IGNORECASE)
    text = re.sub(r'^(?:remind me|remind|set a reminder)\b\s*', '', text, flags=re.IGNORECASE).strip()
    return text

for t in tests:
    cleaned = preprocess(t)
    dates = dateparser.search.search_dates(cleaned, settings={'PREFER_DATES_FROM': 'future'})
    
    # Let's also try splitting text to find dates if search_dates doesn't find it directly
    # Or just iterating over n-grams
    
    print(f"Original: {t}")
    print(f"Cleaned: {cleaned}")
    print(f"Dates: {dates}")
    print("-" * 40)
