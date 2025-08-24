import os
import asyncio
from pyrogram import Client
from pyrogram.errors import (
    Unauthorized, SessionExpired,
    AuthKeyInvalid, AuthKeyUnregistered,
    SessionRevoked, UserDeactivated
)


async def check_session(session_path: str):
    session_name = os.path.splitext(os.path.basename(session_path))[0]
    invalid_errors = (
        Unauthorized, SessionExpired,
        AuthKeyInvalid, AuthKeyUnregistered,
        SessionRevoked, UserDeactivated
    )

    try:
        async with Client(session_name) as app:
            try:
                me = await app.get_me()
                async for _ in app.get_chat_history("me", limit=1):
                    pass

                print(f"✅ [{session_name}] Активна | {me.first_name} {me.id}")
                return True

            except:
                print(f"❌ [{session_name}] НЕРАБОЧАЯ: {type(e).__name__}")
                os.remove(session_path)
                print(f"🗑️ [{session_name}] Сессия удалена")
                return False

    except Exception as e:
        error_type = type(e).__name__
        print(f"⚠️ [{session_name}] Ошибка проверки: {error_type}")
        os.remove(session_path)
        print(f"🗑️ [{session_name}] Сессия удалена")
        return False


async def main():
    """Основная функция проверки сессий"""
    print("🔥 Pyrogram Session Checker 🔥")
    print("=" * 40)

    session_files = [f for f in os.listdir()
                     if f.endswith('.session') and os.path.isfile(f)]

    if not session_files:
        print("ℹ️ Файлы сессий не найдены")
        return

    print(f"🔍 Найдено сессий: {len(session_files)}")
    print("=" * 40)

    tasks = [check_session(f) for f in session_files]
    results = await asyncio.gather(*tasks)

    active_count = sum(results)
    print("=" * 40)
    print(f"📊 Итоги: {active_count} рабочих / {len(session_files) - active_count} нерабочих")
    print(f"🚀 Успешно: {active_count} | 🗑️ Удалено: {len(session_files) - active_count}")


if __name__ == "__main__":
    asyncio.run(main())