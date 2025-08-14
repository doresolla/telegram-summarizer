# summary.py

from openai import OpenAI
import os
import json
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)
def generate_summary(chat_name, messages):
    # Сформируем текст с именами отправителей
    lines = []
    timestamps = []
    for msg in messages:
        try:
            sender = msg.sender
            sender_name = (
                    getattr(sender, 'username', None) or
                    getattr(sender, 'first_name', None) or
                    "Пользователь"
            )
        except:
            sender_name = "Пользователь"
        text = msg.text or ""
        lines.append(f"{sender_name}: {text}")
        if msg.date:
            timestamps.append(msg.date)

    text_block = "\n".join(lines)

    prompt = f"""
    На основе следующей переписки составь:
    - краткое общее Summary;
    - список участников;
    - список обсуждаемых проблем;
    - принятые решения.

    Переписка:
    {text_block}
    Ответ дай в формате JSON с ключами: summary, participants, problems, decisions.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Ты помощник, который делает краткую сводку переписки."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        content = response.choices[0].message.content
        parsed = json.loads(content)

        # Форматированный результат
        participants = ", ".join(parsed['participants'][:10]) + (" и др." if len(parsed['participants']) > 10 else "")
        problems = "\n".join([f"{i + 1}) {p}" for i, p in enumerate(parsed['problems'])])
        decisions = "\n".join([f"{i + 1}) {d}" for i, d in enumerate(parsed['decisions'])])

        date_from = min(timestamps).strftime("%Y-%m-%d %H:%M") if timestamps else "?"
        date_to = max(timestamps).strftime("%Y-%m-%d %H:%M") if timestamps else "?"

        formatted = f"""
        📌 Чат: {chat_name}
        👥 Основные участники: {participants}
        🕓 Сообщения: c {date_from} по {date_to}

        🧾 Summary:
        {parsed['summary']}

        ❗ Проблемы:
        {problems}

        ✅ Решения:
        {decisions}
        """

        return parsed | {"formatted": formatted}

    except Exception as e:
        print("⚠️ Ошибка генерации сводки:", e)
        return {
            'summary': 'Ошибка генерации',
            'participants': [],
            'problems': [],
            'decisions': [],
            'formatted': 'Сводка не создана.'
        }
