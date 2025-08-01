from typing import Optional, List, Dict, Any
from telebot.types import Message, CallbackQuery, InlineKeyboardMarkup
from keyboards.inline.keyboard import create_radius_keyboard, send_city_selection
import loader
from states.states import BookingStates
from utils.city_func import get_city_coordinates, get_hotels_by_city, get_cities_by_name
from amadeus.client.errors import ClientError

bot = loader.bot

@bot.message_handler(func=lambda m: not (m.text and m.text.startswith('/')), state=BookingStates.waiting_for_city)
def process_city_name(message: Message) -> None:
    """
    Обработка ввода названия города пользователем в состоянии ожидания города.
    Выполняет поиск городов, предлагает выбрать, если несколько найдено,
    или сразу показывает отели, если город найден однозначно.

    Args:
        message (Message): Входящее сообщение пользователя.
    """
    user_id: int = message.from_user.id
    chat_id: int = message.chat.id

    city_name: str = message.text.strip()

    cities: List[Dict[str, Any]] = get_cities_by_name(city_name)

    if not cities:
        bot.send_message(chat_id, f"Город '{city_name}' не найден.")
        bot.send_message(chat_id, 'Введите другой город')
        return

    if len(cities) == 1:
        city = cities[0]
        iata_code: Optional[str] = city['iataCode']

        if city.get('geoCode') and city['geoCode'].get('latitude') and city['geoCode'].get('longitude'):
            lat: Optional[float] = city['geoCode']['latitude']
            lon: Optional[float] = city['geoCode']['longitude']
        else:
            lat, lon = get_city_coordinates(city['name'])

        reply: str = get_hotels_by_city(city['name'], iata_code)
        bot.send_message(chat_id, f'Вот первые 5 отелей из списка найденных в городе {city["name"]}')
        bot.send_message(chat_id, reply)

        with bot.retrieve_data(user_id, chat_id) as data:
            data['city_name'] = city['name']
            data['iata_code'] = iata_code
            data['city_latitude'] = lat
            data['city_longitude'] = lon

        bot.set_state(user_id, BookingStates.waiting_for_radius, chat_id)
        keyboard: InlineKeyboardMarkup = create_radius_keyboard()
        bot.send_message(chat_id, 'Выберите радиус поиска отелей от центрального района города:', reply_markup=keyboard)

    else:
        # Несколько городов — вызываем функцию выбора
        with bot.retrieve_data(user_id, chat_id) as data:
            data['found_cities'] = cities

        send_city_selection(chat_id, cities)


@bot.callback_query_handler(func=lambda call: call.data.startswith("select_city_"))
def city_selection_handler(call: CallbackQuery) -> None:
    """
    Обработчик выбора города из списка через нажатие кнопки inline keyboard.
    При ошибке получения отелей (ClientError) исключает проблемный город и предлагает выбор снова.

    Args:
        call (CallbackQuery): Объект callback query с выбранным городом.
    """
    iata_code: str = call.data[len("select_city_"):]
    user_id: int = call.from_user.id
    chat_id: int = call.message.chat.id

    with bot.retrieve_data(user_id, chat_id) as data:
        found_cities: List[Dict[str, Any]] = data.get('found_cities', [])
        selected_city_obj: Optional[Dict[str, Any]] = next(
            (city for city in found_cities if city['iataCode'] == iata_code), None)

        if selected_city_obj:
            city_name_to_save: str = selected_city_obj['name']

            geo_code = selected_city_obj.get('geoCode', {})
            if geo_code.get('latitude') and geo_code.get('longitude'):
                city_lat: Optional[float] = geo_code.get('latitude')
                city_lon: Optional[float] = geo_code.get('longitude')
            else:
                city_lat, city_lon = get_city_coordinates(city_name_to_save)
        else:
            city_name_to_save = "Неизвестный город"
            city_lat, city_lon = None, None

    # Пытаемся получить отели, обрабатываем ClientError
    try:
        reply: str = get_hotels_by_city(city_name_to_save, iata_code)
    except ClientError:
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, f"Извините, бронирование отелей в городе {city_name_to_save} временно недоступно.")

        with bot.retrieve_data(user_id, chat_id) as data:
            # Исключаем проблемный город из списка
            data['found_cities'] = [city for city in found_cities if city['iataCode'] != iata_code]

            if data['found_cities']:
                send_city_selection(chat_id, data['found_cities'])
            else:
                bot.send_message(chat_id,
                                 "К сожалению, других городов с таким названием не найдено. Попробуйте ввести другое название города.")
                bot.set_state(user_id, BookingStates.waiting_for_city, chat_id)
        return

    # Если ошибки нет, продолжаем нормальную логику
    with bot.retrieve_data(user_id, chat_id) as data:
        data['iata_code'] = iata_code
        data['city_name'] = city_name_to_save
        data['city_latitude'] = city_lat
        data['city_longitude'] = city_lon
        data.pop('found_cities', None)

    bot.edit_message_text(
        chat_id=chat_id,
        message_id=call.message.message_id,
        text=f"Выбран город: {city_name_to_save}\nВот первые 5 отелей:"
    )
    bot.send_message(chat_id, reply)

    bot.set_state(user_id, BookingStates.waiting_for_radius, chat_id)
    keyboard: InlineKeyboardMarkup = create_radius_keyboard()
    bot.send_message(chat_id, 'Выберите радиус поиска отелей от центрального района города:', reply_markup=keyboard)