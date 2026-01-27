import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from django.core.management.base import BaseCommand
from main.models import TelegramBotSettings

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message when the /start command is issued."""
    settings = await asyncio.to_thread(TelegramBotSettings.load)
    welcome_message = settings.welcome_message or "Welcome to the bot!"
    await update.message.reply_text(welcome_message)

class Command(BaseCommand):
    help = 'Starts the Telegram bot'

    def handle(self, *args, **options):
        self.stdout.write("Starting Telegram bot...")
        
        settings = TelegramBotSettings.load()
        bot_token = settings.bot_token

        if not bot_token:
            self.stderr.write(self.style.ERROR("Telegram bot token is not set in the settings."))
            return

        application = Application.builder().token(bot_token).build()

        application.add_handler(CommandHandler("start", start))

        self.stdout.write(self.style.SUCCESS("Telegram bot started successfully."))
        application.run_polling()
