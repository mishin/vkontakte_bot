"""Точка входа бота: LongPoll API."""

from loguru import logger
from vkbottle import Bot

from config import api, labeler, state_dispenser
from db import db
from handlers import labelers

for custom_labeler in labelers:
    labeler.load(custom_labeler)

bot = Bot(
    api=api,
    labeler=labeler,
    state_dispenser=state_dispenser,
)

if __name__ == "__main__":
    # Инициализируем SQLite до старта LongPoll и закрываем при остановке
    bot.on_startup.append(db.connect())
    bot.on_shutdown.append(db.close())
    logger.info("Запуск бота (LongPoll)...")
    bot.run()
