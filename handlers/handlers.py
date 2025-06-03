from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from api.api import search_destination  # Импортируйте вашу функцию
import loader

bot = loader.bot


@bot.message_handler(commands=['findcity'])
def handle_findcity(message):
    bot.send_message(message.chat.id, "Введите название города для поиска:")

@bot.message_handler(func=lambda m: True, content_types=['text'])
def handle_city_query(message):
    city_name = message.text.strip()
    try:
        data = search_destination(city_name)
        results = data.get('data', [])  # зависит от структуры ответа API
        if not results:
            bot.send_message(message.chat.id, "Город не найден.")
            return

        # Формируем inline-клавиатуру
        markup = InlineKeyboardMarkup()
        for dest in results:
            dest_id = dest.get("dest_id")
            city = dest.get("name")
            country = dest.get("country")
            btn_text = f"{city}, {country}"
            markup.add(InlineKeyboardButton(btn_text, callback_data=f"dest_{dest_id}"))

        bot.send_message(message.chat.id, "Выберите город:", reply_markup=markup)

    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка при поиске: {e}")

@bot.callback_query_handler(func=lambda call: call.data.startswith("dest_"))
def handle_dest_selection(call):
    dest_id = call.data.replace("dest_", "")
    bot.send_message(call.message.chat.id, f"Вы выбрали dest_id: {dest_id}")
    # Здесь можно реализовать дальнейшие действия, например, поиск отелей по dest_id