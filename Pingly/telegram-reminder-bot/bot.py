import os
import asyncio
from datetime import datetime
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

from config import BOT_TOKEN
from database import (
    add_reminder,
    get_user_reminders,
    delete_reminder,
    clear_user_reminders
)
from parser import parse_reminder_text
from scheduler import init_scheduler, schedule_reminder, remove_job
from utils.helpers import setup_logger, format_datetime

logger = setup_logger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responds precisely on the initial `/start` entrypoint interaction."""
    welcome_msg = (
        "👋 *Welcome to your Personal Reminder Bot!*\n\n"
        "I understand natural language. Just send me a message like:\n"
        "• `Remind me tomorrow at 6 PM to pay electricity bill`\n"
        "• `Remind me in 2 hours to call mom`\n\n"
        "Commands:\n"
        "/list - Show active reminders\n"
        "/help - See detailed formats\n"
        "/clear - Delete all reminders"
    )
    await update.message.reply_text(welcome_msg, parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Breakdown structure and usage options transparently."""
    help_text = (
        "💡 *How to use the bot:*\n\n"
        "Start your sentence with 'Remind me' (optional) followed by a time/date, "
        "then 'to', 'for', 'that', or 'about', and the task.\n\n"
        "*Examples:*\n"
        "• `tomorrow at 6pm to pay bill`\n"
        "• `in 3 hours for interview`\n"
        "• `next friday 9am to submit report`\n\n"
        "To manage your reminders use /list, /delete <id>, or /clear."
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def list_reminders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Fetch persisting user data directly tied uniquely to this exact sender."""
    chat_id = str(update.message.chat_id)
    reminders = get_user_reminders(chat_id)
    
    if not reminders:
        await update.message.reply_text("You have no active reminders. 🎉")
        return
        
    text = "📋 *Your Reminders:*\n\n"
    for r in reminders:
        dt = datetime.fromisoformat(r['remind_at'])
        formatted_date = format_datetime(dt)
        text += f"*{r['id']}* - {formatted_date}\n📝 {r['task']}\n\n"
        
    text += "Use `/delete <id>` to remove a reminder."
    await update.message.reply_text(text, parse_mode="Markdown")

async def delete_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Deletes the scheduled hook via given database row mapping."""
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Please provide a valid ID. Usage: `/delete <id>`")
        return
        
    reminder_id = int(context.args[0])
    
    success = delete_reminder(reminder_id)
    if success:
        remove_job(reminder_id)
        await update.message.reply_text(f"✅ Reminder {reminder_id} deleted successfully.")
    else:
        await update.message.reply_text("❌ Reminder not found.")

async def clear_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Destroy all records strictly matching to this user gracefully."""
    chat_id = str(update.message.chat_id)
    reminders = get_user_reminders(chat_id)
    
    for r in reminders:
        remove_job(r["id"])
        
    clear_user_reminders(chat_id)
    await update.message.reply_text("🧹 All your reminders have been cleared.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Accepts string structures representing active requests."""
    text = update.message.text
    chat_id = str(update.message.chat_id)
    
    parsed = parse_reminder_text(text)
    
    if parsed["error"]:
        await update.message.reply_text(f"❌ {parsed['error']}")
        return
        
    reminder_id = add_reminder(
        chat_id=chat_id,
        task=parsed["task"],
        remind_at=parsed["datetime"],
        repeat_type=parsed["repeat_type"]
    )
    
    schedule_reminder(
        reminder_id=reminder_id,
        chat_id=chat_id,
        task=parsed["task"],
        remind_at=parsed["datetime"]
    )
    
    fmt_date = format_datetime(parsed["datetime"])
    logger.info(f"Silently accepted reminder for {chat_id} at {fmt_date}: {parsed['task']}")

async def post_init(application: Application):
    """Start the scheduler after the bot application has initialized and the event loop is running."""
    async def send_message_wrapper(chat_id: str, text: str):
        await application.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")
        
    init_scheduler(send_message_wrapper)

def main():
    """Bot initialization script."""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN is missing in the environment. Please check your .env file.")
        return
        
    application = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    
    # Context bindings
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("list", list_reminders))
    application.add_handler(CommandHandler("delete", delete_item))
    application.add_handler(CommandHandler("clear", clear_all))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Starting up Telegram application layer...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
