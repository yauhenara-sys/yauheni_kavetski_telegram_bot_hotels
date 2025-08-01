from typing import Optional, List, Dict, Any
import concurrent.futures
from telebot.types import CallbackQuery
from loader import bot
from amadeus import ResponseError
from states.states import BookingStates
from api import api
from keyboards.inline.keyboard import sorting_keyboard
from utils.price_func import calculate_distance
from handlers.custom_handlers import hotels


def fetch_hotel_data(
    hotel_id: str,
    adult_count: int,
    check_in: str,
    check_out: str
) -> Optional[Dict[str, Any]]:
    """
    Функция для получения данных по одному отелю (синхронно).
    Предназначена для параллельного запуска в ThreadPoolExecutor.

    Args:
        hotel_id (str): ID отеля.
        adult_count (int): Количество взрослых гостей.
        check_in (str): Дата заезда в формате 'YYYY-MM-DD'.
        check_out (str): Дата выезда в формате 'YYYY-MM-DD'.

    Returns:
        Optional[Dict[str, Any]]: Словарь с данными отеля, либо None при ошибках или отсутствии данных.
    """
    try:
        response_offer = api.hotelsearch.get(
            hotelIds=hotel_id,
            checkInDate=check_in,
            checkOutDate=check_out,
            adults=adult_count
        )

        if not response_offer.data or not response_offer.data[0].get('offers'):
            print(f"{hotel_id}: нет предложений.")
            return None

        offer_data = response_offer.data[0]['offers'][0]
        hotel_info = response_offer.data[0]['hotel']
        hotel_name = hotel_info.get('name', 'Неизвестно')
        total_price = offer_data['price']['total']
        currency = offer_data['price']['currency']
        room_desc = offer_data['room']['description']['text']
        latitude = hotel_info.get('latitude')
        longitude = hotel_info.get('longitude')

        try:
            response_rating = api.hotelrating.get(hotelIds=hotel_id)
            if response_rating.data and len(response_rating.data) > 0:
                overall_rating = response_rating.data[0].get('overallRating')
            else:
                overall_rating = None
        except Exception:
            overall_rating = None

        return {
            'hotel_id': hotel_id,
            'name': hotel_name,
            'room_description': room_desc,
            'price': f"{total_price} {currency}",
            'check_in': check_in,
            'check_out': check_out,
            'rating': overall_rating,
            'latitude': latitude,
            'longitude': longitude,
            'offer_id': offer_data['id'],
            'offer_details': offer_data,
            'adult_count': adult_count
        }

    except ResponseError as e:
        error_body = getattr(e.response, 'body', '')
        if "NO ROOMS AVAILABLE AT REQUESTED PROPERTY" in error_body:
            print(f"{hotel_id}: Нет доступных номеров. Пропускаем.")
        else:
            print(f"{hotel_id}: Ошибка Amadeus: {e}")
            print(error_body)
        return None
    except Exception as e:
        print(f"{hotel_id}: Общая ошибка: {e}")
        return None


