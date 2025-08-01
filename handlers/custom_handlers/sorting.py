from loader import bot
from states.states import BookingStates
from keyboards.inline.keyboard import sorting_keyboard
from handlers.custom_handlers import hotels  # Импорт функции отправки отелей

@bot.callback_query_handler(func=lambda call: call.data.startswith("sorting_"))
def process_sorting_callback(call):
    sort_type = call.data.split("_")[1]  # '1' - рейтинг, '2' - цена, '3' - по расстоянию, '4' - произвольно
    chat_id = call.message.chat.id
    user_id = call.from_user.id

    with bot.retrieve_data(user_id, chat_id) as data:
        hotels_list = data.get('selected_hotels_info', [])
        if not hotels_list:
            bot.answer_callback_query(call.id, "Нет доступных отелей для сортировки")
            return

        if sort_type == "1":  # Сортировка по рейтингу (по убыванию)
            hotels_list.sort(key=lambda h: (h['rating'] is None, -(h['rating'] or 0)))
        elif sort_type == "2":  # Сортировка по цене (по возрастанию)
            def price_to_float(h):
                try:
                    return float(h['price'].split()[0].replace(',', '.'))
                except Exception:
                    return float('inf')
            hotels_list.sort(key=price_to_float)
        elif sort_type == "3":  # Сортировка по расстоянию (по возрастанию)
            hotels_list.sort(key=lambda h: (h.get('distance_km') is None, h.get('distance_km') or float('inf')))
        elif sort_type == "4":  # Произвольный порядок — не меняем список
            pass

        # Сохраняем отсортированный список
        data['selected_hotels_info'] = hotels_list

    # Подтверждаем пользователю, что сортировка выполнена
    bot.answer_callback_query(call.id, "Отели отсортированы")

    # Устанавливаем состояние, чтобы следующий вывод был корректен
    bot.set_state(user_id, BookingStates.waiting_for_hotels, chat_id)

    # Вызываем функцию из hotels.py для немедленного вывода списка отелей
    hotels.send_hotels_list(user_id, chat_id)