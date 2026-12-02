# Обработка ошибок

Источник: https://vkbottle.readthedocs.io/ru/latest/tutorial/error-handling/ , https://vkbottle.readthedocs.io/ru/latest/low-level/exception_handling/error-handler/

## try ... except VKAPIError

`VKAPIError` — подтип `CodeException`, особенность которого заключается в том, что ошибка идентифицируется в except и без указанного кода (`except VKAPIError`) и при указании кода (`except VKAPIError[code]`).

В `VKAPIError` есть два поля:

- `code` — код ошибки, int;
- `error_msg` — описание ошибки, str.

```python
from vkbottle import VKAPIError

try:
    await api.wall.post()
except VKAPIError as e:
    print("Возникла ошибка", e.code)
```

## try ... except VKAPIError[code]

Список всех ошибок с их кодами: https://dev.vk.ru/reference/errors

```python
try:
    await api.messages.send(peer_id=1, message="привет!", random_id=0)
except VKAPIError[902] as e:
    print("не могу отправить сообщение из-за настроек приватности")
except VKAPIError as e:
    print("не могу отправить:", e.error_msg)
```

## Специфичные ошибки

Некоторые ошибки vk имеют дополнительные поля:

- `CaptchaError`:
  - `captcha_sid` — идентификатор captcha, str;
  - `captcha_img` — ссылка на изображение, str.

## ErrorHandler

У `ErrorHandler` есть 4 метода:

- `register_error_handler` — декоратор, принимающий типы ошибок и асинхронную функцию-хендлер. Если возникнет одна из указанных ошибок (или её подтипа), исполнится указанный хендлер.
- `register_undefined_error_handler` — декоратор, принимающий тип ошибки и асинхронную функцию-хендлер. Если возникнет неизвестная ошибка, исполнится этот хендлер.
- `handle` — принимает экземпляр ошибки. Передаёт ошибку в соответствующий хендлер. Если для данной ошибки нет хендлера, поднимает её.
- `catch` — декоратор. Ловит ошибки из декорированной функции и передаёт их методу `handle`.

```python
from vkbottle import Bot, VKAPIError

bot = Bot("token")

@bot.error_handler.register_error_handler(RuntimeError)
async def runtime_error_handler(e: RuntimeError):
    print("возникла ошибка runtime", e)

@bot.error_handler.register_error_handler(VKAPIError[902])
async def unable_to_write_handler(e: VKAPIError):
    print("человек не разрешил отправлять сообщения", e)
```

Регистрация сразу для нескольких типов ошибок:

```python
from typing import Union
from vkbottle import Bot, VKAPIError

bot = Bot("token")

@bot.error_handler.register_error_handler(TypeError, ValueError)
async def type_or_value_error_handler(e: TypeError | ValueError):
    print("возникла ошибка type или value", e)

@bot.error_handler.register_error_handler(*VKAPIError[6, 9])
async def limit_reached_write_handler(e: VKAPIError):
    print("ой, слишком много запросов", e)
```

У `ErrorHandler` есть параметр `redirect_arguments: bool`, который позволяет передавать в хендлер аргументы из задекорированной с помощью `catch` функции. В связке с ботом позволяет передать в хендлер контекстные аргументы из правил и мидлварей.

## Техническая документация ErrorHandler

Параметры конструктора:

```python
from vkbottle import ErrorHandler

error_handler = ErrorHandler(redirect_arguments=False, raise_exceptions=False)
# Если redirect_arguments = True, то все аргументы обернутой функции будут поступать и в хендлер исключения
# Если raise_exceptions = True, то все необработанные исключения будут выброшены (игнорируется, если есть обработчик для ненайденных ошибок)

@error_handler.register_error_handler(RuntimeError)
async def exc_handler_runtime(e: RuntimeError):
    print("Oh no runtime error occurred:", e)

@error_handler.register_error_handler(LookupError)
async def exc_handler_lookup(e: LookupError):
    print("Oh no lookup error occurred:", e)
```

Хендлер для ненайденных ошибок:

```python
@error_handler.register_undefined_error_handler
async def exc_handler_undefined(e: Exception):
    print("Oh no unknown error occurred", e)
```

Декоратор `catch`:

```python
@error_handler.catch
async def main():
    raise LookupError("I ve lost my keys")

import asyncio
asyncio.run(main())
# Oh no lookup error occurred: I've lost my keys
```

## Captcha-хендлер

```python
from vkbottle import CaptchaError

bot = ...

async def captcha_handler(e: CaptchaError):
    ...
    return code

bot.api.add_captcha_handler(captcha_handler)
```
