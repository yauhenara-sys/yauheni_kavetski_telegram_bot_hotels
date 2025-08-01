from typing import Dict
from telebot.formatting import escape_markdown


def safe_markdown(text: str) -> str:
    """
    Безопасно экранирует текст для Markdown версии 1, используемой Telegram API.
    Если передан None, возвращает пустую строку.

    Args:
        text (str): Исходный текст.

    Returns:
        str: Экранированный текст безопасный для Markdown.
    """
    if text is None:
        return ''
    return escape_markdown(text)


def sanitize_hotel_info(hotel_info: Dict) -> Dict:
    """
    Экранирует специальные символы в текстовых полях данных по отелю,
    чтобы избежать поломок форматирования в Telegram Markdown.

    Args:
        hotel_info (Dict): Словарь с информацией по отелю.

    Returns:
        Dict: Новый словарь с экранированными строками в указанных полях.
    """
    safe_info = dict(hotel_info)  # создаём копию для сохранения исходных данных

    # Поля, которые нужно экранировать для безопасного отображения
    text_fields = ['name', 'room_description', 'description', 'hotel_name']

    for field in text_fields:
        if field in safe_info and safe_info[field]:
            safe_info[field] = safe_markdown(safe_info[field])

    return safe_info