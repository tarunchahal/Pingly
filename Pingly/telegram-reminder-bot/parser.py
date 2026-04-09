import re
import dateparser
import dateparser.search
from typing import Dict, Any
from utils.helpers import get_current_time, setup_logger
from config import TIMEZONE

logger = setup_logger(__name__)

def parse_reminder_text(text: str) -> Dict[str, Any]:
    """
    Parse natural language text to extract task, datetime, and recurring info.
    Returns structurally formatted reminder config or exact error context.
    """
    result = {
        "task": "",
        "datetime": None,
        "recurring": False,
        "repeat_type": None,
        "confidence": 0.0,
        "error": None
    }
    
    # 1. Normalize common message structures and typos
    text = re.sub(r'^(?:remind(?:\s+(?:in\s+)?me)?|set\s+a\s+reminder)\b\s*', '', text, flags=re.IGNORECASE).strip()
    
    # General time normalizations and edge case handling
    text = re.sub(r'\bmin(?:s)?\b', 'minutes', text, flags=re.IGNORECASE)
    text = re.sub(r'\bhr(?:s)?\b', 'hours', text, flags=re.IGNORECASE)
    text = re.sub(r'\btmrw\b', 'tomorrow', text, flags=re.IGNORECASE)
    text = re.sub(r'\bin\s+after\b', 'in', text, flags=re.IGNORECASE)
    text = re.sub(r'\bafter\s+(\d+)\s+minutes\b', r'in \1 minutes', text, flags=re.IGNORECASE)
    
    # 2. Extract Recurring
    recurring_match = re.search(
        r'(every\s+(day|month|week|monday|tuesday|wednesday|thursday|friday|saturday|sunday)(?:\s+on\s+the\s+\d+(?:st|nd|rd|th))?)', 
        text, 
        re.IGNORECASE
    )
    
    if recurring_match:
        result["recurring"] = True
        result["repeat_type"] = recurring_match.group(1).lower().replace("every ", "")
        text = text.replace(recurring_match.group(0), '').strip()

    # 3. Time extraction using dateparser.search.search_dates
    settings = {
        'TIMEZONE': TIMEZONE,
        'RETURN_AS_TIMEZONE_AWARE': True,
        'PREFER_DATES_FROM': 'future',
        'STRICT_PARSING': False
    }
    
    found_dates = dateparser.search.search_dates(text, settings=settings)
    
    extracted_time_str = ""
    parsed_date = None
    task_text = text
    
    if found_dates:
        # Pick the longest matched date string as it's typically the most complete phrase
        best_match = max(found_dates, key=lambda x: len(x[0]))
        extracted_time_str = best_match[0]
        
        if extracted_time_str.lower().strip() in ["to", "at", "in", "on", "for", "by", "that", "a", "an"]:
            extracted_time_str = ""
            parsed_date = None
        else:
            parsed_date = best_match[1]
            
            # Remove the matched time string and prefixed preposition gracefully
            escaped_time = re.escape(extracted_time_str)
            task_text = re.sub(rf'(?:\b(?:on|at|in|next|for|by|until|this)\s+)?\b{escaped_time}\b', '', text, flags=re.IGNORECASE).strip()
    
    # Fallback legacy context splitting if search_dates doesn't act right, but we had a generic split word
    if not parsed_date:
        split_match = re.search(r'\b(to|about|that|for)\b(.*)', text, re.IGNORECASE)
        if split_match:
            time_part = text[:split_match.start()].strip()
            task_part = split_match.group(2).strip()
            parsed_date = dateparser.parse(time_part, settings=settings)
            
            if parsed_date:
                task_text = task_part

    # 4. Handle Missing parameters
    if not parsed_date:
        if result["recurring"]:
            parsed_date = get_current_time()  # Start the loop from now if nothing specific
        else:
            result["error"] = f"Could not understand the date/time: '{text}'."
            return result
            
    # 5. Clean leading junk off task string (e.g. user typed "in 2 mins to turn off gas")
    # After stripping time, we get "to turn off gas" - let's drop the "to "
    task_text = re.sub(r'^(?:to|about|for|that|remind\s+me|remind|me|i\s+have\s+to|i\s+need\s+to|i\s+should|i\s+must|i\s+will|just)\s+', '', task_text, flags=re.IGNORECASE).strip()
    
    # 5-second grace period for "now" or extremely near triggers
    from datetime import timedelta
    if parsed_date < (get_current_time() - timedelta(seconds=10)):
        result["error"] = "Cannot set a reminder in the past."
        return result
        
    # Final mappings
    result["task"] = task_text if task_text else "Reminder"
    result["datetime"] = parsed_date
    result["confidence"] = 0.9 if extracted_time_str and task_text else 0.5
    
    return result
