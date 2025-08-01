from typing import Optional, List, Dict, Any, Union
from amadeus import ResponseError
from api.api import hotelorder
from loader import bot
from states.states import BookingStates
from telebot.types import CallbackQuery
from api import api
from keyboards.inline.keyboard import build_pagination_markup
from database.models import User
from database.history import save_view_history, get_user_history
from telebot import TeleBot


@bot.callback_query_handler(func=lambda call: call.data.startswith("booking_current_"))
def handle_booking_current(call: CallbackQuery) -> None:
    """
    Обработчик колбэков для бронирования отеля из текущего списка найденных отелей.
    Извлекает данные об отелях, датах и количестве гостей из состояния пользователя и запускает процедуру бронирования.

    Args:
        call (CallbackQuery): Объект callback query с идентификатором отеля для бронирования.
    """
    user_id: int = call.from_user.id
    chat_id: int = call.message.chat.id
    hotel_id: str = call.data[len("booking_current_"):]

    with bot.retrieve_data(user_id, chat_id) as data:
        hotels = data.get('selected_hotels_info', [])
        check_in = data.get('check_in')
        check_out = data.get('check_out')
        adult_count = data.get('adult_count')

    book_hotel_from_source(
        bot=bot,
        call=call,
        hotel_id=hotel_id,
        hotels_source=hotels,
        check_in=check_in,
        check_out=check_out,
        adult_count=adult_count
    )


@bot.callback_query_handler(
    func=lambda call: call.data.startswith("booking_current_") or call.data.startswith("booking_history_")
)
def handle_booking_unified(call: CallbackQuery) -> None:
    """
    Универсальный обработчик колбэков, обрабатывающий запросы на бронирование из текущего поиска и из истории.
    В зависимости от префикса в callback data получает соответствующие данные о бронировании,
    проверяет их и вызывает общий механизм бронирования.

    Args:
        call (CallbackQuery): Объект callback query с префиксом бронирования и ID отеля.
    """
    user_id: int = call.from_user.id
    chat_id: int = call.message.chat.id

    data_prefix_current = "booking_current_"
    data_prefix_history = "booking_history_"

    if call.data.startswith(data_prefix_current):
        with bot.retrieve_data(user_id, chat_id) as data:
            hotel_id: str = call.data[len(data_prefix_current):]

            hotels: List[Dict[str, Any]] = data.get('selected_hotels_info', [])
            check_in: Optional[str] = data.get('check_in')
            check_out: Optional[str] = data.get('check_out')
            adult_count: Optional[int] = data.get('adult_count')

        hotel: Optional[Dict[str, Any]] = next((h for h in hotels if h.get('hotel_id') == hotel_id), None)
        if not hotel:
            bot.answer_callback_query(call.id, "Информация об отеле не найдена", show_alert=True)
            return
        hotels_source: List[Dict[str, Any]] = [hotel]

    elif call.data.startswith(data_prefix_history):
        hotel_id: str = call.data[len(data_prefix_history):]

        try:
            user: User = User.get(User.user_id == user_id)
        except User.DoesNotExist:
            bot.answer_callback_query(call.id, "Пользователь не найден в базе", show_alert=True)
            return

        history_items = get_user_history(user)

        hotel_history_entry = next((item for item in history_items if str(item.hotel_id) == hotel_id), None)
        if not hotel_history_entry:
            bot.answer_callback_query(call.id, "Отель в истории не найден", show_alert=True)
            return

        check_in = (
            hotel_history_entry.check_in_date.strftime('%Y-%m-%d')
            if hotel_history_entry.check_in_date else None
        )
        check_out = (
            hotel_history_entry.check_out_date.strftime('%Y-%m-%d')
            if hotel_history_entry.check_out_date else None
        )
        adult_count = hotel_history_entry.adult_count

        if not (check_in and check_out and adult_count):
            bot.answer_callback_query(call.id, "Недостаточно данных для бронирования из истории", show_alert=True)
            return

        hotel_info: Dict[str, Union[str, int, float, None]] = {
            'hotel_id': hotel_history_entry.hotel_id,
            'name': hotel_history_entry.hotel_name or 'Неизвестно',
            'price': f"{hotel_history_entry.price}" + ('' if not hotel_history_entry.currency else ' ' + hotel_history_entry.currency),
            'latitude': hotel_history_entry.latitude,
            'longitude': hotel_history_entry.longitude,
            'adult_count': adult_count,
        }
        hotels_source = [hotel_info]

    else:
        bot.answer_callback_query(call.id, "Неизвестный формат бронирования", show_alert=True)
        return

    if not (check_in and check_out and adult_count):
        bot.answer_callback_query(call.id, "Некорректные данные для бронирования, повторите попытку", show_alert=True)
        return

    book_hotel_from_source(
        bot=bot,
        call=call,
        hotel_id=hotel_id,
        hotels_source=hotels_source,
        check_in=check_in,
        check_out=check_out,
        adult_count=adult_count
    )


