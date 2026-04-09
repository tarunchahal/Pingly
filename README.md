# ⏰ Pingly AI Telegram Reminder Bot
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue.svg?logo=telegram)](https://t.me/PinglyAiBot)
[![Python](https://img.shields.io/badge/Python-3.11+-yellow.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A production-ready, highly accurate, natural language Telegram bot that acts like your personal reminder assistant. Tell it what you need in plain English, and it will politely remind you exactly when it's time!

Try it out on Telegram: **[@PinglyAiBot](https://t.me/PinglyAiBot)**

---

## ✨ Features

- **🧠 Advanced Natural Language Parsing:** Talk to it like a real human. It aggressively understands and filters conversational inputs:
  - *"in 2 mins I have to go to the movie"*
  - *"tomorrow 6 remind bill"*
  - *"next friday gym"*
- **🎯 Exact-Second Precision:** Unlike traditional bots that drift by 30-60 seconds, our custom `APScheduler` integration leverages microsecond zeroing to ensure your reminder arrives the exact second the minute rolls over.
- **💬 Conversational Friendly Reminders:** Say goodbye to robotic alerts! The bot dynamically generates engaging, grammatically corrected human-like greetings (e.g., *"Knock knock! I'm here to remind you to watch tv!"*).
- **💾 Fail-Safe Data Persistence:** Powered by SQLite. If the server crashes or restarts, all your pending assignments seamlessly hydrate back into memory and never get lost.
- **🌍 Timezone Aware:** Out-of-the-box native localization (defaults to `Asia/Kolkata` but fully customizable).
- **🤫 Zero-Spam Silent Scheduling:** Quiet task acceptance so your Telegram chat history stays perfectly clean until the actual reminder arrives.

---

## 🏗️ Full Architecture

```mermaid
graph TD
    A[Telegram User] -->|Sends NLP text| B(bot.py)
    B --> C{parser.py}
    C -->|Extracts datetime & trims task logic| D[database.py]
    D -->|Commits row to SQLite| E[scheduler.py]
    E -->|Schedules AsyncIOScheduler exact minute| F[Background Event Loop]
    F -->|Timer Triggers| G[Telegram API]
    G -->|Sends randomized friendly greeting| A
```

### Folder Structure
```text
telegram-reminder-bot/
│
├── bot.py             # Main entry point and Telegram Async handlers
├── parser.py          # Highly advanced NLP filtering & DateParser heuristics
├── scheduler.py       # Second-perfect job scheduling logic (APScheduler)
├── database.py        # SQLite persistent storage mapping
├── config.py          # Environment settings loader
├── requirements.txt   # Dependencies
├── README.md          # Project doc
│
├── data/
│   └── reminders.db   # Auto-generated SQLite storage pool
│
└── utils/
    └── helpers.py     # Log injection and Time formatting helpers
```

---

## 🚀 Setting it up Locally

### 1. Requirements & Dependencies
Make sure you have Python 3.11+ installed natively on your OS.
```bash
git clone <your-repo>
cd telegram-reminder-bot
pip install -r requirements.txt
```

### 2. Getting a Telegram Bot Token
1. Open Telegram and search for `@BotFather`.
2. Send `/newbot` and follow the instructions to create your bot.
3. BotFather will provide an API Token (e.g., `123456:ABC-DEF`).

### 3. Environment Variables
Create a file strictly named `.env` in the root of the project directory indicating your configurations:
```env
BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN_GOES_HERE
TIMEZONE=Asia/Kolkata
```

### 4. Run the application
```bash
python bot.py
```
*(You will see a healthy console readout declaring `Scheduler started successfully` and confirming database polling).*

---

## 🕹️ Interacting with the Bot

All logic is designed seamlessly to feel invisible. There's no need for clunky commands inside chat messages.

**Available Commands:**
- `/start` - Boot message and quick overview
- `/help` - View supported syntax explanations
- `/list` - Shows all active chronological reminders
- `/delete <id>` - Remove a specific reminder 
- `/clear` - Flush the entire memory cleanly

**Usage Examples:**
Just text it naturally!
- `remind me in 3 minutes I need to check the oven`
- `tomorrow at 9 PM submit assignment`
- `next monday team meeting prep`

---

## 🛣️ Future Roadmap
- [ ] WhatsApp platform integration
- [ ] Voice and Audio Message parsing
- [ ] Google Calendar two-way synchronization
- [ ] Automated habit tracking routines
- [ ] Web-based UI Dashboard
- [ ] AI-Powered predictive deadline summaries

---
**License:** MIT License. Free to fork, modify, and distribute universally.
