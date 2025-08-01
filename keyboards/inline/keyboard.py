from typing import List, Dict, Any
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from loader import bot


def create_radius_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт inline-клавиатуру для выбора радиуса поиска отелей.
    Кнопки: 5 км, 10 км, 20 км, Любой.

    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопками выбора радиуса от отеля до центрального района города.
    """
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton(text="5 км", callback_data="radius_5"),
        InlineKeyboardButton(text="10 км", callback_data="radius_10"),
        InlineKeyboardButton(text="20 км", callback_data="radius_20"),
        InlineKeyboardButton(text="Любой", callback_data="radius_any"),
    ]
    keyboard.add(*buttons)
    return keyboard


def create_adults_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт inline-клавиатуру для выбора количества гостей.
    Кнопки: 1, 2, 3.

    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопками выбора количества гостей.
    """
    keyboard = InlineKeyboardMarkup(row_width=3)
    buttons = [
        InlineKeyboardButton(text="1", callback_data="adults_1"),
        InlineKeyboardButton(text="2", callback_data="adults_2"),
        InlineKeyboardButton(text="3", callback_data="adults_3"),
    ]
    keyboard.add(*buttons)
    return keyboard


def build_pagination_markup(current_page: int, total_pages: int, hotel_id: str) -> InlineKeyboardMarkup:
    """
    Создаёт inline-клавиатуру для пагинации списка отелей:
    кнопки <назад>, текущая страница (не кликабельна), кнопка вперед,
    а также кнопку бронирования для текущего отеля.

    Args:
        current_page (int): Текущая страница.
        total_pages (int): Всего страниц.
        hotel_id (str): ID текущего отеля для callback data кнопки бронирования.

    Returns:
        InlineKeyboardMarkup: Клавиатура пагинации с кнопкой бронирования.
    """
    markup = InlineKeyboardMarkup()
    buttons = []

    if current_page > 1:
        buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"hotel#{current_page - 1}"))

    # Текущая страница не кликабельна
    buttons.append(InlineKeyboardButton(text=f"{current_page} / {total_pages}", callback_data="ignore"))

    if current_page < total_pages:
        buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"hotel#{current_page + 1}"))

    markup.row(*buttons)

    # Кнопка бронирования отеля
    markup.row(
        InlineKeyboardButton(
            text="Забронировать",
            callback_data=f"booking_current_{hotel_id}"
        )
    )


    return markup


def sorting_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт inline-клавиатуру с вариантами сортировки списка отелей.

    Кнопки:
        - По рейтингу
        - По цене
        - Ближайший к центру города
        - Произвольно

    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопками сортировки.
    """
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton(text="По рейтингу", callback_data="sorting_1"),
        InlineKeyboardButton(text="По цене", callback_data="sorting_2"),
        InlineKeyboardButton(text="Ближайший к центру города", callback_data="sorting_3"),
        InlineKeyboardButton(text="Произвольно", callback_data="sorting_4"),
    ]
    keyboard.add(*buttons)
    return keyboard


def build_booking_button_history(hotel_id: str) -> InlineKeyboardMarkup:
    """
    Формирует inline-клавиатуру с кнопкой бронирования отеля из истории.

    Args:
        hotel_id (str): ID отеля из истории.

    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопкой бронирования.
    """
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(
            text="Забронировать",
            callback_data=f"booking_history_{hotel_id}"
        )
    )
    return markup


def send_city_selection(chat_id: int, cities: List[Dict[str, Any]]) -> None:
    """
    Формирует и отправляет inline-клавиатуру с выбором города,
    если найдено несколько городов с одинаковым названием.

    Args:
        chat_id (int): ID чата, куда отправить сообщение.
        cities (List[Dict[str, Any]]): Список словарей с информацией о городах,
            каждый словарь должен содержать 'name', 'country', 'iataCode'.
    """
    markup = InlineKeyboardMarkup()
    for city in cities:
        btn = InlineKeyboardButton(
            text=f"{city['name']}, {city['country']}",
            callback_data=f"select_city_{city['iataCode']}"
        )
        markup.add(btn)

    bot.send_message(chat_id, "Найдено несколько городов с таким названием. Выберите нужный:", reply_markup=markup)