def book_hotel_from_source(
    bot: TeleBot,
    call: CallbackQuery,
    hotel_id: str,
    hotels_source: List[Dict[str, Any]],
    check_in: str,
    check_out: str,
    adult_count: int
) -> None:
    """
    Универсальная функция для бронирования отеля.
    Выполняет запрос к Amadeus API на бронирование с детальными параметрами,
    информирует пользователя о результате.

    Args:
        bot (TeleBot): Экземпляр Telegram бота.
        call (CallbackQuery): Объект callback query для ответа пользователю.
        hotel_id (str): Идентификатор отеля.
        hotels_source (List[Dict[str, Any]]): Список отелей (запрашиваемый источник).
        check_in (str): Дата заезда в формате 'YYYY-MM-DD'.
        check_out (str): Дата выезда в формате 'YYYY-MM-DD'.
        adult_count (int): Количество гостей.
    """
    chat_id: int = call.message.chat.id

    hotel: Optional[Dict[str, Any]] = next((h for h in hotels_source if h.get('hotel_id') == hotel_id), None)
    if not hotel:
        bot.answer_callback_query(call.id, "Информация об отеле не найдена", show_alert=True)
        return

    bot.answer_callback_query(call.id, "Обрабатываем запрос на бронирование...")

    try:
        hotel_offers = api.hotelsearch.get(
            hotelIds=hotel_id,
            checkInDate=check_in,
            checkOutDate=check_out,
            adults=adult_count
        )

        if not hotel_offers.data or not hotel_offers.data[0].get('offers'):
            bot.send_message(chat_id, "Не удалось получить актуальные предложения по отелю, попробуйте позже.")
            return

        fresh_offer_id: str = hotel_offers.data[0]['offers'][0]['id']

        # Шаблонные данные для бронирования — заменить на реальные при использовании
        guests = [
            {
                "tid": 1,
                "title": "MR",
                "firstName": "BOB",
                "lastName": "SMITH",
                "phone": "+33679278416",
                "email": "bob.smith@email.com"
            }
        ]

        travel_agent = {
            "contact": {
                "email": "bob.smith@email.com"
            }
        }

        room_associations = [
            {
                "guestReferences": [{"guestReference": "1"}],
                "hotelOfferId": fresh_offer_id
            }
        ]

        payment = {
            "method": "CREDIT_CARD",
            "paymentCard": {
                "paymentCardInfo": {
                    "vendorCode": "VI",
                    "cardNumber": "4151289722471370",
                    "expiryDate": "2026-08",
                    "holderName": "BOB SMITH"
                }
            }
        }

        hotel_booking = hotelorder.post(
            guests=guests,
            travel_agent=travel_agent,
            room_associations=room_associations,
            payment=payment
        )

        booking_data: Dict[str, Any] = hotel_booking.data
        confirmation_number: str = "Не доступен"
        try:
            confirmation_number = booking_data['hotelBookings'][0]['hotelProviderInformation'][0]['confirmationNumber']
        except (KeyError, IndexError):
            pass

        msg: str = (
            f"✅ *Бронирование подтверждено!*\n\n"
            f"- Цена: {hotel.get('price', 'Неизвестно')}\n"
            f"- Отель: {hotel.get('name', 'Неизвестно')}\n"
            f"- Даты: {check_in} - {check_out}\n"
            f"- Количество гостей: {adult_count}\n"
            f"- Номер подтверждения: {confirmation_number}\n\n"
            f"*СПАСИБО*"
        )
        bot.send_message(chat_id, msg, parse_mode='Markdown')
        bot.send_message(chat_id, 'Сохраните данные бронирования')
        bot.send_message(chat_id, 'Можете продолжить работу: нажмите /help')

    except ResponseError as e:
        err_text = getattr(e.response, 'body', str(e))
        status_code = getattr(e.response, 'status_code', None)

        if status_code == 500 or 'UNABLE TO PROCESS' in err_text:
            bot.send_message(chat_id, "Запрос на бронирование не удался. Попробуйте повторить запрос или забронировать позже..")
        elif status_code == 400 and 'CANCELLATION DISCREPANCY' in err_text:
            bot.send_message(chat_id, "Запрос на бронирование не удался. Попробуйте повторить запрос или забронировать позже.")
        elif status_code == 400 and 'NO ROOMS AVAILABLE AT REQUESTED PROPERTY' in err_text:
            bot.send_message(chat_id, "Запрос на бронирование не удался. Свободные номера отсутствуют.")
        else:
            bot.send_message(chat_id, f"Ошибка бронирования: {err_text}")

    except Exception:
        bot.send_message(chat_id, "Запрос не удался. Попробуйте повторить запрос на бронирование.")