# Первый бот и API

Источник: https://vkbottle.readthedocs.io/ru/latest/tutorial/first-bot/ , https://vkbottle.readthedocs.io/ru/latest/low-level/api/

## API — запросы к VK API

Для начала работы с апи следует импортировать нужный объект — `vkbottle.API`:

```python
from vkbottle import API
```

`API` — готовый инструмент для того, чтобы делать запросы к апи вконтакте, приятная особенность этого инструмента в vkbottle — полная типизация ([vkbottle/types](https://github.com/vkbottle/types)).

Для вызова метода используется ключевое слово `await`.

### Первый запрос

Для инициализации `API` вам понадобится строка (токен) или вы можете использовать лист строк (токенов), которые автоматически конвертируются в специальный token-generator.

```python
import asyncio
from vkbottle import API

async def main():
    api = API("token")
    await api.wall.post(message="#vkbottle прекрасен!")

asyncio.run(main())
```

Такой запрос создаст пост на стене группы/пользователя с указанным текстом, параметры запроса принимаются в качестве аргументов.

### Параметры API

- **token** — токен сообщества/пользователя или генератор токенов
- **ignore_error** — игнорировать ошибки VK API
- **http_client** — клиент для запросов
- **request_rescheduler** — рещедулер запросов

```python
from vkbottle import API

api = API(token="token")
await api.messages.send(peer_id=1, message="Привет Павел Дуров!")
```

**Внимание:** Все методы в vkbottle пишутся *снейк-кейсом*. Например, метод `messages.getById` в vkbottle пишется как `api.messages.get_by_id`.

### Captcha-хендлер

Должен решить капчу и вернуть ее код:

```python
from vkbottle import CaptchaError

bot = ...

async def captcha_handler(e: CaptchaError):
    ...
    return code

bot.api.add_captcha_handler(captcha_handler)
```

## Первый бот

```python
from vkbottle.bot import Bot
```

**Bot — это класс исключительно для групп**, если вы хотите использовать юзербота, то сначала ознакомьтесь с разделом про `User`.

Для инициализации бота обязателен аргумент — `token` **или** `api`. `token` нужен для сокращения кода: если вы передадите `token`, будет создан `API` с соответствующим генератором токена.

```python
# Инициализация токеном
bot = Bot(token="token")
# (или) Инициализация с апи
bot = Bot(api=api)
```

Полный пример бота:

```python
from vkbottle.bot import Bot, Message

bot = Bot(token="token")

@bot.on.message(text="Привет")
async def hi_handler(message: Message):
    users_info = await bot.api.users.get(message.from_id)
    await message.answer("Привет, {}".format(users_info[0].first_name))

bot.run_forever()
```

Разбор:

- `@bot.on.message(text="Привет")` — декоратор: если сообщение будет отвечать заданным правилам (`text="привет"`), сработает хендлер под декоратором.
- Для сообщений в vkbottle существует 3 декоратора:
  - `.message` — обрабатывает сообщения и из бесед и из личных переписок;
  - `.private_message` — обрабатывает сообщения только из личных переписок;
  - `.chat_message` — обрабатывает сообщения только из бесед.
- `async def hi_handler(message: Message)` — объявление хендлера, `message` — аргумент, который обязательно вернется в хендлер.
- `users_info = await bot.api.users.get(message.from_id)` — запрос к API, получение информации о пользователе.
- `await message.answer(...)` — отправка сообщения, `answer` — удобный шорткат для ответа на сообщения, аргументы идентичны методу `messages.send`, но шорткат не требует id чата и `random_id`.
- `bot.run_forever()` — помогает асинхронно запустить бота из синхронной среды, если бы была создана асинхронная, вы бы могли использовать `await run_polling()`.

Если представленный код не работает, проверьте поставили ли вы галочки в настройках лонгпола на нужные события (в данном случае на новые сообщения) и сам лонгпол (стабильна версия `5.131`).

Примечание: если вы не хотите использовать простые (high-level) инструменты, вы можете использовать low-level [Polling](07-longpoll.md), или самостоятельно написать всю логику на запросах к api.

## Как получить токен

- Токен для пользователя: самый простой способ воспользоваться сервисом [vkhost.github.io](https://vkhost.github.io).
- Токен для бота (сообщества): [Чат бот Быстрый старт](https://dev.vk.ru/api/bots/getting-started). У бота (токена от сообщества) не все методы доступны в отличие от получения токена через пользователя.

## Как отправить метод, которого нет во фреймворке

Если очень нужно использовать то, чего во фреймворке и официальной документации нет, используйте `API.request`, `Bot.api.request` или `Message.ctx_api.request`. После их выполнения вернётся словарь с json ответом, а не типизированный объект.

```python
import asyncio
from vkbottle.api import API

api = API("token")

async def main():
    await api.request("users.get", {})  # Single request
    # Multiple request for one session
    async for response in api.request_many(
        [api.APIRequest("users.get", {}), api.APIRequest("groups.get", {})]
    ):
        print(response)

asyncio.run(main())
```

Для бота:

```python
import asyncio
from vkbottle.bot import Bot

bot = Bot("token")

async def main():
    print(await bot.api.request("users.get", {}))  # Single request
    # Multiple request for one session
    async for response in bot.api.request_many(
        [bot.api.APIRequest("users.get", {}), bot.api.APIRequest("groups.get", {})]
    ):
        print(response)

asyncio.run(main())
```

Также доступ к классу API можно получить через объект Message с помощью параметра `Message.ctx_api`:

```python
from vkbottle.bot import Bot, Message

bot = Bot(token="token")
admin_ids = [1, 100]

@bot.on.message(text="админы")
async def who_admins(message: Message):
    admins = [f"{adm.first_name} {adm.last_name}" for adm in (await message.ctx_api.users.get(admin_ids))]
    print((await message.ctx_api.request("users.get", {"user_ids": admin_ids})))
    await message.answer(f"Администраторы этого бота: {' '.join(admins)}")

bot.run_forever()
```

## Методы API во фреймворке

Всё что есть в [официальной документации от vk.ru](https://dev.vk.ru/reference). Синтаксис методов, параметры и ошибки аналогичны документации, только методы пишутся в **snake_case**, а не camelCase:

```python
from vkbottle.api import API

api = API("token")
# https://api.vk.ru/method/account.ban
await api.account.ban(owner_id=1)
# https://api.vk.ru/method/account.getBanned
await api.account.get_banned(offset=0, count=1)
```
