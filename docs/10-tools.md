# Инструменты: загрузчики, форматирование, хранилища, VKScript, HTTP

Источник: https://vkbottle.readthedocs.io/ru/latest/tools/uploaders/ , /formatting/ , /storage/ , /vkscript/ , https://vkbottle.readthedocs.io/ru/latest/low-level/http-client/

## Uploaders (загрузка медиа)

Существует несколько типов аплоадеров: audio, doc, photo, speech, video.

```python
from vkbottle import PhotoMessageUploader
from vkbottle.bot import Bot

bot = Bot("token")
photo_uploader = PhotoMessageUploader(bot.api)

@bot.on.message(text="photo")
async def handler(message):
    photo = await photo_uploader.upload(
        file_source="photo.png",
        peer_id=m.peer_id,
    )
    await message.answer(attachment=photo)

bot.run_forever()
```

### Интерфейс аплоадера

Аплоадер принимает объект `API` при инициализации. Два метода:

- `.upload(...)` — возвращает готовую строку аттачмента;
- `.raw_upload(...)` — возвращает словарь с ответом сервера.

**Внимание:** Не все аплоадеры имеют метод `upload`, для них невозможно вернуть строку аттачмента.

Получить сервер аплоадера можно с помощью метода `.get_server(...)`. Также у аплоадеров есть методы базового класса:

- `.upload_files(url, files)` — загрузка файлов методом POST;
- `.get_bytes_io(data)` — приводит сырые байты в подходящий для ВК вид;
- `.generate_attachment_string(attachment_type, owner_id, item_id, access_key)` — делает строку, которую ВК принимает как медиа для отправки;
- `.read(file_source)` — читает файл, если `file_source` строка, а если байты — возвращает их.

Обычно нужен только метод `upload`.

### Виды аплоадеров

- Для фото:
  - `PhotoMessageUploader` — загрузка в сообщение;
  - `PhotoToAlbumUploader` — загрузка в альбом;
  - `PhotoWallUploader` — загрузка на стену;
  - `PhotoFaviconUploader` — загрузка аватарки;
  - `PhotoChatFaviconUploader` — загрузка аватарки беседы;
  - `PhotoMarketUploader` — загрузка картинки для товара;
- Для документов:
  - `DocWallUploader` — загрузка документов на стену;
  - `DocMessagesUploader` — загрузка документов в сообщение;
  - `VoiceMessageUploader` — загрузка голосовых сообщений;
  - `GraffitiUploader` — загрузка граффити;
- `AudioUploader` — загрузка аудио;
- `VideoUploader` — загрузка видео.

Пример: https://github.com/vkbottle/vkbottle/blob/master/examples/high-level/uploaders_example.py

## Formatting (форматирование текста)

```python
from vkbottle.tools.formatting import Formatter
```

Доступные типы форматирования: **bold** (полужирный), **italic** (курсив), **url** (ссылка), **underline** (подчеркнутый).

Для типов форматирования специально реализованы такие же по названию функции, которые импортируются из модуля `vkbottle.tools.formatting`.

Метод `format`:

```python
Formatter("Hi, {}.").format("Alex")  # Hi, Alex.
Formatter("Hi, {name}.").format(name="Maria")  # Hi, Maria.
```

Специальные идентификаторы (bold, italic, underline):

```python
Formatter("{:bold}, nice formatting!").format("Wow")  # Wow, nice formatting!
Formatter("{framework:italic} has been around for over 5 years!").format(framework="vkbottle")  # vkbottle has been around for over 5 years!
```

Объединение типов через `+`:

```python
Formatter("Very cool {:bold+italic} ^_^").format("bold-italic message")  # Very cool bold-italic message ^_^
```

Метод `format_map` принимает один аргумент типа `Mapping`:

```python
Formatter("My bestie is {bestie:underline}").format_map({"bestie": "telegrinder"})  # My bestie is telegrinder
```

Свойства объекта `Formatter` для получения форматирования в виде `json`:

- `format_data` — словарь `{"version": ..., "items": [...]}`;
- `raw_format_data` — сырой объект `format_data`.

Класс `Format` необходим для представления типа форматирования. Поддерживает оператор `+=`, конкатенацию строк и самих типов-форматов:

```python
from vkbottle.tools.formatting import Format

bold("Hello, ") + italic("World!")  # Hello, World! ('Hello, ' is bold, 'World!' is italic)
"Hello, " + italic("World!")  # Hello, World! ('World!' is italic)
bold("Hello") + ", " + italic("World!")  # Hello, World! ('Hello' is bold, 'World!' is italic)
bold("vkbottle documentation:") + " " + url(italic("click me"), href="vkbottle.readthedocs.io/ru/latest")  # vkbottle documentation: click me ('click me' has an url)
```

`Format` имеет 2 метода: `as_data` и `as_raw_data`.

Пример с `message.answer()`:

```python
await message.answer(Formatter("Hello, {:bold}!").format("World"))
await message.answer(underline(bold("Hello") + ", " + italic("World!")))
```

## Storage (хранилища)

Хранилища нужны чтобы хранить информацию в формате `ключ`: `значение`.

Все хранилища имеют методы: `get(key)`, `set(key, value)`, `delete(key)`, `contains(key)`.

### CtxStorage

Контекстное хранилище удобно тем, что его можно открыть и изменить из любого места в коде, а главное — оно доступно из коробки.

Пример: https://github.com/vkbottle/vkbottle/tree/master/examples/low-level/ctx_storage_example.py

### Создание своего хранилища

Например, на основе `Rabbit MQ`: наследуйтесь от `ABCStorage` и имплементируйте методы `get`, `set`, `delete` и `contains`.

## VKScript Converter

```python
from vkbottle import vkscript

@vkscript
def my_execute(api, user_ids=()):
    message_ids = []
    for user_id in user_ids:
        user = api.users.get(user_ids=user_id)[0]
        message_ids.append(api.messages.send(message=f"{user.first_name}, спасибо что зашел на чай", random_id=0, peer_id=user_id))
    return message_ids

# далее вызывая эту функцию вы можете использовать ее ответ в качестве кода для execute
await api.execute(code=my_execute(user_ids=[10, 11, 12]))
```

## HTTP-Client

По умолчанию библиотека использует `SingleAiohttpClient` для отправки всех запросов (его особенность в том, что он всегда использует одну и ту же сессию).

Методы:

- `request_raw` — делает реквест, для aiohttp возвращает объект `aiohttp.ClientResponse`;
- `request_text` — делает реквест и читает поле `text`, возвращает строку;
- `request_json` — делает реквест и десериализует `json` (выбираются с помощью `choicelib` в порядке: `json`, `ujson`, `hyperjson`, `orjson`), возвращает словарь;
- `request_content` — делает реквест и читает `content`, используется для скачивания медиафайлов в аплоадерах, возвращает байты.

Параметры запроса: `url`, `method` (HTTP метод), `data`, `**kwargs` (параметры запроса).

Параметры при инициализации `AiohttpClient`:

- `session` — объект сессии (если не указан, будет создан новый);
- `json_processing_module` — модуль для десериализации json;
- `optimize` — если True, в конструктор сессии будут переданы параметры `raise_for_status=True` и `skip_auto_headers={"User-Agent"}`;
- `**session_params` — kwargs, передаются в конструктор сессии (можно использовать для `headers` и `cookies`).

Пример:

```python
from vkbottle.http import AiohttpClient

# ...
http_client = AiohttpClient()
await http_client.request_text("https://google.com")
```

Кастомный клиент должен унаследовать `ABCHTTPClient` и имплементировать вышеупомянутые методы.
