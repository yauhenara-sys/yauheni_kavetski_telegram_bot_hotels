from telebot.types import Message
import loader

bot = loader.bot


@bot.message_handler(func=lambda message: (
    message.text is not None
    and not message.text.startswith('/')
))

def bot_echo(message: Message) -> None:
    """
    Обработчик текстовых сообщений, которые не являются командами.
    Отвечает сообщением, что запрос не понятен, и предлагает воспользоваться кнопками или меню.

    Args:
        message (Message): Входящее сообщение от пользователя.
    """
    bot.reply_to(
        message,
        f"Извините, я не понимаю ваш запрос '{message.text}'.\n\n"
        f"Для выбора дальнейших действий воспользуйтесь:\n"
        f"1) Одной из предлагаемых интерактивных кнопок.\n"
        f"2) Кнопкой всплывающего меню ниже слева - выберите любую из команд."
    )