from telebot.types import Message
from config_data.config import DEFAULT_COMMANDS
from loader import bot


@bot.message_handler(commands=['help'], state=None)
@bot.message_handler(commands=["help"], state='*')
def bot_help(message: Message) -> None:
    """
    Обработчик команды /help.
    Отправляет пользователю список доступных команд с их описаниями
    из конфига DEFAULT_COMMANDS.

    Args:
        message (Message): Входящее сообщение от пользователя.
    """
    text = [f"/{command} - {desk}" for command, desk in DEFAULT_COMMANDS]
    bot.reply_to(message, "\n".join(text))