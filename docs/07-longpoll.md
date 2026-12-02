# LongPoll API (Polling)

Источник: https://vkbottle.readthedocs.io/ru/latest/low-level/polling/ , https://vkbottle.readthedocs.io/ru/latest/high-level/bot/ , https://vkbottle.readthedocs.io/ru/latest/high-level/bot/multibot/ , https://vkbottle.readthedocs.io/ru/latest/tools/loop-wrapper/

Библиотека использует `Polling`, чтобы реализовывать longpoll. Для ботов и юзеров создан соответствующий поллинг (так как они разные). Вы можете написать свой поллинг, базируясь на абстрактном `ABCPolling`.

## Работа с поллингом

### get_server

Получает сервер для поллинга и возвращает его.

### get_event

Получает сервер из `get_server` в параметр и делает долгий POST реквест.

### listen

Асинхронный итератор (будет использован с `async with`). Генерирует приходящие ивенты.

### construct

Принимает API, нужно для того чтобы конструировать поллинг с обновленным API при каждом вызове. Возвращает собственный инстанс, может быть использован в билдер-интерфейсе.

### Стандартные параметры для BotPolling / UserPolling

- **api** — если не указано, будет получено в `listen`;
- **group_id** / **user_id** — если не указано, будет получено в `listen`;
- **wait** — лимит секунд, после которого ВК будет принудительно возвращать ответ на долгий реквест (даже если нет обновлений);
- **rps_delay** — если не указано, задержка равна 0.

### Создание кастомного клиента

Кастомный поллинг должен унаследовать `ABCPolling` и имплементировать вышеупомянутые методы.

## Запуск бота (Long Poll API)

Атрибуты инстанса бота:

- `bot.api` — API
- `bot.router` — Router
- `bot.labeler` / `bot.on` — Labeler
- `bot.polling` — Polling
- `bot.callback` — Callback
- `bot.error_handler` — Error handler
- `bot.loop_wrapper` — Loop Wrapper

### `bot.run_polling()`

Асинхронный запуск longpoll.

### `bot.run_forever()`

Синхронный запуск longpoll. Добавляет `run_polling` в таски `bot.loop_wrapper` и вызывает `bot.loop_wrapper.run()`.

Пример бота на LongPoll:

```python
from vkbottle.bot import Bot, Message

bot = Bot(token="token")

@bot.on.message(text="Привет")
async def hi_handler(message: Message):
    users_info = await bot.api.users.get(message.from_id)
    await message.answer("Привет, {}".format(users_info[0].first_name))

bot.run_forever()
```

**Важно из туториала:** если код не работает — проверьте, поставили ли вы галочки в настройках лонгпола на нужные события (в данном случае на новые сообщения) и сам лонгпол (стабильна версия `5.131`).

## Мультибот (несколько лонгполов)

Мультибот запускает несколько лонгполов на переданных вами API и обрабатывает получаемые ивенты со всех лонгполов с помощью одного основного бота (например, чат-менеджер с субменеджерами).

Для запуска нужен `run_multibot`, он добавляет `run_polling` в таски и запускает eventloop. Импортируется из `vkbottle.bot`:

```python
run_multibot(bot, apis, polling_type=BotPolling)
```

- Основному боту передавать токен для создания API не нужно.
- `apis` — любой итерируемый объект (можно сделать свой генератор).
- `polling_type` — если вы кастомизируете поллинг, можете изменить это значение.

Пример: https://github.com/vkbottle/vkbottle/tree/master/examples/high-level/multibot.py

## Loop Wrapper

`LoopWrapper` нужен чтобы контролировать ивент-луп для работы с `asyncio` и хранить основные таски, `startup` и `shutdown`, которые будут исполнены только при запуске ивент-лупа через `run_forever`.

### Таски

```python
from vkbottle import LoopWrapper

async def my_task():
    ...

lw = LoopWrapper()
lw.add_task(my_task())
lw.run()
```

### on_startup и on_shutdown

`on_startup`-корутины запустятся перед запуском ивент-лупа, `on_shutdown` при остановке. В экземпляре `LoopWrapper` они являются списками с корутинами:

```python
from vkbottle import LoopWrapper

async def startup_task():
    print("This is startup")

async def shutdown_task():
    print("This is shutdown")

lw = LoopWrapper()
lw.on_startup.append(startup_task())
lw.on_shutdown.append(shutdown_task())
lw.run()
```

### interval

Легкий темплейт для создания тасков с бесконечно повторяющимися действиями в интервале:

```python
from vkbottle import LoopWrapper

lw = LoopWrapper()

@lw.interval(seconds=10)
async def repeated_task():
    print("I'll print this every 10 seconds!")

lw.run()
```

### timer

Легкий темплейт для создания отложенного таска:

```python
from vkbottle import LoopWrapper

lw = LoopWrapper()

@lw.timer(seconds=10)
async def delayed_task():
    print("I'll print this after 10 seconds!")

lw.run()
```

**Внимание:** Если вы используете `LoopWrapper` вместе с `Bot`, учтите, что `Bot` уже имеет свой `LoopWrapper`, доступный по пути `bot.loop_wrapper` и запускаемый при вызове `bot.run_forever()`.
