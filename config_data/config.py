import os
from dotenv import load_dotenv, find_dotenv


if not find_dotenv():
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv()


API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")
TOKEN_URL = os.getenv("TOKEN_URL")
FATHERS_TOKEN = os.getenv("FATHERS_TOKEN")
DEFAULT_COMMANDS = (
    ("start", "Запустить бота"),
    ("help", "Вывести справку"),
    ("history", "Посмотреть историю запросов"),
    ("low", "Быстрый поиск самых доступных по цене отелей"),
    ("high", "Быстрый поиск самых высокорейтинговых отелей")
)
DB_PATH = "database/database.db"

DATE_FORMAT = "%d.%m.%Y"