import threading
from typing import Optional
from telebot.types import Message
from states.states import BookingStates
import loader
from database.models import User
from peewee import IntegrityError


bot = loader.bot


@bot.message_handler(commands=['start'], state='*')
@bot.message_handler(commands=['start'], state=None)
@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'привет')
def start_handler(message: Message) -> None:
    """
    Обработчик команды /start и приветственного сообщения для нового и существующего пользователя.
    При первом вызове создаёт запись пользователя в базе,
    приветствует его и отправляет серию сообщений с задержкой.
    Для повторных вызовов выводит соответствующее сообщение и подсказки.

    Args:
        message (telebot.types.Message): входящее сообщение от пользователя.
    """
    user_id: int = message.from_user.id
    chat_id: int = message.chat.id

    # Сначала очищаем состояние пользователя при старте
    bot.delete_state(user_id, chat_id)
    _state: Optional[str] = bot.get_state(user_id, chat_id)

    username: Optional[str] = message.from_user.username
    first_name: str = message.from_user.first_name or ''
    last_name: str = message.from_user.last_name or ''

    try:
        # Пытаемся создать нового пользователя
        User.create(
            user_id=user_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
        )

        # Функции для отправки сообщений с задержкой
        def send_second(cid: int) -> None:
            bot.send_message(cid, "Я буду вашим помощником в выборе и бронировании отелей.")

        def send_third(cid: int) -> None:
            bot.send_message(cid, "Можете воспользоваться командой /start для запуска или /help для помощи в изучении команд.")

        def send_fourth(cid: int) -> None:
            bot.send_message(cid, "Также список всех команд приведен во всплывающем Меню ниже слева.")

        def send_fifth(cid: int) -> None:
            bot.send_message(cid, "Введите название города на английском языке, чтобы получить список отелей.")

        bot.reply_to(message, "Добро пожаловать! Я Телеграм-бот.")

        threading.Timer(1.5, send_second, args=(chat_id,)).start()
        threading.Timer(2.5, send_third, args=(chat_id,)).start()
        threading.Timer(3.5, send_fourth, args=(chat_id,)).start()
        threading.Timer(5.5, send_fifth, args=(chat_id,)).start()

    except IntegrityError:
        # Пользователь уже есть в базе — приветствие повторного визита

        def send_second(cid: int) -> None:
            bot.send_message(cid, "Напоминаю, что вы можете воспользоваться командами /start, /help, /history, /low, /high или всплывающим Меню.")

        def send_third(cid: int) -> None:
            bot.send_message(cid, "Введите название города на английском языке, чтобы получить список отелей.")

        bot.reply_to(message, f"Рад вас снова видеть, {first_name}!")

        threading.Timer(0.5, send_second, args=(chat_id,)).start()
        threading.Timer(1.5, send_third, args=(chat_id,)).start()

    # Устанавливаем новое состояние - ожидание ввода города пользователем
    bot.set_state(user_id, BookingStates.waiting_for_city, chat_id)