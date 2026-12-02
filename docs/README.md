# Документация VKBottle (рабочие заметки)

Источник: https://vkbottle.readthedocs.io/ru/latest/
Все примеры кода взяты напрямую с сайта документации.

## Оглавление

| Файл | Тема | Источник |
|---|---|---|
| [01-first-bot.md](01-first-bot.md) | Первый бот, API, получение методов | `tutorial/first-bot`, `low-level/api`, `tutorial/faq` |
| [02-rules.md](02-rules.md) | Правила (rules) и их шорткаты, свои правила | `tutorial/rules`, `high-level/handling/rules` |
| [03-code-separation.md](03-code-separation.md) | Разделение кода на модули (лейблеры) | `tutorial/code-separation`, `high-level/bot/labeler` |
| [04-keyboards-attachments.md](04-keyboards-attachments.md) | Клавиатуры, вложения, шаблоны | `tutorial/keyboards-attachments`, `tools/keyboard`, `tools/template` |
| [05-middlewares-return-managers.md](05-middlewares-return-managers.md) | Мидлвари и return-менеджеры | `tutorial/middlewares-return-managers`, `high-level/handling/middleware`, `high-level/handling/return-manager` |
| [06-error-handling.md](06-error-handling.md) | Обработка ошибок VK API и исключений | `tutorial/error-handling`, `low-level/exception_handling/error-handler` |
| [07-longpoll.md](07-longpoll.md) | **LongPoll API**: Polling, запуск бота, мультибот, LoopWrapper | `low-level/polling`, `high-level/bot`, `high-level/bot/multibot`, `tools/loop-wrapper` |
| [08-callback-api.md](08-callback-api.md) | Callback API, webhook, callback-кнопки | `tutorial/callback-bot`, `low-level/callback`, `tools/message-event` |
| [09-states-waiter.md](09-states-waiter.md) | State Dispenser и Waiter Machine | `high-level/handling/state-dispenser`, `tools/waiter-machine` |
| [10-tools.md](10-tools.md) | Загрузчики файлов, форматирование, хранилища, VKScript, HTTP-клиент | `tools/uploaders`, `tools/formatting`, `tools/storage`, `tools/vkscript`, `low-level/http-client` |
| [11-architecture.md](11-architecture.md) | Внутреннее устройство: Handler, View, Router, Labeler, User | `high-level/handling/*`, `high-level/bot/*`, `high-level/user` |
| [12-faq.md](12-faq.md) | FAQ: asyncio, токены, отсутствующие методы, логирование, типы | `tutorial/faq`, `modules` |

## Ключевые факты

- Фреймворк **асинхронный** (asyncio + aiohttp). Используйте `await` вместо блокирующих вызовов (`time.sleep` → `asyncio.sleep`, `requests` → `AiohttpClient`/`aiohttp`).
- Все методы VK API пишутся в **snake_case**: `messages.getById` → `api.messages.get_by_id`.
- `Bot` — только для **групп** (сообществ). Для юзербота есть `User` из `vkbottle.user` (использование юзерботов нарушает правила ВКонтакте).
- Два способа получения событий: **LongPoll** (`bot.run_forever()` / `bot.run_polling()`) и **Callback API** (`bot.setup_webhook()` / `bot.process_event(event)`).
- Стабильная версия Long Poll API, упомянутая в документации: **5.131**.
