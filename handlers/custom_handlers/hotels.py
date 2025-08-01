from typing import List, Dict, Optional
from loader import bot
from states.states import BookingStates
# from utils.hotels_func import sanitize_hotel_info # раскомментировать при использовании разметки Markdown
from telebot.types import InlineKeyboardMarkup, Message, CallbackQuery
from keyboards.inline.keyboard import build_pagination_markup
from database.history import save_view_history


def format_hotel_info(
    hotel: Dict,
    check_in: str,
    check_out: str
) -> str:
    """
    Форматирование информации об отеле для отправки пользователю.

    Args:
        hotel (Dict): Словарь с информацией об отеле.
        check_in (str): Дата заезда (строка).
        check_out (str): Дата выезда (строка).

    Returns:
        str: Отформатированный текст с данными об отеле.
    """
    # hotel = sanitize_hotel_info(hotel)  # при необходимости раскомментировать

    distance = hotel.get('distance_km')
    distance_text = f"{distance:.2f} км" if distance is not None else "не указано"

    rating = hotel.get('rating')
    rating_text = str(rating) if rating is not None else 'Нет данных'

    text = (
        f"🏨 *{hotel.get('name', 'Неизвестно')}*\n"
        f"🆔 ID отеля: {hotel.get('hotel_id', 'неизвестно')}\n"
        f"📅 Даты: {check_in} - {check_out}\n"
        f"💰 Цена: {hotel.get('price', 'неизвестно')}\n"
        f"📝 Описание: {hotel.get('room_description', '')}\n"
        f"⭐ Рейтинг: {rating_text}\n"
        f"🚶‍♂️ Расстояние от центра города: {distance_text}\n"
        f"📍 Координаты:\n"
        f"           - Широта: {hotel.get('latitude', 'Не указана')}\n"
        f"           - Долгота: {hotel.get('longitude', 'Не указана')}\n"
    )
    return text


def send_hotels_list(user_id: int, chat_id: int) -> None:
    """
    Отправка пользователю списка отелей (первая страница).

    Args:
        user_id (int): ID пользователя.
        chat_id (int): ID чата.
    """
    with bot.retrieve_data(user_id, chat_id) as data:
        hotels: List[Dict] = data.get('selected_hotels_info', [])
        check_in: str = data.get('check_in', '')
        check_out: str = data.get('check_out', '')
        adult_count: Optional[int] = data.get('adult_count')
        city_name: str = data.get('city_name', '')
        radius_raw = data.get('radius', 0)
        try:
            radius = int(radius_raw)
        except (TypeError, ValueError):
            radius = 0

    if not hotels:
        bot.send_message(chat_id, "Отели не найдены.")
        return

    pages = [format_hotel_info(hotel, check_in, check_out) for hotel in hotels]

    markup: InlineKeyboardMarkup = build_pagination_markup(1, len(pages), hotels[0].get('hotel_id'))

    bot.send_message(
        chat_id,
        pages[0],
        # parse_mode='Markdown', # Если хотите работать с разметкой Markdown нужно раскомментировать hotel = sanitize_hotel_info(hotel)
        reply_markup=markup
    )

    # Сохраняем просмотр первого отеля в историю
    save_view_history(user_id, chat_id, hotels[0], city_name, check_in, check_out, adult_count, radius)


@bot.message_handler(state=BookingStates.waiting_for_hotels)
def show_hotels(message: Message) -> None:
    """
    Обработчик сообщений для состояния ожидания показа отелей.
    Предупреждает пользователя использовать кнопки, если вводит текст.

    Args:
        message (Message): Входящее сообщение.
    """
    user_id = message.from_user.id
    chat_id = message.chat.id

    text = message.text
    if text is not None:
        bot.reply_to(
            message,
            "Пожалуйста, используйте интерактивные кнопки для выбора отеля или команды из всплывающего меню ниже слева."
        )
    else:
        send_hotels_list(user_id, chat_id)


@bot.callback_query_handler(func=lambda call: call.data.startswith("hotel#"))
def paginate_hotels(call: CallbackQuery) -> None:
    """
    Обработчик пагинации списка отелей.

    Args:
        call (CallbackQuery): Объект callback query с номером страницы.
    """
    try:
        page = int(call.data.split("#")[1])
    except (IndexError, ValueError):
        bot.answer_callback_query(call.id, "Некорректный номер страницы", show_alert=True)
        return

    user_id = call.from_user.id
    chat_id = call.message.chat.id

    with bot.retrieve_data(user_id, chat_id) as data:
        hotels: List[Dict] = data.get('selected_hotels_info', [])
        check_in: str = data.get('check_in', '')
        check_out: str = data.get('check_out', '')
        adult_count: Optional[int] = data.get('adult_count')
        city_name: str = data.get('city_name', '')
        radius_raw = data.get('radius', 0)
        try:
            radius = int(radius_raw)
        except (TypeError, ValueError):
            radius = 0

    if not hotels or page < 1 or page > len(hotels):
        bot.answer_callback_query(call.id, "Отель не найден", show_alert=True)
        return

    pages = [format_hotel_info(hotel, check_in, check_out) for hotel in hotels]

    markup: InlineKeyboardMarkup = build_pagination_markup(page, len(pages), hotels[page - 1].get('hotel_id'))

    bot.edit_message_text(
        chat_id=chat_id,
        message_id=call.message.message_id,
        text=pages[page - 1],
        # parse_mode='Markdown', # Если хотите работать с разметкой Markdown нужно раскомментировать hotel = sanitize_hotel_info(hotel)
        reply_markup=markup
    )
    bot.answer_callback_query(call.id)

    # Сохраняем просмотр текущего отеля в историю
    save_view_history(user_id, chat_id, hotels[page - 1], city_name, check_in, check_out, adult_count, radius)