# Состояния: State Dispenser и Waiter Machine

Источник: https://vkbottle.readthedocs.io/ru/latest/high-level/handling/state-dispenser/ , https://vkbottle.readthedocs.io/ru/latest/tools/waiter-machine/

## State-Dispenser

StateDispenser'ы нужны, чтобы организовывать веточную систему организации пользователя. Сложное меню — стейты, квиз — стейты, какая-то игра — стейты.

Методы StateDispenser:

- `get(peer_id)` — возвращает `StatePeer` (если запись на запрошенный peer_id существует) или `None` (если нет);
- `set(peer_id, state)` — делает запись;
- `delete(peer_id)` — удаляет запись.

### Работа со стейтами

Получить стейт можно из объекта любого ивента: `event.state_peer.state`.

Ловить пользователей со стейтами в хендлерах можно с помощью `StateRule`:

```python
from vkbottle import BaseStateGroup
from vkbottle.bot import Message, Bot

bot = Bot("t")

class SuperStates(BaseStateGroup):
    AWKWARD_STATE = "awkward"
    CONFIDENT_STATE = "confident"
    TERRIFYING_STATE = "terrifying"

@bot.on.message(state=SuperStates.AWKWARD_STATE)  # StateRule(SuperStates.AWKWARD_STATE)
async def awkward_handler(message: Message):
    await message.answer("oi awkward")

@bot.on.message(lev="/die")
async def die_handler(message: Message):
    await bot.state_dispenser.set(message.peer_id, SuperStates.AWKWARD_STATE)
    return "ok"

bot.run_forever()
```

Примечание: `.set()` может принимать `**payload`, который позже доступен как словарь из `message.state_peer.payload`:

```python
# ... In handler:
await bot.state_dispenser.set(message.peer_id, SuperStates.TERRIFYING_STATE, something=1)

# ... With state:
print(message.state_peer.payload["something"])  # 1
```

Создание стейт-диспенсера для разделяемого кода (из туториала по разделению кода):

```python
from vkbottle import API, BuiltinStateDispenser
from vkbottle.bot import BotLabeler

api = API("token")
labeler = BotLabeler()
state_dispenser = BuiltinStateDispenser()
```

И передача его в бота:

```python
bot = Bot(
    api=api,
    labeler=labeler,
    state_dispenser=state_dispenser,
)
```

## Waiter Machine

Waiter Machine — для создания быстрых воронок без потери скоупа. С его помощью можно реализовать быстрые стейты и написать простейшие воронки.

В отличии от State Dispenser, состояния никуда не сериализуются, поэтому Waiter Machine **не следует использовать** для сложных стейтов, где важна консистентность проведения, например, транзакции или они активны долгое время.

Простейший пример:

```python
from vkbottle.bot import Bot, Message
from vkbottle.tools import WaiterMachine

bot = Bot("...")
wm = WaiterMachine()

@bot.on.message(text="/wm")
async def greeting(message: Message):
    await message.answer("Как тебя зовут?")
    # Следующая строчка остановит выполнение хендлера,
    # и исполнение пойдет дальше только когда будет получено
    # сообщение соответствующее заданным правилам
    # (в данном случае просто от того же пользователя)
    m, _ = await wm.wait(bot.on.message_view, message)
    await message.answer(f"Привет, {m.text.capitalize()}! Будем знакомы.")

bot.run_forever()
```

Из `.wait` возвращается tuple с двумя элементами:

- Объект события, которое разрешило ожидание (в примере выше, `Message`);
- Контекст, который был сформирован в ходе обработки события.

Поэтому его можно сразу раскрыть в две переменные.

В `.wait` можно так же передать правила и `default_behaviour` как именованный аргумент:

```python
await message.answer("Напиши мне твой номер телефона")
m, ctx = await wm.wait(bot.on.message_view, message, RegexRule(PHONE_NUMBER_REGEX), default_behaviour="Неверный формат, напиши еще раз в правильном формате")
```

- `default_behaviour` может принимать Callable, куда придет событие, либо любой другой объект, который будет передан в return manager, привязанный к активному view, и обработан (в примере выше это строка, которая будет отправлена как сообщение).
- `expiration` принимает `timedelta` или `int` (в секундах) для ограничения времени ожидания; если ивент придет позже чем `start_ts + expiration`, то будет вызван drop и ивент будет обработан в обычном view.
- Метод `.drop` используется чтобы сбросить ожидание ивента по идентификатору.
