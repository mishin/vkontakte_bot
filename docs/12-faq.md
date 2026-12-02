# FAQ и настройка

Источник: https://vkbottle.readthedocs.io/ru/latest/tutorial/faq/ , https://vkbottle.readthedocs.io/ru/latest/modules/

## Asyncio

### Что такое coroutine?

Coroutine (сопрограмма) — функция, которая должна вызываться через **await**. Когда в Python выполнение кода доходит до `await`, он останавливает выполнение в этой функции и вернётся к ней, пока не выполнит другие сопрограммы и не завершит работу этой функции.

### Не забывайте перед async функцией писать await, иначе она не запустится

```python
import asyncio

async def get_banana() -> str:
    return "banana"

async def main():
    print(get_banana())  # <coroutine object get_banana at 0x...>
    print(await get_banana())  # banana

asyncio.run(main())
```

### Где надо писать await?

Только внутри **async** функций и больше нигде:

```python
# bad
async def foo() -> str:
    return "foo"

def main():
    print(await foo()) # SyntaxError: 'await' outside async function

main()
```

```python
# bad
async def main():
    print("main")
await main()  # SyntaxError: 'await' outside function
```

```python
# good
import asyncio

async def foo() -> str:
    return "foo"

async def main():
    print(await foo())

asyncio.run(main())
```

### Как происходит «блокировка» функции?

В асинхронном программировании блокирующие функции — это все функции без конструкции `await`, работающие на принципе IO. Если заблокировать выполнение надолго, бот зависнет.

Самые частые проблемы блокировок — из-за `time.sleep()`. В async функциях используйте `asyncio.sleep()`:

```python
# bad
time.sleep(10)
```

```python
# good
await asyncio.sleep(10)
```

Также распространённой проблемой является модуль **requests**, **urllib3** и ему производные API-обёртки (**vk_api** и тп). Используйте для этого [aiohttp](https://docs.aiohttp.org/en/stable/client_quickstart.html) (он идёт зависимостью в vkbottle) или используйте встроенный AiohttpClient:

```python
# bad
async def send_httpbin_get() -> dict[str, Any]:
    r = requests.get('http://httpbin.org/get')
    if r.status_code == 200:
        js = r.model_dump_json()
        return js
```

```python
# good, recommended
# see https://vkbottle.rtfd.io/ru/latest/low-level/http-client/
from vkbottle.http import AiohttpClient

async def send_httpbin_get() -> dict[str, Any]:
    http_client = AiohttpClient()
    return await http_client.request_json('http://httpbin.org/get')
```

```python
# good
import aiohttp

async def send_httpbin_get() -> dict[str, Any]:
    async with aiohttp.ClientSession() as session:
        async with session.get('http://httpbin.org/get') as r:
            if r.status == 200:
                js = await r.json()
                return js
```

Подробнее про asyncio: [официальная документация](https://docs.python.org/3/library/asyncio.html).

## Pydantic ValidationError

Объекты типизированы и генерируются на основе [официальной VK-API схемы](https://github.com/VKCOM/vk-api-schema). Её обновляют без предупреждений и из-за этого могут произойти поломки с валидацией объектов. Если это произошло — обновите типы:

```
pip install git+https://github.com/vkbottle/types -U
```

Если не помогло — пишите issue (в **vkbottle**, не в **types**) или в чат ВК/Телеграм.

## Логирование и опциональные зависимости (modules)

VKBottle автоматически выбирает лучшую альтернативу для стандартных библиотек. Эти библиотеки не указаны в зависимостях, поэтому вы должны установить их сами.

- **JSON** (в порядке убывания): `orjson`, `hyperjson`, `ujson`, `json`
- **Logging** (в порядке убывания): `loguru`, `logging`

Рекомендуется использовать `loguru`. По умолчанию уровень логирования выставлен на `DEBUG`. Изменить это можно так:

```python
# logging
import logging
logging.getLogger("vkbottle").setLevel(logging.INFO)
```

```python
# loguru
import sys
from loguru import logger

logger.remove()
logger.add(sys.stderr, level="INFO")
```

Или установить переменную окружения `LOGURU_LEVEL`. Отключить логирование полностью:

```python
from loguru import logger

logger.disable("vkbottle")
```

## Сводка по FAQ

- Какие методы есть во фреймворке? Все, что есть в официальной документации VK, методы в snake_case (см. [01-first-bot.md](01-first-bot.md)).
- Как получить токен пользователя? [vkhost.github.io](https://vkhost.github.io).
- Как получить токен бота? [Быстрый старт чат-бота](https://dev.vk.ru/api/bots/getting-started).
- Как отправить метод, которого нет? `API.request` / `bot.api.request` / `message.ctx_api.request` (см. [01-first-bot.md](01-first-bot.md)).
