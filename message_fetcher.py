# message_fetcher.py
from datetime import datetime, timezone, timedelta

async def select_chats(client):
    dialogs = []
    print("📋 Доступные чаты и каналы:\n")

    async for dialog in client.iter_dialogs():
        if dialog.is_group or dialog.is_channel:
            dialogs.append(dialog)

    for i, d in enumerate(dialogs):
        t = "Group" if d.is_group else "Channel"
        print(f"{i}. {t}: {d.name}")

    selected = input("\nВведите номера чатов через запятую (например: 0,2): ")
    indices = [int(x.strip()) for x in selected.split(",") if x.strip().isdigit()]
    selected_dialogs = [dialogs[i] for i in indices if 0 <= i < len(dialogs)]

    return selected_dialogs

def ask_mode():
    print("\nВыберите режим выборки сообщений:")
    print("1. Непрочитанные сообщения")
    print("2. Последние N сообщений")
    print("3. Диапазон по дате")
    choice = input("Введите номер (1/2/3): ").strip()

    if choice == '1':
        return 'unread', {}, 100

    elif choice == '2':
        try:
            n = int(input("Сколько последних сообщений загрузить? "))
        except ValueError:
            n = 50
        return 'last_n', {}, n

    elif choice == '3':
        date_format = "%Y-%m-%d %H:%M"
        print("Введите начальную дату (например, 2025-08-01 00:00):")
        date_begin = datetime.strptime(input("> ").strip(), date_format).replace(tzinfo=timezone.utc)
        print("Введите конечную дату (например, 2025-08-07 23:59):")
        date_end = datetime.strptime(input("> ").strip(), date_format).replace(tzinfo=timezone.utc)
        return 'date_range', {'date_begin': date_begin, 'date_end': date_end}, 2000

    else:
        print("Выбран режим по умолчанию: непрочитанные")
        return 'unread', {}, 100

async def collect_digest_windows(client, chat, keyword='дайджест'):
    """
    Возвращает список окон. Каждое окно — dict:
    {
        'start_msg': Message,     # сам дайджест
        'end_date': datetime,     # граница окна (start + 7 дней)
        'messages': [Message,...] # сообщения от дайджеста (включая его) до end_date,
                                  # без последующих дайджестов
    }
    Логика: идём СТАРЫЕ→НОВЫЕ (reverse=True) одним проходом.
    """
    kw = keyword.casefold()
    windows = []
    active = None  # текущее окно или None

    async for m in client.iter_messages(chat):
        text = (m.raw_text or "").casefold()
        t = m.date  # уже UTC-aware

        if active is None:
            # ищем стартовое сообщение с "дайджест"
            if kw in text:
                active = {
                    'start_msg': m,
                    'end_date': t + timedelta(days=7),
                    'messages': [m]
                }
            continue

        # если окно активно:
        # 1) наткнулись на следующий дайджест -> закрываем текущее окно ПЕРЕД ним и стартуем новое
        if kw in text:
            windows.append(active)
            break

        # 2) пока внутри 7-дневного интервала — копим
        if t <= active['end_date']:
            active['messages'].append(m)
            # print(m.text)
        else:
            # вышли за 7 дней — закрываем окно
            windows.append(active)
            active = None

    # если история закончилась, а окно ещё открыто — закрыть
    if active is not None:
        windows.append(active)

    return windows




async def fetch_messages(client, dialog, mode='unread', max_count=100, date_begin=None, date_end=None):
    messages = []

    if mode == 'unread':
        unread_count = getattr(dialog, 'unread_count', 0) or 0
        if unread_count > 0:
            async for msg in client.iter_messages(dialog.id, limit=min(unread_count, max_count)):
                messages.append(msg)

    elif mode == 'last_n':
        async for msg in client.iter_messages(dialog.id, limit=max_count):
            messages.append(msg)

    elif mode == 'date_range' and date_begin and date_end:
        # Нормализация границ
        if date_end < date_begin:
            date_begin, date_end = date_end, date_begin

        async for m in client.iter_messages(dialog.id, offset_date=date_end):
            if m.date < date_begin:
                break
            if date_begin<= m.date <= date_end:
                messages.append(m)

        messages.reverse()

        for msg in messages:
            print(msg.id, msg.date, msg.text)
            if not msg or not msg.date:
                continue

    return messages
