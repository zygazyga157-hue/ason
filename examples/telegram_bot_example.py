#!/usr/bin/env python3
"""
Simple Telegram bot example using the Ancient Science of Numbers library.

Setup:
1. Install: pip install python-telegram-bot
2. Get a bot token from @BotFather on Telegram
3. Set environment variable: export TELEGRAM_BOT_TOKEN="your_token"
4. Run: python examples/telegram_bot_example.py

Commands:
- /start - Start the bot
- /analyze <name> - Analyze a name
- /birth <day> [month] [year] - Analyze birth date
- /full <name> <day> [month] [year] - Full analysis
"""

import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, ContextTypes
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    print("python-telegram-bot not installed. Install with: pip install python-telegram-bot")

from ancient_science_of_numbers import analyze_name, analyze_birth, full_analysis
from ancient_science_of_numbers.harmonies import are_in_harmony


if TELEGRAM_AVAILABLE:
    # Get bot token from environment variable
    BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN environment variable not set")
        print("Get a token from @BotFather on Telegram")
        print("Then set: export TELEGRAM_BOT_TOKEN='your_token'")
        sys.exit(1)
    
    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        await update.message.reply_text(
            "🔢 Welcome to Ancient Science of Numbers Bot!\n\n"
            "Commands:\n"
            "/analyze <name> - Analyze a name\n"
            "/birth <day> [month] [year] - Analyze birth date\n"
            "/full <name> <day> [month] [year] - Full analysis\n"
            "/help - Show this help"
        )
    
    async def analyze_name_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /analyze command."""
        if not context.args:
            await update.message.reply_text("Usage: /analyze <name>")
            return
        
        name = ' '.join(context.args)
        try:
            result = analyze_name(name)
            response = (
                f"📊 Name Analysis: {name}\n\n"
                f"Name Number: {result.name_number}\n"
                f"Color: {result.color}\n"
                f"Keynote: {result.keynote}\n"
                f"Cornerstone: {result.cornerstone} ({result.cornerstone_number})\n"
                f"Capstone: {result.capstone} ({result.capstone_number})\n"
                f"Structure: {'Perfect ✓' if result.is_perfect else 'Not Perfect'}"
            )
            await update.message.reply_text(response)
        except Exception as e:
            await update.message.reply_text(f"Error: {str(e)}")
    
    async def analyze_birth_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /birth command."""
        if not context.args:
            await update.message.reply_text("Usage: /birth <day> [month] [year]")
            return
        
        try:
            day = int(context.args[0])
            month = int(context.args[1]) if len(context.args) > 1 else None
            year = int(context.args[2]) if len(context.args) > 2 else None
            
            result = analyze_birth(day, month, year)
            response = (
                f"📅 Birth Analysis\n\n"
                f"Birth Number: {result.birth_number}\n"
                f"Color: {result.color}\n"
                f"Keynote: {result.keynote}\n"
                f"Harmony Group: {result.harmony_group}"
            )
            await update.message.reply_text(response)
        except Exception as e:
            await update.message.reply_text(f"Error: {str(e)}")
    
    async def full_analysis_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /full command."""
        if len(context.args) < 2:
            await update.message.reply_text("Usage: /full <name> <day> [month] [year]")
            return
        
        try:
            # Parse name (everything before the last 1-3 numbers)
            name_parts = []
            num_parts = []
            for arg in context.args:
                if arg.isdigit():
                    num_parts.append(int(arg))
                else:
                    name_parts.append(arg)
            
            if not name_parts or not num_parts:
                await update.message.reply_text("Usage: /full <name> <day> [month] [year]")
                return
            
            name = ' '.join(name_parts)
            day = num_parts[0]
            month = num_parts[1] if len(num_parts) > 1 else None
            year = num_parts[2] if len(num_parts) > 2 else None
            
            result = full_analysis(name, day, month, year)
            
            harmony_status = "✓ IN HARMONY" if result.are_in_harmony else "✗ NOT IN HARMONY"
            
            response = (
                f"🔮 Full Analysis\n\n"
                f"Name: {name}\n"
                f"Name Number: {result.name_analysis.name_number}\n"
                f"Birth Number: {result.birth_analysis.birth_number}\n\n"
                f"Harmony: {harmony_status}\n\n"
                f"Recommendations:\n"
            )
            for rec in result.recommendations:
                response += f"• {rec}\n"
            
            await update.message.reply_text(response)
        except Exception as e:
            await update.message.reply_text(f"Error: {str(e)}")
    
    async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        await start(update, context)
    
    def main():
        """Start the bot."""
        print("Starting Telegram bot...")
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Add command handlers
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", help_cmd))
        application.add_handler(CommandHandler("analyze", analyze_name_cmd))
        application.add_handler(CommandHandler("birth", analyze_birth_cmd))
        application.add_handler(CommandHandler("full", full_analysis_cmd))
        
        print("Bot is running! Press Ctrl+C to stop.")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    
    if __name__ == '__main__':
        main()

else:
    print("\nTo use this Telegram bot example, install python-telegram-bot:")
    print("  pip install python-telegram-bot")
    print("\nThen get a bot token from @BotFather on Telegram")
    print("Set environment variable: export TELEGRAM_BOT_TOKEN='your_token'")
    print("Then run: python examples/telegram_bot_example.py")

