"""Глобальная конфигурация бота: переменные окружения, API, лейблер, стейт-диспенсер."""

import os

from dotenv import load_dotenv
from vkbottle import API, BuiltinStateDispenser
from vkbottle.bot import BotLabeler

load_dotenv()

# --- ВКонтакте ---
VK_TOKEN = os.getenv("VK_TOKEN")
if not VK_TOKEN:
    raise RuntimeError("VK_TOKEN не задан. Скопируйте .env.example в .env и заполните его.")

# --- AI (OpenAI-совместимый API) ---
AI_API_KEY = os.getenv("AI_API_KEY")
if not AI_API_KEY:
    raise RuntimeError("AI_API_KEY не задан. Скопируйте .env.example в .env и заполните его.")

AI_BASE_URL = os.getenv("AI_BASE_URL", "https://api.openai.com/v1")
AI_MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")
AI_SYSTEM_PROMPT = os.getenv(
    "AI_SYSTEM_PROMPT",
    "Ты — дружелюбный и полезный бот в чате ВКонтакте. "
    "Отвечай на языке собеседника, кратко и по делу.",
)

# --- Хранилище (SQLite) ---
DB_PATH = os.getenv("DB_PATH", "bot.db")
# Сколько последних сообщений диалога держать в истории
AI_MAX_HISTORY = int(os.getenv("AI_MAX_HISTORY", "20"))

# --- Погода (Open-Meteo, API-ключ не нужен) ---
# Город по умолчанию, если пользователь не назвал его (необязательно)
WEATHER_DEFAULT_CITY = os.getenv("WEATHER_DEFAULT_CITY", "")
WEATHER_TIMEOUT = float(os.getenv("WEATHER_TIMEOUT", "10"))

# --- Составляющие фреймворка (см. docs/03-code-separation.md) ---
api = API(VK_TOKEN)
labeler = BotLabeler()
state_dispenser = BuiltinStateDispenser()

# vkbottle вырезает ведущее упоминание бота из текста сообщения
# и делает доступным message.is_mentioned (см. tools/mini_types/base/mention.py)
labeler.message_view.replace_mention = True
