# Клавиатуры, вложения и шаблоны

Источник: https://vkbottle.readthedocs.io/ru/latest/tutorial/keyboards-attachments/ , https://vkbottle.readthedocs.io/ru/latest/tools/keyboard/ , https://vkbottle.readthedocs.io/ru/latest/tools/template/

Подразумевается, что вы уже ознакомились с [документацией вк по клавиатурам](https://dev.vk.ru/api/bots/development/keyboard).

## Клавиатура через Keyboard

```python
from vkbottle import Keyboard, KeyboardButtonColor, Text

keyboard = Keyboard(one_time=True, inline=False)
# О параметрах one_time и inline вы можете прочитать в документации к апи вконтакте
keyboard.add(Text("Кнопка 1"), color=KeyboardButtonColor.POSITIVE)
# Первая строка (ряд) добавляется автоматически
keyboard.row()  # Переходим на следующую строку
keyboard.add(Text("Кнопка 2"))
keyboard.add(Text("Кнопка 3", payload={"command": 3}))
```

Методы `Keyboard`:

- `add(action, color)` — добавляет кнопку к текущему ряду кнопок;
- `row()` — создаёт следующий ряд кнопок, переводит «курсор» на него;
- `get_json()` — преобразует клавиатуру в JSON-объект, который можно отправить в сообщении.

Отправка:

```python
await message.answer(message="Смотри сколько кнопок!!", keyboard=keyboard.get_json())
```

Builder-интерфейс (тот же код целиком):

```python
from vkbottle import Keyboard, KeyboardButtonColor,Text

# ...
keyboard = (
    Keyboard(one_time=True, inline=False)
    .add(Text("Кнопка 1"), color=KeyboardButtonColor.POSITIVE)
    .row()
    .add(Text("Кнопка 2"))
    .add(Text("Кнопка 3", payload={"command": 3}))
).get_json()

await message.answer(
    message="Смотри сколько кнопок!!",
    keyboard=keyboard
)
```

Примечание: для того, чтобы удалить клавиатуру у пользователя, вам нужно отправить `EMPTY_KEYBOARD`.

Создание клавиатуры использует `json.dumps` для преобразования в JSON-объект. Если ваша клавиатура статична, то вы можете избежать этой повторяющейся операции, создав её один раз и используя уже «преобразованную» клавиатуру:

```python
keyboard = ...  # see examples above

@bot.on.message()
async def send_keyboard(message):
    await message.answer("Here is your keyboard!", keyboard=keyboard)
```

Импортируйте `Keyboard`, `KeyboardButtonColor` и нужные вам `action` (например: `Text`, `OpenLink`, `Location`, `VKApps`, `Callback`).

## Вложения

### Если у вас уже есть ссылка на вложение

Если у вас уже есть ссылка на вложение вида `"type{OWNER_ID}_{ITEM_ID}"` (например `"photo-41629685_457239401"`):

```python
attachment = ... # see example above

@bot.on.message
async def send_attachment(message):
    await message.answer("See that attachment!", attachment=attachment)
```

### Если вы загружаете вложения динамически

Для того чтобы отправлять вложения, загруженные во время работы бота, нужны загрузчики (см. [10-tools.md](10-tools.md)):

```python
uploader = AnyUploader(bot.api)  # see uploaders types in "Uploaders documentation" above

@bot.on.message()
async def send_attachment(message):
    attachment = await uploader.upload("path/to/file")
    await message.answer("See that attachment!", attachment=attachment)
```

## Шаблоны (карусель)

На данный момент ВКонтакте поддерживает только один вид шаблона — карусель. Документация: https://vk.ru/dev/bot_docs_templates?f=5.%20Шаблоны%20сообщений

- `TemplateElement` — элемент шаблона. Названия полей соответствуют названиям полей в документации ВКонтакте.
- `template_gen` — создаёт шаблон из предоставленных элементов:

```python
from vkbottle.tools import template_gen, TemplateElement

my_template = template_gen(TemplateElement(...), TemplateElement(...), TemplateElement(...))
```

`my_template` — уже готовый JSON-объект для отправки в сообщении:

```python
my_template = ...  # see example above

@bot.on.message()
async def send_template(message):
    await message.answer("Sending template...", template=my_template)
```

Или так:

```python
from vkbottle import TemplateElement, template_gen

my_template = template_gen(
    TemplateElement(...), # о том как нужно сочетать параметры можно
    TemplateElement(...)  # прочитать в документации Вконтакте выше
)
# my_template - готовый для отправки json
# ...
await message.answer("Держи карусель!", template=my_template)
```
