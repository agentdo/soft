import os
import random
import asyncio
import aiohttp
from pyrogram import Client
from pyrogram.errors import FloodWait, SessionPasswordNeeded
import requests
from io import BytesIO

# Ваши API credentials
API_ID = 24381750
API_HASH = "459f00f86700b5e09946318581c700f4"

# Списки для генерации случайных русских имен
first_names = ["Александр", "Сергей", "Владимир", "Андрей", "Алексей", "Дмитрий", "Михаил", "Иван", "Максим", "Артем"]
last_names = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов", "Попов", "Васильев", "Соколов", "Михайлов", "Новиков"]

async def process_session(session_file):
    """Обработка одной сессии"""
    try:
        # Извлекаем название сессии из имени файла
        session_name = os.path.splitext(session_file)[0]
        
        print(f"Обрабатываем сессию: {session_name}")
        
        # Создаем клиент
        async with Client(session_name, API_ID, API_HASH) as app:
            # Проверяем авторизацию
            try:
                me = await app.get_me()
                print(f"Успешно авторизован как: {me.first_name or 'Неизвестно'}")
            except Exception as e:
                print(f"Ошибка авторизации: {e}")
                return
            
            # Генерируем случайное имя
            random_name = f"{random.choice(first_names)} {random.choice(last_names)}"
            
            # Устанавливаем имя
            try:
                await app.update_profile(first_name=random_name)
                print(f"Установлено имя: {random_name}")
            except Exception as e:
                print(f"Ошибка при установке имени: {e}")
            
            # Получаем случайное изображение для профиля
            try:
                async with aiohttp.ClientSession() as http_session:
                    async with http_session.get("https://thispersondoesnotexist.com/") as response:
                        if response.status == 200:
                            image_data = await response.read()
                            
                            # Устанавливаем аватар
                            await app.set_profile_photo(photo=BytesIO(image_data))
                            print(f"Установлено новое фото профиля")
            except Exception as e:
                print(f"Ошибка при установке фото: {e}")
            
            # Отправляем заявки в каналы
            channels = [
                "https://t.me/+k_Z9AGYLs7g5ZGUy",
                "https://t.me/+6j4YXffTwDw0YWQy"
            ]
            
            for channel in channels:
                try:
                    await app.join_chat(channel)
                    print(f"Успешно присоединились к {channel}")
                    await asyncio.sleep(random.uniform(5, 15))  # Случайная задержка
                except FloodWait as e:
                    print(f"Ожидание {e.value} секунд из-за ограничений Telegram")
                    await asyncio.sleep(e.value)
                except Exception as e:
                    print(f"Ошибка при присоединении к {channel}: {e}")
                    
    except SessionPasswordNeeded:
        print(f"Для сессии {session_file} требуется двухфакторная аутентификация. Пропускаем.")
    except Exception as e:
        print(f"Ошибка при обработке сессии {session_file}: {e}")

async def main():
    """Основная функция"""
    # Находим все файлы сессий
    session_files = [f for f in os.listdir(".") if f.endswith(".session")]
    
    if not session_files:
        print("Не найдено файлов сессий")
        return
    
    print(f"Найдено {len(session_files)} сессий для обработки")
    
    # Обрабатываем сессии последовательно с задержками
    for session_file in session_files:
        await process_session(session_file)
        await asyncio.sleep(random.uniform(10, 30))  # Случайная задержка между аккаунтами

if __name__ == "__main__":
    # Убедитесь, что у вас установлены все зависимости
    # pip install pyrogram tgcrypto aiohttp
    
    # Запускаем асинхронный цикл
    asyncio.run(main())