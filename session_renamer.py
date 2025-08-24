import os
import re
import asyncio
from pyrogram import Client
from pyrogram.errors import BadRequest, Unauthorized
from transliterate import translit


def sanitize_name(name: str) -> str:
    clean = re.sub(r'[^\w\s]', '', name, flags=re.UNICODE)
    transliterated = translit(clean, 'ru', reversed=True)
    normalized = re.sub(r'\s+', '_', transliterated).lower().strip('_')
    return normalized


async def process_session(file_path: str):
    session_name = os.path.splitext(os.path.basename(file_path))[0]

    try:
        async with Client(session_name) as app:
            me = await app.get_me()
            account_name = f"{me.first_name or ''} {me.last_name or ''}".strip()
            if not account_name or not sanitize_name(account_name):
                base_name = f"user_{me.id}"
                print(f"ℹ️ [{session_name}] Используем ID: {me.id}")
            else:
                base_name = sanitize_name(account_name)

            new_name = f"{base_name}.session"
            new_path = os.path.join(os.path.dirname(file_path), new_name)
            if file_path == new_path:
                print(f"✅ [{session_name}] Имя уже корректно")
                return
            if os.path.exists(new_path):
                new_name = f"{base_name}_{me.id}.session"
                new_path = os.path.join(os.path.dirname(file_path), new_name)
                if os.path.exists(new_path):
                    print(f"⚠️ [{session_name}] Конфликт имен: {new_name}")
                    return
            os.rename(file_path, new_path)
            print(f"✅ [{session_name}] Переименован в: {new_name}")

    except (BadRequest, Unauthorized) as e:
        print(f"❌ [{session_name}] Ошибка авторизации: {e}")
    except Exception as e:
        print(f"❌ [{session_name}] Критическая ошибка: {e}")


async def main():
    session_files = [f for f in os.listdir()
                     if f.endswith('.session') and os.path.isfile(f)]

    if not session_files:
        print("ℹ️ .session файлы не найдены")
        return

    print(f"🔍 Найдено {len(session_files)} .session файлов")
    tasks = [process_session(f) for f in session_files]
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())