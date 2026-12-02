# Архитектура: Handler, View, Router, Labeler, User

Источник: https://vkbottle.readthedocs.io/ru/latest/high-level/handling/ , https://vkbottle.readthedocs.io/ru/latest/high-level/bot/ , https://vkbottle.readthedocs.io/ru/latest/high-level/user/

## Handler

Хендлеры — конечная точка в обработке событий. Хендлеры могут быть блокирующими (если нашелся подходящий хендлер, другие уже не проверяются и не выполняются) и не блокирующими. По умолчанию все хендлеры являются блокирующими.

```python
from vkbottle.bot import Bot, Message

bot = Bot("token")

@bot.on.message()
async def any_message(message: Message):
    await message.answer("Привет я бот")

bot.run_forever()
```

Хендлеры ботов:

- `.message` — на все сообщения (и из чата, и из личных сообщений);
- `.chat_message` — на сообщения из чатов;
- `.private_message` — на сообщения из личных диалогов.

Примечание: типы хендлеров выше просто оперируют предустановленным правилом `PeerRule`: в `message` оно не предустанавливается, в `chat_message` — `PeerRule(True)`, в `private_message` — `PeerRule(False)`.

В качестве аргументов декоратор принимает инстансы правил (`ABCRule`), а в качестве `kwargs` — значение из custom_rules.

## View

View — «большой хендлер», имплементирующий индивидуальную логику работы с мидлварями, стейт-менеджером и производными хендлеров. View являются блокирующими менеджерами хендлеров: если `process_event` у view вернул `True`, то другие view уже не будут проверяться.

Процедура: сначала обрабатывается `process_view`, который должен вернуть boolean; если `True` — вызывается `handle_event`, отвечающий за подбор хендлера.

У каждого view существует минимум **4** атрибута:

- `handlers` — лист из `ABCHandler`;
- `middlewares` — сет из классов `BaseMiddleware`;
- `middleware_instances` — лист объектов `BaseMiddleware`, используется в `view.pre_middleware` и `view.post_middleware`;
- `handler_return_manager` — `BaseReturnManager`.

Из них рекомендуются 2 атрибута: `handlers` и `middlewares`.

Метод `register_middleware(BaseMiddleware)` — добавляет мидлварь в `view.middlewares`.

Пример собственного view (сокращённо — полный код на странице документации):

```python
from vkbottle import ABCView, MiddlewareResponse
from vkbottle_types.events.bot_events import PollVoteNew

class VoteView(ABCView):
    def __init__(self):
        super().__init__()

    async def process_event(self, event: dict[str, Any]) -> bool:
        # Эта функция принимает ивент в форме словаря,
        # она должна определить подходит ли ивент под
        # текущий view или нет и вернуть соответствующее
        # boolean-значение
        return event["type"] == "poll_vote_new"

    async def handle_event(
        self, event: dict, ctx_api: "ABCAPI", state_dispenser: "ABCStateDispenser"
    ):
        # Эта функция полностью обрабатывает полученный ивент
        vote = PollVoteNew(**event)
        vote.object.state_peer = await state_dispenser.cast(vote.object.user_id)

        mw_instances = await self.pre_middleware(vote)
        if mw_instances is None:
            return logger.info("Обработка остановлена, pre_middleware вернул ошибку")

        handlers = []
        handler_responses = []
        context = dict()
        for handler in self.handlers:
            if not await handler.filter(vote, context):
                continue
            handler_responses.append(await handler.handle(vote, **context))
            handlers.append(handler)
            if handler.blocking:
                break

        # Запуск post-мидлварей
        await self.post_middleware(mw_instances, handler_responses, handlers)
```

Регистрация хендлеров в своём view через `FromFuncHandler`:

```python
from vkbottle.bot import Bot, rules, BotLabeler
from vkbottle.dispatch.handlers import FromFuncHandler
from vkbottle_types.events.bot_events import PollVoteNew

async def vote_up(vote: PollVoteNew):
    print(
        "{} со стейтом {} голосует за {}".format(
            vote.object.user_id, vote.object.state_peer, vote.object.option_id
        )
    )

async def vote_up_admin(vote: PollVoteNew):
    print("Админ проголосовал за {}", vote.object.option_id)

my_view = VoteView()
my_view.handlers = [
    FromFuncHandler(
        vote_up_admin,
        rules.FuncRule(lambda v: v.object.user_id in admin_ids),
    ),
    FromFuncHandler(vote_up),
]

class MyLabeler(BotLabeler):
    def views(self) -> dict[str, "ABCView"]:
        # Из views должны быть возвращены все view которые
        # будут позже обрабатываться роутером
        return {"vote_view": my_view}

bot = Bot()
bot.labeler = MyLabeler()
admin_ids = [1]
```

## Router

Роутер — компонент, который принимает запрос и передает его в подходящий view. Также роутер передает ошибки, возникающие во время выполнения view.

Атрибуты:

- `views` — словарь с view, которые будут обрабатываться роутером;
- `state_dispenser` — компонент, отвечающий за хранение состояний;
- `error_handler` — компонент, отвечающий за обработку ошибок.

Методы:

- `route` — принимает событие и контекст API и передает его в подходящий `view`;
- `construct` — принимает атрибуты роутера и устанавливает их;
- `add_view` — принимает имя view и сам view и добавляет его в словарь `views`;
- `view` — декоратор, который принимает имя view и сам view и добавляет его в словарь `views`.

## Labeler

См. также [03-code-separation.md](03-code-separation.md). Удобная оболочка над роутерами, с помощью которой создаются хендлеры. Атрибуты бота: `bot.labeler` / `bot.on`.

У Bot-лейблера есть локальные настройки, например:

- `bot.labeler.custom_rules["my_rule"] = MyRule` — регистрация кастомного правила-шортката;
- `chat_labeler.vbml_ignore_case = True` — регистронезависимый `text`;
- `chat_labeler.auto_rules = [...]` — правила, накладываемые на все хендлеры сообщений этого лейблера (для сырых евентов — `raw_event_auto_rules`);
- `labeler.load(other_labeler)` — загрузка хендлеров и мидлварей из другого лейблера.

## User (юзербот)

`User` (aka юзербот) реализован буквально «для галочки». Его использование запрещено правилами ВКонтакте (пункты 6.3.9 и 6.7). Мы не несем никакой ответственности за ваши аккаунты.

Помимо ограничений от ВКонтакте, наличие юзерботов накладывает ограничения на сам фреймворк из-за огромной разницы в `User Long Poll API` и `Bot Long Poll API`. Универсальные типы не поддерживают специфичные функции, а в `Rule` и `Middleware` приходится использовать дженерики.

Если вам нужно использовать юзербота, составляющие импортируются из `vkbottle.user`:

- `User`
- `Blueprint`
- `UserLabeler`
- `Message`
- `run_multibot`
- `views`

Все остальное идентично обычным ботам.

**Внимание:** Blueprint'ы являются устаревшей частью фреймворка и будут удалены в следующих версиях. Новый способ разделения кода — [03-code-separation.md](03-code-separation.md).
