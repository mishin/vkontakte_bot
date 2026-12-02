"""Клиент AI (OpenAI-совместимый API), история диалогов и инструмент погоды.

История хранится в SQLite (см. db.py). Погода запрашивается через внешний
сервис Open-Meteo: модель вызывает функцию get_weather (function calling),
поэтому «живые» погодные данные не зависят от знаний самой модели.
"""

from __future__ import annotations

import json

from loguru import logger
from openai import AsyncOpenAI

import weather
from config import (
    AI_API_KEY,
    AI_BASE_URL,
    AI_MODEL,
    AI_SYSTEM_PROMPT,
    WEATHER_DEFAULT_CITY,
)
from db import db

client = AsyncOpenAI(api_key=AI_API_KEY, base_url=AI_BASE_URL)

# Лимит текста сообщения ВКонтакте — 4096 символов
MAX_ANSWER_LEN = 4096
# Сколько раз подряд разрешаем модели вызывать инструменты
MAX_TOOL_ROUNDS = 3

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "Узнать текущую погоду в городе. Используй, когда пользователь "
                "спрашивает о погоде, температуре, осадках или ветре."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": (
                            "Название города в именительном падеже, например «Москва»"
                        ),
                    }
                },
                "required": ["city"],
            },
        },
    }
]


def _system_prompt() -> str:
    parts = [
        AI_SYSTEM_PROMPT,
        "Если пользователь спрашивает о текущей погоде, вызови инструмент "
        "get_weather и не выдумывай погодные данные.",
    ]
    if WEATHER_DEFAULT_CITY:
        parts.append(
            "Если город не указан, используй город по умолчанию: "
            f"{WEATHER_DEFAULT_CITY}."
        )
    return "\n\n".join(parts)


async def _call_tool(name: str, arguments: str) -> str:
    """Выполнить инструмент, вызванный моделью, и вернуть JSON-результат."""
    if name != "get_weather":
        return json.dumps({"error": f"неизвестный инструмент: {name}"}, ensure_ascii=False)

    try:
        args = json.loads(arguments or "{}")
    except json.JSONDecodeError:
        return json.dumps({"error": "не удалось разобрать аргументы"}, ensure_ascii=False)

    city = str(args.get("city", "")).strip() or WEATHER_DEFAULT_CITY
    if not city:
        return json.dumps({"error": "город не указан"}, ensure_ascii=False)

    try:
        current = await weather.get_weather(city)
    except weather.WeatherError as exc:
        logger.warning("Погода недоступна ({}): {}", city, exc)
        return json.dumps({"error": str(exc)}, ensure_ascii=False)

    return json.dumps({"result": current.as_text()}, ensure_ascii=False)


async def _create_completion(messages: list[dict]):
    return await client.chat.completions.create(
        model=AI_MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
    )


async def _complete(messages: list[dict]) -> str:
    """Запрос к модели с обработкой вызовов инструментов."""
    try:
        response = await _create_completion(messages)
    except Exception as exc:  # noqa: BLE001
        # Часть OpenAI-совместимых провайдеров не поддерживает function calling:
        # повторяем запрос без инструментов, чтобы бот продолжал отвечать.
        logger.warning("Запрос с tools не удался, повтор без инструментов: {}", exc)
        response = await client.chat.completions.create(
            model=AI_MODEL,
            messages=messages,
        )

    for _ in range(MAX_TOOL_ROUNDS):
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content or ""

        messages.append(message.model_dump(exclude_none=True))
        for call in message.tool_calls:
            result = await _call_tool(call.function.name, call.function.arguments)
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )

        response = await _create_completion(messages)

    return "Не удалось получить ответ от AI, попробуйте позже."


async def ask_ai(peer_id: int, text: str) -> str:
    """Отправить текст в AI и вернуть ответ, сохранив диалог в БД."""
    history = await db.get_history(peer_id)
    messages: list[dict] = [
        {"role": "system", "content": _system_prompt()},
        *history,
        {"role": "user", "content": text},
    ]

    answer = (await _complete(messages)).strip()

    # Сохраняем только успешный обмен, чтобы ошибки не засоряли историю
    await db.add_message(peer_id, "user", text)
    await db.add_message(peer_id, "assistant", answer)

    return answer[:MAX_ANSWER_LEN]
