from telebot.types import Message
from states.states import BookingStates
import loader

bot = loader.bot

@bot.message_handler(commands=['low'], state=None)
@bot.message_handler(commands=['low'], state='*')
def low_search_start(message: Message) -> None:
    """
    Обработчик команды /low, запускающий режим быстрого поиска самых дешёвых отелей.
    Очищает текущее состояние пользователя, задаёт флаг режима low_mode,
    переводит бота в состояние ожидания ввода города и отправляет инструктивное сообщение.

    Args:
        message (Message): Входящее сообщение от пользователя.
    """
    user_id: int = message.from_user.id
    chat_id: int = message.chat.id

    # Сброс текущего состояния пользователя
    bot.delete_state(user_id, chat_id)

    # Устанавливаем состояние ожидания ввода города
    bot.set_state(user_id, BookingStates.waiting_for_city, chat_id)

    # Сохраняем в данные пользователя флаг запуска режима low_mode
    with bot.retrieve_data(user_id, chat_id) as data:
        data.clear()
        data['low_mode'] = True

    # Отправляем сообщение пользователю
    bot.send_message(chat_id, "Вы запустили быстрый поиск самых дешёвых отелей.\nВведите название города на английском языке:")