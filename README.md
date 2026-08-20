# Telegram Summarizer

Консольное Python-приложение для получения сообщений из Telegram-чатов и каналов, генерации структурированной сводки с помощью LLM и сохранения результата в PostgreSQL.

## Возможности

- авторизация в Telegram через Telethon;
- выбор одного или нескольких чатов и каналов;
- получение непрочитанных, последних N сообщений или сообщений за период;
- формирование сводки через OpenAI API или совместимый сервис;
- выделение участников, проблем и принятых решений;
- вывод результата в консоль;
- автоматическое создание таблицы и сохранение сводок в PostgreSQL.

## Как это работает

```mermaid
flowchart LR
    A[Telegram] --> B[Telethon]
    B --> C[Выбор сообщений]
    C --> D[LLM]
    D --> E[Структурированная сводка]
    E --> F[PostgreSQL]
```

Модель должна вернуть JSON:

```json
{
  "summary": "Краткое содержание",
  "participants": ["Участник"],
  "problems": ["Проблема"],
  "decisions": ["Решение"]
}
```

## Технологии

- Python 3.9+;
- Telethon и asyncio;
- OpenAI Python SDK;
- PostgreSQL и psycopg2;
- python-dotenv.

## Структура

```text
main.py             точка входа и управление сценарием
message_fetcher.py  выбор чатов и получение сообщений
summary.py          запрос к LLM и форматирование ответа
database.py         создание таблицы и сохранение сводок
test_summary.py     экспериментальный сценарий дайджеста
requirements.txt    зависимости проекта
```

## Установка

```bash
git clone https://github.com/doresolla/telegram-summarizer.git
cd telegram-summarizer
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

Linux/macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Настройка

Получите `API_ID` и `API_HASH` на `my.telegram.org`, затем создайте `.env`:

```env
API_ID=12345678
API_HASH=your_telegram_api_hash
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
PG_DB=telegram_summaries
PG_USER=postgres
PG_PASSWORD=your_password
PG_HOST=localhost
PG_PORT=5432
```

При использовании официального OpenAI API переменную `OPENAI_BASE_URL` можно удалить. Не публикуйте `.env`, файл Telegram-сессии, API-ключи и пароль базы данных.

Создайте базу данных:

```sql
CREATE DATABASE telegram_summaries;
```

Таблица `summary` создаётся автоматически.

## Запуск

```bash
python main.py
```

При первом запуске Telethon запросит номер телефона, код подтверждения и, если включена двухфакторная защита, пароль Telegram. Далее приложение предложит выбрать чаты и режим выборки сообщений.

## Сохраняемые данные

| Поле | Содержание |
|---|---|
| `chat_id` | идентификатор чата или канала |
| `chat_name` | название источника |
| `date_created` | время создания сводки |
| `summary` | краткое содержание |
| `participants` | участники |
| `problems` | выявленные проблемы |
| `decisions` | принятые решения |
| `formatted` | готовое текстовое представление |

## Ограничения

- приложение работает в интерактивном консольном режиме;
- в коде по умолчанию указана модель `gpt-4`, которая должна быть доступна у выбранного провайдера;
- корректность разбора зависит от возврата валидного JSON;
- сообщения передаются внешнему LLM-провайдеру;
- медиафайлы и вложения не анализируются.

## Лицензия

Проект распространяется по лицензии MIT. См. файл [LICENSE](LICENSE).
