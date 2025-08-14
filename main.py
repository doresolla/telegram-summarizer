import asyncio
import os
from datetime import datetime, timedelta
from telethon import TelegramClient
from dotenv import load_dotenv

from message_fetcher import fetch_messages, select_chats, ask_mode, collect_digest_windows
from summary import generate_summary
from database import save_summary, init_db


load_dotenv()

api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
session_name = "summary_session"

max_messages = 100
date_offset_days = 1

def print_preview(messages):
    for msg in messages:
        print(f"- {msg.sender_id}: {msg.text}")

async def main():
    init_db()
    client = TelegramClient(session_name, api_id, api_hash, system_version='4.16.30-vxCUSTOM')
    await client.start()
    print("\n✅ Клиент Telegram авторизован")

    dialogs = await select_chats(client)
    for dialog in dialogs:
        print(f"\n\U0001F4E8 Обработка: {dialog.name}")
        mode, date_kwargs, max_count = ask_mode()
        messages = await fetch_messages(client, dialog, mode=mode, max_count=max_count, **date_kwargs)
        if not messages:
            print("  ⚠️  Нет новых сообщений")
            continue

        print_preview(messages)
        summary = generate_summary(dialog.name, messages)
        print(summary["formatted"])
        save_summary(dialog.id, dialog.name, summary)


    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
