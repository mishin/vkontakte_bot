# Правила (rules)

Источник: https://vkbottle.readthedocs.io/ru/latest/tutorial/rules/ , https://vkbottle.readthedocs.io/ru/latest/high-level/handling/rules/

Для того чтобы хендлер ловил только нужные сообщения/другие ивенты, нужны правила (rules, «рулзы»).

**Внимание:** Все встроенные рулзы работают только с объектом `Message` (и `MessageEvent` из `vkbottle.bot`), для обработки сырых евентов нужно писать свою реализацию.

## Способы использования правил

1. Импортировать их из `vkbottle.dispatch.rules.base` и использовать, инициализируя прямо в декораторе:

```python
from vkbottle.dispatch.rules.base import CommandRule

@bot.on.message(CommandRule("say", ["!", "/"], 1))
async def say_handler(message: Message, args: tuple[str]):
    await message.answer(f"<<{args[0]}>>")
```

2. Использовать шорткаты:

```python
@bot.on.message(command=("say", 1))
async def say_handler(message: Message, args: tuple[str]):
    await message.answer(f"<<{args[0]}>>")
```

Примечание: некоторые правила принимают в качестве аргумента итерируемый объект. Например, `CommandRule` принимает два аргумента: `command` и `args_count`, но при использовании шортката можно передавать их в кортеже: `@bot.on.message(command=("help", 0))`.

## Список шорткатов (Labeler Custom Rules)

- `from_chat` — от `PeerRule`
- `mention` — от `MentionRule`
- `command` — от `CommandRule`
- `from_user` — от `FromUserRule`
- `peer_ids` — от `FromPeerRule`
- `sticker` — от `StickerRule`
- `attachment` — от `AttachmentTypeRule`
- `levenshtein` и `lev` — от `LevenshteinRule`
- `length` — от `MessageLengthRule`
- `action` — от `ChatActionRule`
- `payload` — от `PayloadRule`
- `payload_contains` — от `PayloadContainsRule`
- `payload_map` — от `PayloadMapRule`
- `func` — от `FuncRule`
- `coroutine` и `coro` — от `CoroutineRule`
- `state` — от `StateRule`
- `state_group` — от `StateGroupRule`
- `regexp` и `regex` — от `RegexRule`
- `macro` — от `MacroRule`
- `text` — от `VBMLRule`
- `fuzzy` — от `FuzzyTextRule`

Логика рулзов: https://github.com/vkbottle/vkbottle/blob/master/vkbottle/dispatch/rules/base.py

## Создание собственных правил

Правило — это класс, соответствующий интерфейсу `ABCRule`, который должен реализовать лишь один асинхронный метод `check`, принимающий ивент и возвращающий `False`, если проверка не пройдена, и `True` либо словарь с аргументами, которые будут распакованы в хендлер как непозиционные аргументы.

### Напрямую

```python
from typing import Union
from vkbottle.bot import Message
from vkbottle.dispatch.rules import ABCRule

class MyRule(ABCRule[Message]):
    async def check(self, event: Message) -> bool:
        return len(event.text) < 100
```

Использование первым способом:

```python
@bot.on.message(MyRule())
```

Вторым способом использовать правило в таком виде не получится из-за отсутствия параметров — предлагается кастомизировать его через `__init__`:

```python
# Новый вид правила
class MyRule(ABCRule[Message]):
    def __init__(self, lt: int = 100):
        self.lt = lt

    async def check(self, event: Message) -> bool:
        return len(event.text) < self.lt
```

Затем, предварительно (до объявления хендлеров), зарегистрировать правило в локальный лейблер:

```python
bot.labeler.custom_rules["my_rule"] = MyRule
```

И использовать вторым способом:

```python
@bot.on.message(my_rule=50)
```

### Через правила-врапперы

Правила-врапперы — правила, которые исполняют какой-то код, который получают как параметры. Из коробки: `func` (шорткат для `FuncRule`), `coro`/`coroutine` (шорткат для `CoroutineRule`).

`FuncRule` принимает в качестве аргумента функцию (которая может быть лямбдой):

```python
@bot.on.message(func=lambda message: len(message.text) < 100)
```

## Хендлер и возврат аргументов из правил

Если правило вернуло словарь, то он будет распакован и передан в качестве аргументов в хендлер, если он принимает их:

```python
# Кастомное правило MyRule возвращает словарь {"some_key": "some_value"}

@bot.on.message(MyRule())
async def some_key_handler(message: Message, some_key: str):
    await message.answer(f"some_key={some_value}")

@bot.on.message(MyRule())
async def regular_handler(message: Message):
    await message.answer("Этот хендлер не принимает аргумент 'some_key', поэтому он и не был передан")

@bot.on.message(MyRule())
async def kwargs_handler(message: Message, **kwargs: Any):
    await message.answer(f"В хендлере переданы аргументы: {kwargs}")
    # В хендлере переданы аргументы: {"some_key": "some_value"}
```
