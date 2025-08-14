import os
import re

import asyncio
from telethon import TelegramClient
from dotenv import load_dotenv
from openai import OpenAI
from typing import List, Dict, Any
from message_fetcher import collect_digest_windows, select_chats

load_dotenv()

api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
session_name = "summary_session"



try:
    from jsonschema import validate  # pip install jsonschema
    HAVE_JSONSCHEMA = True
except Exception:
    HAVE_JSONSCHEMA = False

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

MODEL = "gpt-4o-mini"

def summarize_with_model_text(messages: List[Dict[str, Any]]) -> str:
    lines = []
    for m in messages:
        txt = (m.text or "").replace("\n", " ")
        if len(txt) > 600:
            txt = txt[:600] + "…"
        lines.append(f"- {txt}")
    user_msg = "Сообщения:\n" + "\n".join(lines)
    print(user_msg)
    print("\n\n\n\n")
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "Ты делаешь краткий недельный дайджест в виде обычного текста, с указанием ссылок"},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.2
    )

    return resp.choices[0].message.content.strip()


async def main():
    client = TelegramClient(session_name, api_id, api_hash, system_version='4.16.30-vxCUSTOM')
    await client.start()
    print("\nКлиент Telegram авторизован")

    dialogs = await select_chats(client)
    for dialog in dialogs:
        print(f"\nОбработка: {dialog.name}")
        windows = await collect_digest_windows(client, dialog.id)
        if not windows:
            print("Нет дайджеста")
        else:
            messages =  windows[0]["messages"][1:]
            result = summarize_with_model_text(messages)
            print(result)

    await client.disconnect()
asyncio.run(main())