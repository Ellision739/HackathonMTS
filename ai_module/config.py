# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# GigaChat
GIGACHAT_API_KEY = os.getenv("GIGACHAT_API_KEY", "")

# Прокси
PROXY_URL = os.getenv("PROXY_URL", None)

MAX_MATERIALS_PER_STEP = 3

def validate_config():
    """Проверяет, что все необходимые переменные заданы"""
    errors = []
    if not TELEGRAM_BOT_TOKEN:
        errors.append("TELEGRAM_BOT_TOKEN не задан в .env файле")
    if not GIGACHAT_API_KEY:
        errors.append("GIGACHAT_API_KEY не задан в .env файле")
    if errors:
        raise ValueError("\n".join(errors))
    return True