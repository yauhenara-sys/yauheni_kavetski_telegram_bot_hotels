from typing import Optional
from telebot.types import Message
from states.states import BookingStates
import loader

bot = loader.bot

@bot.message_handler(commands=['high'], state='*')
@bot.message_handler(commands=['high'], state=None)
def high_search_start(message: Message) -> None:
    """
    Обработчик команды /high, запускающий режим поиска отелей с самым высоким рейтингом.
    Очищает текущее состояние пользователя, задаёт флаг режима high_mode и переводит бота в состояние ожидания ввода города.

    Args:
        message (Message): Входящее сообщение от пользователя.
    """
    user_id: int = message.from_user.id
    chat_id: int = message.chat.id

    # Сброс текущего состояния пользователя
    bot.delete_state(user_id, chat_id)

    # Устанавливаем состояние ожидания ввода города
    bot.set_state(user_id, BookingStates.waiting_for_city, chat_id)

    # Сохраняем в данные пользователя флаг запуска режима high_mode
    with bot.retrieve_data(user_id, chat_id) as data:
        data.clear()
        data['high_mode'] = True

    # Отправляем сообщение с инструкцией пользователю
    bot.send_message(chat_id, "Вы запустили быстрый поиск отелей с самым высоким рейтингом.\nВведите название города на английском языке:")