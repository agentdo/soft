from pyrogram import Client
from pyrogram import filters
from pyrogram.handlers import MessageHandler
from pyrogram.errors import bad_request_400, forbidden_403, unauthorized_401
import time
import random
import telebot
import asyncio
import datetime
import os
import glob
from simple_term_menu import TerminalMenu
from art import tprint

# Конфигурация
myID = -1002814238790  # Ваш ID
Token = "7556209326:AAEtTTJHXG_e4zZkcimedYnkkL9Bqck-fYw"  # Токен бота
delay = 0.5  # Задержка перед комментарием
comments = ['д', 'ш', 'л', 'ы', 'н', 'п', '.']  # Список комментариев

# Инициализация бота
bot = telebot.TeleBot(Token, parse_mode="Markdown")


# Автоматическое создание базы данных аккаунтов из файлов сессий
def create_accounts_db():
    accounts_db = []
    api_id = 24381750
    api_hash = "459f00f86700b5e09946318581c700f4"

    # Поиск всех файлов сессий в текущей директории
    session_files = glob.glob("*.session")

    for session_file in session_files:
        # Извлекаем имя файла сессии
        session_name = os.path.splitext(session_file)[0]

        accounts_db.append({
            "session": session_name,
            "api_id": api_id,
            "api_hash": api_hash
        })

    return accounts_db


# Создаем базу данных аккаунтов
accounts_db = create_accounts_db()


# Функция для получения имени профиля Telegram
async def get_account_name(client):
    try:
        me = await client.get_me()
        # Формируем имя из first_name и last_name (если есть)
        name = me.first_name or ""
        if me.last_name:
            name += f" {me.last_name}"
        return name.strip() or me.username or "Без имени"
    except Exception:
        return "Неизвестный аккаунт"


# Функция для выбора аккаунтов
def select_accounts():
    os.system('cls' if os.name == 'nt' else 'clear')
    tprint("TG BOT")

    if not accounts_db:
        print("Не найдено файлов сессий (*.session) в текущей директории!")
        print("Поместите файлы сессий в папку с программой и перезапустите скрипт")
        return []

    print("Найдено аккаунтов:", len(accounts_db))
    print("Выберите аккаунты (пробел - выбрать, Enter - подтвердить):")

    # Используем имена файлов для выбора, имена профилей получим позже
    options = [f"[{i + 1}] {acc['session']}" for i, acc in enumerate(accounts_db)]
    terminal_menu = TerminalMenu(
        options,
        multi_select=True,
        show_multi_select_hint=True,
        multi_select_cursor_style=("fg_blue", "bold"),
    )
    selected_indices = terminal_menu.show()

    return [accounts_db[i] for i in selected_indices] if selected_indices else []


# Обработчик сообщений
async def message_handler(client, message):
    await asyncio.sleep(delay)
    com = random.choice(comments)
    current_time = datetime.datetime.now().time()

    # Получаем имя профиля для логов
    account_name = await get_account_name(client)

    try:
        await client.send_message(
            chat_id=message.chat.id,
            text=com,
            reply_to_message_id=message.id
        )
        print(f'[{account_name}] [УСПЕХ] {current_time} || Комментарий в: {message.sender_chat.title}')
        await bot.send_message(
            myID,
            f'<b>[{account_name}] [УСПЕХ]</b> {current_time} || Комментарий в: {message.sender_chat.title}',
            parse_mode='HTML'
        )
    except bad_request_400.UserBannedInChannel:
        error_msg = f'<b>[{account_name}] [ОШИБКА]</b> {current_time} || Аккаунт в спамлоке. Проверьте @spambot'
        await bot.send_message(myID, error_msg, parse_mode='HTML')
        print(error_msg)
    except forbidden_403.UserIsBlocked:
        error_msg = f'<b>[{account_name}] [ОШИБКА]</b> {current_time} || Вы заблокированы в сообществе'
        await bot.send_message(myID, error_msg, parse_mode='HTML')
        print(error_msg)
    except unauthorized_401.SessionRevoked:
        error_msg = f'<b>[{account_name}] [ОШИБКА]</b> {current_time} || Сессия прекращена'
        await bot.send_message(myID, error_msg, parse_mode='HTML')
        print(error_msg)
    except unauthorized_401.UserDeactivatedBan:
        error_msg = f'<b>[{account_name}] [ОШИБКА]</b> {current_time} || Аккаунт забанен'
        await bot.send_message(myID, error_msg, parse_mode='HTML')
        print(error_msg)
    except Exception as e:
        print(f"[{account_name}] Неизвестная ошибка: {str(e)}")


# Запуск клиентов
async def run_clients(accounts):
    clients = []
    account_names = {}

    for account in accounts:
        client = Client(
            name=account["session"],
            api_id=account["api_id"],
            api_hash=account["api_hash"],
        )

        client.add_handler(MessageHandler(message_handler, filters.forwarded))
        clients.append(client)

        # Запускаем клиент и получаем имя профиля
        await client.start()
        account_name = await get_account_name(client)
        account_names[account["session"]] = account_name
        print(f"[{account_name}] Аккаунт успешно запущен")

    print("\nВсе аккаунты успешно запущены!")
    print("Для остановки нажмите Ctrl+C\n")

    # Удерживаем скрипт активным
    while True:
        await asyncio.sleep(3600)


# Основная функция
def main():
    selected_accounts = select_accounts()

    if not selected_accounts:
        print("Не выбрано ни одного аккаунта!")
        return

    print("\nЗапуск аккаунтов...")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(run_clients(selected_accounts))
    except KeyboardInterrupt:
        print("\nПолучен сигнал остановки...")
    except Exception as e:
        print(f"Критическая ошибка: {str(e)}")
    finally:
        # Останавливаем всех клиентов
        print("\nОстановка аккаунтов...")
        tasks = [client.stop() for client in Client.all]
        loop.run_until_complete(asyncio.gather(*tasks, return_exceptions=True))

        current_time = datetime.datetime.now().time()
        print(f"[ОПОВЕЩЕНИЕ] {current_time} || Работа программы завершена")
        loop.close()


if __name__ == '__main__':
    main()