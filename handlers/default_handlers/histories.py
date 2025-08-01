from typing import List
from telebot.types import Message
from states.states import BookingStates
import loader
from peewee import IntegrityError
from database.models import User
from database.history import get_user_history
from keyboards.inline.keyboard import build_booking_button_history
bot = loader.bot


@bot.message_handler(commands=['history'], state=None)
@bot.message_handler(commands=['history'], state='*')
def show_history(message: Message) -> None:
    """
    Обработчик команды /history.
    Показывает пользователю историю его предыдущих запросов (если они есть).
    Регистрирует нового пользователя в базе, если такой отсутствует,
    и приветствует его.

    Args:
        message (Message): Входящее сообщение от пользователя.
    """
    user_id: int = message.from_user.id
    chat_id: int = message.chat.id

    username: str = message.from_user.username or ''
    first_name: str = message.from_user.first_name or ''
    last_name: str = message.from_user.last_name or ''

    # Очищаем состояние пользователя при входе в историю
    bot.delete_state(user_id, chat_id)

    # Попытка создать нового пользователя, если его нет
    new_user_created = False
    try:
        User.create(
            user_id=user_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
        )
        new_user_created = True
    except IntegrityError:
        # Пользователь уже существует, продолжаем
        pass

    if new_user_created:
        bot.reply_to(
            message,
            f"Добро пожаловать, {first_name}!\n"
            "Вы успешно зарегистрированы. Нажмите команду /help, чтобы ознакомиться с возможностями."
        )
        return

    # Получаем пользователя из базы
    try:
        user: User = User.get(User.user_id == user_id)
    except User.DoesNotExist:
        bot.send_message(chat_id, "История пока пустая или пользователь не зарегистрирован.")
        return

    # Получаем историю пользователя
    history_items: List = get_user_history(user)

    if not history_items:
        bot.send_message(chat_id, "История ваших запросов пока пуста.")
        return

    # Сортировка по дате поиска по возрастанию
    history_items_sorted = sorted(history_items, key=lambda x: x.search_date)

    bot.send_message(chat_id, f"Рад вас снова видеть, {first_name}! Вот ваша история за последние запросы:")

    for item in history_items_sorted:
        check_in_display = item.check_in_date.strftime('%Y-%m-%d') if item.check_in_date else 'не указана'
        check_out_display = item.check_out_date.strftime('%Y-%m-%d') if item.check_out_date else 'не указана'
        price_display = f"{item.price} {item.currency}" if item.currency else str(item.price)
        radius_display = f"{item.radius} км" if item.radius and item.radius > 0 else 'не указан'

        text = (
            f"📅 Дата поиска: {item.search_date.strftime('%Y-%m-%d %H:%M')}\n"
            f"🏨 Отель: {item.hotel_name if item.hotel_name else 'неизвестно'}\n"
            f"🏙️ Город: {item.city_name if item.city_name else 'неизвестно'}\n"
            f"🗓️ Даты заезда/выезда: {check_in_display} - {check_out_display}\n"
            f"💰 Цена: {price_display}\n"
            f"📝 Описание: {item.description}\n"
            f"📍 Координаты: {item.latitude}, {item.longitude}\n"
            f"🧭 Радиус поиска: {radius_display}\n"
        )

        if item.hotel_id:
            markup = build_booking_button_history(item.hotel_id)
            bot.send_message(chat_id, text, reply_markup=markup)
        else:
            bot.send_message(chat_id, text)