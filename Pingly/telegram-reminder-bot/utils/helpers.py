import logging
import pytz
from datetime import datetime
from config import TIMEZONE

def setup_logger(name: str):
    """Set up logger for safely streaming info outputs to the console directly."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
    return logger

logger = setup_logger(__name__)

def get_current_time() -> datetime:
    """Consistently returns localized execution context bounds."""
    tz = pytz.timezone(TIMEZONE)
    return datetime.now(tz)

def format_datetime(dt: datetime) -> str:
    """Output time representation that easily maps natively to human users output forms."""
    if not dt.tzinfo:
        tz = pytz.timezone(TIMEZONE)
        dt = tz.localize(dt)
    return dt.strftime("%d %b %Y, %I:%M %p")