@bot.callback_query_handler(func=lambda call: call.data.startswith('adults_'))
def process_adult_count_callback(call: CallbackQuery) -> None:
    """
    Обработчик выбора количества взрослых.
    Запускает поиск отелей на основе сохранённых данных и выбранного количества взрослых.

    Args:
        call (CallbackQuery): Объект callback query с данными выбора.
    """
    try:
        adult_count = int(call.data.split('_')[1])
    except (IndexError, ValueError):
        bot.answer_callback_query(call.id, "Некорректное значение количества взрослых.", show_alert=True)
        return

    chat_id = call.message.chat.id
    user_id = call.from_user.id

    bot.answer_callback_query(call.id, "Начинаем поиск отелей...", show_alert=False)

    # Получаем все нужные данные из состояния один раз
    with bot.retrieve_data(user_id, chat_id) as data:
        hotel_ids: List[str] = data.get('hotel_ids', [])
        check_in: Optional[str] = data.get('check_in')
        check_out: Optional[str] = data.get('check_out')
        city_latitude: Optional[float] = data.get('city_latitude')
        city_longitude: Optional[float] = data.get('city_longitude')
        low_mode: bool = data.get('low_mode', False)
        high_mode: bool = data.get('high_mode', False)

    if not hotel_ids or not check_in or not check_out:
        bot.send_message(chat_id, "Ошибка: недостаточно данных для поиска отелей. Пожалуйста, начните заново.")
        return

    selected_hotels_info: List[Dict[str, Any]] = []

    progress_msg = bot.send_message(chat_id, "Выполняется поиск. Найдено 0 отелей.")
    update_counter = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(fetch_hotel_data, hid, adult_count, check_in, check_out) for hid in hotel_ids]

        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                # Добавляем координаты центра города к данным отеля
                result['city_latitude'] = city_latitude
                result['city_longitude'] = city_longitude
                selected_hotels_info.append(result)

            update_counter += 1
            if update_counter % 5 == 0:
                try:
                    bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=progress_msg.message_id,
                        text=f"Выполняется поиск. Найдено {len(selected_hotels_info)} отелей."
                    )
                except Exception as e:
                    print(f"Ошибка при обновлении сообщения прогресса: {e}")

    # Вычисляем расстояния до отелей, если есть координаты города
    if city_latitude is not None and city_longitude is not None:
        for hotel in selected_hotels_info:
            hotel_lat = hotel.get('latitude')
            hotel_lon = hotel.get('longitude')
            try:
                if hotel_lat is not None and hotel_lon is not None:
                    lat = float(hotel_lat)
                    lon = float(hotel_lon)
                    dist = calculate_distance(lat, lon, city_latitude, city_longitude)
                    hotel['distance_km'] = dist
                else:
                    hotel['distance_km'] = None
            except Exception as e:
                print(f"Ошибка при вычислении дистанции для отеля {hotel.get('hotel_id')}: {e}")
                hotel['distance_km'] = None
    else:
        for hotel in selected_hotels_info:
            hotel['distance_km'] = None

    # Записываем и обновляем все данные один раз
    with bot.retrieve_data(user_id, chat_id) as data:
        data['selected_hotels_info'] = selected_hotels_info
        data['adult_count'] = adult_count

        # Убираем флаги, чтобы не влияли на будущие сессии
        if low_mode:
            data.pop('low_mode', None)
        if high_mode:
            data.pop('high_mode', None)

    # Далее обрабатываем три варианта поиска в зависимости от режима
    if low_mode:
        # Сортировка по цене возрастанию и ограничение по количеству отелей
        def price_to_float(h: Dict[str, Any]) -> float:
            try:
                return float(h['price'].split()[0].replace(',', '.'))
            except (IndexError, ValueError, AttributeError):
                return float('inf')

        sorted_hotels = sorted(selected_hotels_info, key=price_to_float)
        top_low_hotels = sorted_hotels[:10]

        with bot.retrieve_data(user_id, chat_id) as data:
            data['selected_hotels_info'] = top_low_hotels

        bot.set_state(user_id, chat_id, BookingStates.waiting_for_hotels)

        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=progress_msg.message_id,
                text="Вы выбрали быстрый поиск. Вот 10 самых дешёвых отелей:"
            )
        except Exception as e:
            print(f"Ошибка при обновлении сообщения: {e}")

        hotels.send_hotels_list(user_id, chat_id)

    elif high_mode:
        # Сортировка по рейтингу (от высокого к низкому), рейтинги None идут в конец
        def rating_to_float(h: Dict[str, Any]) -> float:
            try:
                return float(h['rating']) if h.get('rating') is not None else -1
            except (KeyError, ValueError, TypeError):
                return -1

        sorted_hotels = sorted(selected_hotels_info, key=rating_to_float, reverse=True)
        top_high_hotels = sorted_hotels[:10]

        with bot.retrieve_data(user_id, chat_id) as data:
            data['selected_hotels_info'] = top_high_hotels

        bot.set_state(user_id, chat_id, BookingStates.waiting_for_hotels)

        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=progress_msg.message_id,
                text="Вы выбрали быстрый поиск. Вот 10 отелей с самым высоким рейтингом:"
            )
        except Exception as e:
            print(f"Ошибка при обновлении сообщения: {e}")

        hotels.send_hotels_list(user_id, chat_id)

    else:
        # Обычный сценарий — предлагаем сортировку
        final_reply = f"Вы собираетесь заказать номер на {adult_count} человека. "
        if selected_hotels_info:
            final_reply += f"Найдено {len(selected_hotels_info)} отелей."
        else:
            final_reply += "К сожалению, по вашим параметрам нет доступных отелей."

        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=progress_msg.message_id,
                text=final_reply
            )
            bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
        except Exception as e:
            print(f"Ошибка при обновлении сообщения: {e}")

        bot.set_state(user_id, chat_id, BookingStates.waiting_for_sorting)
        keyboard = sorting_keyboard()
        bot.send_message(chat_id, 'Отсортировать отели?', reply_markup=keyboard)