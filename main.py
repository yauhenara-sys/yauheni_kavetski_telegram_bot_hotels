import loader
from states.states import BookingStates # noqa: F401
from handlers.default_handlers import start, help, histories, low, high  # noqa: F401
from handlers.custom_handlers import city, radius, dates, price, sorting, hotels, booking  # noqa: F401
from handlers.default_handlers import echo  # noqa: F401
from config_data import config # noqa: F401
from database.models import create_tables


bot = loader.bot


if __name__ == "__main__":
    create_tables()
    print('Таблицы созданы. Бот работает')
    bot.infinity_polling()














