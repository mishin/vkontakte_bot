"""Ответы на входящие сообщения при помощи AI.

Логика ответов:
- ЛС (peer_id < 2_000_000_000) — отвечаем на все текстовые сообщения;
- беседы (peer_id >= 2_000_000_000) — только если бота упомянули
  или ответили реплаем на его сообщение.

Перед отправкой в AI упоминание бота вырезается из текста.
Команда /reset очищает историю диалога в БД.
"""

import re
from loguru import logger


from vkbottle.bot import BotLabeler, Message

from ai import ask_ai
from db import db

bl = BotLabeler()

# Смещение peer_id беседы (vkbottle.tools.mini_types.base.message.PEER_ID_OFFSET)
PEER_ID_OFFSET = 2_000_000_000


def _bot_mention_pattern(message: Message) -> re.Pattern[str] | None:
    """Регулярка на упоминание бота в тексте: [club123|Название] / [public123|Название]."""
    if not message.group_id:
        return None
    return re.compile(rf"\[(?:club|public|id){abs(message.group_id)}\|[^\]]*\]")


def _is_private(message: Message) -> bool:
    return message.peer_id < PEER_ID_OFFSET


def _is_mentioned(message: Message) -> bool:
    # vkbottle с replace_mention=True сам вырезает ведущее упоминание
    # и выставляет is_mentioned; но упоминание может стоять и в середине текста
    if message.is_mentioned:
        return True
    pattern = _bot_mention_pattern(message)
    return bool(pattern and pattern.search(message.text))


def _replied_to_bot(message: Message) -> bool:
    reply = message.reply_message
    # Сообщения бота в беседе приходят с отрицательным from_id (-group_id)
    return bool(
        reply is not None
        and message.group_id
        and reply.from_id == -message.group_id
    )


def _should_answer(message: Message) -> bool:
    if message.action is not None or not message.text:
        return False
    # Команды обслуживаются отдельными хендлерами
    if message.text.lstrip().startswith("/"):
        return False
    if _is_private(message):
        return True
    return _is_mentioned(message) or _replied_to_bot(message)


def _clean_text(message: Message) -> str:
    """Вырезает упоминание бота из текста и схлопывает лишние пробелы."""
    text = message.text
    pattern = _bot_mention_pattern(message)
    if pattern is not None:
        text = pattern.sub("", text)
    text = " ".join(text.split())
    # Убираем пробел перед знаком препинания: "привет , ты тут?" -> "привет, ты тут?"
    return re.sub(r"\s+([,.!?;:])", r"\1", text)


@bl.message(text=["/reset", "/сброс"])
async def reset_history(message: Message):
    # В беседах очищать историю может только тот, кто обратился к боту
    if not _is_private(message) and not (
        _is_mentioned(message) or _replied_to_bot(message)
    ):
        return
    await db.clear_history(message.peer_id)
    await message.answer("История диалога очищена 🧹")


@bl.message(func=_should_answer)
async def ai_reply(message: Message):
    text = _clean_text(message)
    if not text:
        # Пользователь просто упомянул бота без текста — отправлять нечего
        return
    try:
        reply = await ask_ai(message.peer_id, text)
    except Exception as exc:
        logger.exception("Ошибка AI API: {}", exc)
        await message.answer("Не получилось получить ответ от AI, попробуйте позже 🙈")
        return

    await message.answer(reply)
