from typing import Optional, List, Dict, Any
import loader
from telegram_bot_calendar import DetailedTelegramCalendar
from amadeus import ResponseError
from states.states import BookingStates
from api import api
from telebot.types import CallbackQuery

bot = loader.bot

LSTEP_RU = {
    'y': 'год',
    'm': 'месяц',
    'd': 'день'
}

@bot.callback_query_handler(state=BookingStates.waiting_for_radius, func=lambda call: call.data.startswith('radius_'))
def process_radius_selection(call: CallbackQuery) -> None:
    """
    Обработчик выбора радиуса поиска отелей.
    Сохраняет выбранный радиус в пользовательских данных,
    выполняет запрос к API отелей с учетом радиуса от отелей до центрального района города,
    выводит первые найденные отели и переводит пользователя к выбору даты заезда.

    Args:
        call (CallbackQuery): Объект callback query с данными выбора радиуса.
    """
    data_part: str = call.data[len('radius_'):]  # часть после 'radius_'

    # Убираем клавиатуру радиуса
    bot.edit_message_reply_markup(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=None
    )

    with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        if data_part == 'any':
            data['radius'] = None
        else:
            try:
                data['radius'] = int(data_part)
            except ValueError:
                data['radius'] = None

        city_name: Optional[str] = data.get('city_name')
        iata_code: Optional[str] = data.get('iata_code')
        radius: Optional[int] = data.get('radius')

        if not iata_code:
            bot.send_message(call.message.chat.id, "Ошибка: IATA код города не найден.")
            return

        params: Dict[str, Any] = {'cityCode': iata_code}
        if radius is not None:
            params['radius'] = radius
            params['radiusUnit'] = 'KM'

        try:
            hotels_response = api.hotellist.hotels.by_city.get(**params)
            hotel_ids: List[Optional[int]] = [hotel.get('hotelId') for hotel in hotels_response.data]

        except ResponseError as e:
            bot.send_message(call.message.chat.id, f"Ошибка при поиске отелей: {e}")
            return

    radius_text: str = "'Любой'" if data_part == 'any' else f"{data['radius']} км"

    bot.answer_callback_query(call.id, f"Выбран радиус: {radius_text}")
    bot.send_message(call.message.chat.id, f"Радиус поиска установлен на {radius_text}.")

    hotel_names: List[str] = [hotel.get('name', 'Название не найдено') for hotel in hotels_response.data[:5]]
    reply: str = "\n".join(hotel_names)

    if city_name:
        city_name_display = city_name.capitalize()
    else:
        city_name_display = "город"

    bot.send_message(
        call.message.chat.id,
        f'Вот первые 5 отелей из списка найденных в {city_name_display} в пределах радиуса в {radius_text} от его центрального района'
    )
    bot.send_message(call.message.chat.id, reply)

    with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        data['choosing'] = 'check_in'
        data['iata_code'] = iata_code
        data['city_name'] = city_name
        data['select_hotels'] = hotels_response.data[:20]
        data['hotel_ids'] = hotel_ids
        data['radius'] = radius

    bot.set_state(call.message.from_user.id, BookingStates.waiting_for_checkin_date, call.message.chat.id)

    calendar, step = DetailedTelegramCalendar().build()
    bot.send_message(
        call.message.chat.id,
        f"Выберите {LSTEP_RU.get(step, step)} даты заезда",
        reply_markup=calendar
    )