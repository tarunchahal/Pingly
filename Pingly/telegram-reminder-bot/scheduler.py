from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from apscheduler.jobstores.base import JobLookupError
from datetime import datetime
import pytz
import random
from typing import Callable, Coroutine, Any

from database import get_pending_reminders, mark_sent
from config import TIMEZONE
from utils.helpers import setup_logger, format_datetime

logger = setup_logger(__name__)

# Initialize robust AsyncIO Scheduler targeted toward asyncio frameworks (like current python-telegram-bot)
scheduler = AsyncIOScheduler(timezone=pytz.timezone(TIMEZONE))
_send_message_func = None

def init_scheduler(send_message_func: Callable[[str, str], Coroutine[Any, Any, None]]):
    """Start the scheduler, attach message sending capabilities, and restore lost jobs."""
    global _send_message_func
    _send_message_func = send_message_func
    
    scheduler.start()
    logger.info("Scheduler started successfully.")
    restore_jobs_from_db()

async def send_reminder(chat_id: str, task: str, reminder_id: int, scheduled_time: datetime = None):
    """The executor function that natively runs when an APScheduler job triggers."""
    try:
        now = datetime.now(pytz.timezone(TIMEZONE))
        delay_ms = (now - scheduled_time).total_seconds() * 1000 if scheduled_time else 0
        
        # Log precision stats
        time_format = "%Y-%m-%d %H:%M:%S"
        actual_str = now.strftime(f"{time_format}.%f")[:-3]
        sched_str = scheduled_time.strftime(time_format) if scheduled_time else "Unknown"
        
        logger.info(f"Triggered reminder {reminder_id} -> {chat_id} | Sched: {sched_str} | Act: {actual_str} | Delay: {delay_ms:.0f}ms")
        
        if delay_ms > 500:
            logger.warning(f"Reminder {reminder_id} drift delay exceeded 500ms limit! ({delay_ms:.0f}ms)")
            
        if _send_message_func:
            greetings = [
                "Hey! You have a reminder: don't forget to *{task}*!",
                "Just a quick reminder: it's time to *{task}*.",
                "Knock knock! I'm here to remind you to *{task}*.",
                "Don't forget! You need to *{task}* now.",
                "Friendly reminder: it's time to *{task}* ⏰"
            ]
            
            message = random.choice(greetings).format(task=task)
            await _send_message_func(chat_id, message)
            mark_sent(reminder_id)
            
    except Exception as e:
        logger.error(f"Failed handling execution of reminder {reminder_id}: {e}")

def schedule_reminder(reminder_id: int, chat_id: str, task: str, remind_at: datetime):
    """Wrap up properties and inject logic to trigger a one-time process."""
    job_id = f"reminder_{reminder_id}"
    
    # Zero out seconds and microseconds to ensure exact minute scheduling
    remind_at = remind_at.replace(second=0, microsecond=0)
    
    try:
        scheduler.add_job(
            send_reminder,
            trigger=DateTrigger(run_date=remind_at),
            args=[chat_id, task, reminder_id, remind_at],
            id=job_id,
            replace_existing=True,
            misfire_grace_time=1
        )
        logger.info(f"Scheduled job {job_id} targeted at {format_datetime(remind_at)}")
    except Exception as e:
        logger.error(f"Error handling job queuing for {job_id}: {e}")

def schedule_recurring_reminder():
    """Placeholder framework hook to accept native CronTrigger/Interval properties later."""
    pass

def restore_jobs_from_db():
    """Fetch persisting jobs after downtime. Handles offline job queuing naturally."""
    pending = get_pending_reminders()
    restored_count = 0
    tz = pytz.timezone(TIMEZONE)
    now = datetime.now(tz)
    
    for reminder in pending:
        try:
            remind_at = datetime.fromisoformat(reminder["remind_at"])
            
            # Map system aware offset to raw records if needed
            if remind_at.tzinfo is None:
                remind_at = tz.localize(remind_at)
                
            # Immediately catch up missed requests while keeping history clean.
            if remind_at < now:
                logger.info(f"Reminder {reminder['id']} fell behind currently sync. Processing immediately.")
                remind_at = now
                
            schedule_reminder(
                reminder_id=reminder["id"],
                chat_id=reminder["chat_id"],
                task=reminder["task"],
                remind_at=remind_at
            )
            restored_count += 1
            
        except Exception as e:
            logger.error(f"Could not cleanly restore history block {reminder['id']}: {e}")
            
    logger.info(f"Hydrated scheduling engine with {restored_count} active pending records.")

def remove_job(reminder_id: int) -> bool:
    """Manually clear queue items."""
    job_id = f"reminder_{reminder_id}"
    try:
        scheduler.remove_job(job_id)
        return True
    except JobLookupError:
        return False
