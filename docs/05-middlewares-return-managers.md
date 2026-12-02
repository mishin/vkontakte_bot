# Мидлвари и return-менеджеры

Источник: https://vkbottle.readthedocs.io/ru/latest/tutorial/middlewares-return-managers/ , https://vkbottle.readthedocs.io/ru/latest/high-level/handling/middleware/ , https://vkbottle.readthedocs.io/ru/latest/high-level/handling/return-manager/

## Мидлвари

Мидлвари — так называемые внешние слои, покрывающие обработку хендлеров. У мидлварей есть два состояния: `pre` и `post`. `pre` — то, что происходит до начала поиска хендлера (когда только нашелся нужный `view`), а `post` — то, что происходит когда хендлер уже был обработан и известно все о прошедшей обработке: какие хендлеры сработали, что они вернули.

```python
from vkbottle import BaseMiddleware
from vkbottle.bot import Message
```

```python
class MiddlewareName(BaseMiddleware[Message]):
```

Так как мидлварь обрабатывает именно сообщения, нужно указать тип в дженерике — `Message` из `vkbottle.bot`.

### async def pre(self)

`pre` имеет доступ к ивенту через `self` и может вернуть ошибку через `self.stop` или обновить контекст через `self.send`.

Отсеивание всех сообщений от ботов:

```python
from vkbottle.bot import Message
from vkbottle import BaseMiddleware, MiddlewareResponse

class NoBotMiddleware(BaseMiddleware[Message]):
    async def pre(self):
        if self.event.from_id < 0:
            self.stop("from_id меньше 0")
```

### async def post(self)

`post` уже никак не может повлиять на обработку ивента. Обычно его используют для статистики и логов:

```python
from vkbottle.bot import Message
from vkbottle import BaseMiddleware

class LogMiddleware(BaseMiddleware[Message]):
    async def post(self):
        if not self.handlers:
            return
        print(f"{len(self.handlers)} хендлеров сработало на сообщение. "
              f"Они вернули {self.handle_responses}, "
              f"все они принадлежали к view {self.view}")
```

`pre` и `post` можно использовать и одновременно в одном мидлваре.

### Регистрация мидлварей

Чтобы зарегистрировать мидлварь, нужно определиться с view, к которому он принадлежит; в лейблере `MessageView` располагается по адресу `.message_view`. У каждого view есть метод `register_middleware`:

```python
bot.labeler.message_view.register_middleware(NoBotMiddleware)
bot.labeler.message_view.register_middleware(LogMiddleware)
```

Методом `register_middleware` можно пользоваться и как декоратором.

### Технические детали

- `pre`/`post` не принимают аргументов, должны возвращать `None`:
  - `self.stop(ошибка)` — исполнение view срочно останавливается;
  - `self.send({ключ: значение})` — в контекст добавляются аргументы (ключ — имя аргумента).
- `BaseMiddleware` имеет доступ к атрибутам:
  - `event` (сам евент);
  - `view: ABCView` (с которым был обработан ивент);
  - `handle_responses: list` (все то, что вернули хендлеры по порядку их исполнения);
  - `handlers: list[ABCHandler]` (все хендлеры, что были исполнены).
- Тип ивента указывается в дженерике конструктора мидлвари. Для `message_view` это `Message`, а для `raw_event_view` — словарь.

## Return-менеджеры

Возвращая значения некоторых типов из хендлера, сработают хендлеры return-менеджера, которые произведут некоторые действия. Для `MessageView`:

| тип значения | что произойдет |
|---|---|
| str | строка отправится как сообщение |
| `tuple` или `list` | все элементы будут конвертированы в строки и отправлены как сообщения |
| dict | словарь распакуется как непозиционные аргументы для метода `message.answer` |

Реализация для сообщений ботов:

```python
from vkbottle import BaseReturnManager
from vkbottle.bot import Message
from typing import Union

class BotMessageReturnHandler(BaseReturnManager):
    @BaseReturnManager.instance_of(str)
    async def str_handler(self, value: str, message: Message, _: dict[str, Any]):
        await message.answer(value)

    @BaseReturnManager.instance_of((tuple, list))
    async def iter_handler(self, value: tuple | list, message: Message, _: dict[str, Any]):
        [await message.answer(str(e)) for e in value]

    @BaseReturnManager.instance_of(dict)
    async def dict_handler(self, value: dict, message: Message, _: dict[str, Any]):
        await message.answer(**value)
```

Первым аргументом в хендлер приходит само значение, полученное из хендлера, вторым — объект ивента, третьим — данные из рулзов и мидлварей. Хендлеры оборачиваются в декоратор `instance_of`, который принимает в качестве единственного аргумента тип или кортеж типов.
