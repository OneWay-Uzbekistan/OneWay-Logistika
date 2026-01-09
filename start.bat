@echo off
ECHO Starting Django server and Telegram bot...

ECHO Starting Django server (Daphne) in a new window...
start "Daphne Server" cmd /k "daphne -p 8000 conf.asgi:application"

ECHO Starting Telegram Bot in a new window...
start "Telegram Bot" cmd /k "python manage.py start_telegram_bot"

ECHO Starting Auto-Deletion Loop in a new window...
start "Auto-Deletion Loop" cmd /k "python manage.py run_auto_deletion"

ECHO All processes have been started in separate windows.
ECHO To stop them, simply close their respective windows.
