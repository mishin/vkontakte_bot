# VK AI Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![vkbottle](https://img.shields.io/badge/vkbottle-4.x-0077FF)](https://vkbottle.readthedocs.io/)
[![AI](https://img.shields.io/badge/AI-OpenAI--compatible-412991)](https://platform.openai.com/docs/api-reference)
[![CI](https://github.com/mishin/vkontakte_bot/actions/workflows/ci.yml/badge.svg)](https://github.com/mishin/vkontakte_bot/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Бот для сообщества ВКонтакте на **LongPoll API**: приветствует новых участников беседы, отвечает на сообщения с помощью AI, умеет узнавать **текущую погоду** и хранит историю диалогов в **SQLite**.

## Возможности

- 👋 Приветствие новых участников беседы с упоминанием.
- 💬 AI-ответы в личных сообщениях и беседах (по упоминанию или реплаю).
- 🌤️ Актуальная погода через [Open-Meteo](https://open-meteo.com/) — без API-ключа.
- 🧠 Контекст диалога: история по каждому чату в SQLite.
- 🧹 Команда `/reset` для очистки истории.
- 🔐 Секреты только в `.env`, который не попадает в репозиторий.
- ⚙️ Любой OpenAI-совместимый API (OpenAI, DeepSeek, локальные модели и т.п.).

## Пример диалога

```text
Вы: Привет! Какая сейчас погода в Москве?
Бот: В Москве сейчас небольшой снег, −3.6 °C (ощущается как −6.6 °C), ветер 0.5 м/с.

Вы: А что посоветуешь надеть?
Бот: Лучше одеться тепло: пуховик, шапка и перчатки будут кстати.
```

Бот помнит контекст в рамках диалога, поэтому уточняющие вопросы работают.

## Быстрый старт

### 1. Клонирование и зависимости

```bash
git clone https://github.com/<ваш-аккаунт>/vkontakte_bot.git
cd vkontakte_bot

python -m venv venv
venv/bin/pip install -r requirements.txt
```

> Windows: `venv\Scripts\pip install -r requirements.txt`

### 2. Настройка `.env`

```bash
cp .env.example .env
```

Заполните файл:

```dotenv
VK_TOKEN=токен_сообщества
AI_API_KEY=ключ_ai_провайдера
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini
```

`VK_TOKEN` — ключ доступа сообщества (не пользователя). Получить его можно в настройках сообщества: **Управление → Работа с API → Ключи доступа**.

### 3. Настройка сообщества ВКонтакте

В **Управление → Сообщения**:

- включите **сообщения сообщества**;
- включите **Long Poll API**;
- в событиях Long Poll отметьте:
  - **Входящие сообщения**;
  - **Изменения в составе участников беседы** (для приветствия).

### 4. Запуск

```bash
venv/bin/python bot.py
```

При первом запуске рядом появится файл `bot.db` с историей диалогов.

## Запуск в Docker

В репозитории есть `Dockerfile` и `docker-compose.yml`. Секреты передаются в контейнер через `env_file`, а история хранится в именованном томе `bot-data`.

```bash
cp .env.example .env   # заполните токены
docker compose up -d --build
```

Логи и остановка:

```bash
docker compose logs -f
docker compose down
```

Без compose:

```bash
docker build -t vk-ai-bot .
docker run -d --name vk-ai-bot --env-file .env \
  -e DB_PATH=/data/bot.db -v bot-data:/data vk-ai-bot
```

## Конфигурация

Все переменные читаются из `.env` через `python-dotenv`.

| Переменная | Обязательна | По умолчанию | Описание |
|---|:---:|---|---|
| `VK_TOKEN` | да | — | Ключ доступа сообщества ВКонтакте |
| `AI_API_KEY` | да | — | Ключ AI-провайдера |
| `AI_BASE_URL` | нет | `https://api.openai.com/v1` | Базовый URL OpenAI-совместимого API |
| `AI_MODEL` | нет | `gpt-4o-mini` | Название модели |
| `AI_SYSTEM_PROMPT` | нет | дружелюбный ассистент | Системный промпт бота |
| `DB_PATH` | нет | `bot.db` | Путь к файлу SQLite |
| `AI_MAX_HISTORY` | нет | `20` | Сколько последних сообщений хранить на диалог |
| `WEATHER_DEFAULT_CITY` | нет | — | Город по умолчанию для вопросов о погоде без указания города |
| `WEATHER_TIMEOUT` | нет | `10` | Таймаут запроса к сервису погоды, сек |

## Как это работает

```
ВКонтакте ──LongPoll──▶ vkbottle ──▶ handlers/
                                      ├── greeting.py  (приветствие)
                                      └── chat.py      (AI-ответы, /reset)
                                                │
                                                ▼
                                              ai.py ──▶ OpenAI-совместимый API
                                                │
                                                ├──▶ db.py      (история в SQLite)
                                                └──▶ weather.py (Open-Meteo)
```

### Погода

Обычная языковая модель не знает текущую погоду — у неё нет доступа к живым данным. Поэтому бот использует **function calling**:

1. Пользователь спрашивает: «Какая погода в Москве?».
2. Модель решает вызвать инструмент `get_weather`.
3. `weather.py` получает координаты города и текущую погоду из Open-Meteo.
4. Модель формулирует ответ на основе реальных данных.

Если провайдер не поддерживает инструменты, бот всё равно ответит, но погодные данные могут быть недостоверными. Для корректной работы выбирайте модель с поддержкой function calling.

### История диалогов

История хранится в таблице `messages` (`peer_id`, `role`, `content`, `created_at`). На каждый диалог сохраняются последние `AI_MAX_HISTORY` сообщений. Успешные пары «вопрос — ответ» записываются в БД, ошибки API историю не засоряют.

## Поведение бота

| Ситуация | Действие |
|---|---|
| Новый участник беседы | Приветствие с упоминанием (ботов не приветствует) |
| Личное сообщение | AI отвечает на любой текст |
| Беседа, бот упомянут | AI отвечает, упоминание вырезается из текста |
| Беседа, реплай на сообщение бота | AI отвечает |
| Вопрос о погоде | Вызов `get_weather` и ответ по актуальным данным |
| `/reset` или `/сброс` | Очистка истории диалога (в беседе — только при обращении к боту) |

## Структура проекта

```
.
├── bot.py               # точка входа: LongPoll, bot.run()
├── config.py            # .env, API, глобальный лейблер
├── db.py                # история диалогов в SQLite (aiosqlite)
├── ai.py                # AI-клиент, история, инструмент погоды
├── weather.py           # Open-Meteo (без API-ключа)
├── handlers/
│   ├── __init__.py      # список лейблеров
│   ├── greeting.py      # приветствие новых участников
│   └── chat.py          # AI-ответы и /reset
├── docs/                # рабочие заметки по документации vkbottle
├── .github/workflows/   # CI: ruff + компиляция
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml       # настройки ruff
├── requirements.txt
├── .env.example
├── LICENSE
└── README.md
```

## Разработка

Проверка кода линтером и компиляция:

```bash
venv/bin/pip install ruff
venv/bin/ruff check .
venv/bin/python -m compileall -q bot.py config.py db.py weather.py ai.py handlers
```

Эти же команды выполняются в GitHub Actions при пуше и pull request.

## Безопасность

- `.env`, `venv/`, `__pycache__/`, `*.db` и `.vkbottle/` исключены через `.gitignore`.
- Никогда не коммитьте реальные токены.
- Если токен всё же попал в репозиторий — сразу отзовите его в настройках сообщества и AI-провайдера.

## Возможные проблемы

**`RuntimeError: VK_TOKEN не задан`** — создайте `.env` из `.env.example` и заполните токены.

**Бот не видит сообщения** — проверьте, что в сообществе включены сообщения сообщества, Long Poll API и событие «Входящие сообщения».

**Не работает приветствие** — включите событие «Изменения в составе участников беседы».

**Погода выдумывается** — модель не поддерживает function calling. Смените модель/провайдера или задайте `WEATHER_DEFAULT_CITY`.

**`DeprecationWarning` про LoopWrapper** — используется старый API vkbottle; в этом проекте применён актуальный `bot.run()`.

## Лицензия

Проект распространяется по лицензии [MIT](LICENSE).
