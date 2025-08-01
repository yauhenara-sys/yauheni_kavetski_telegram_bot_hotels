import datetime
from peewee import (
    SqliteDatabase, Model, IntegerField, AutoField, ForeignKeyField,
    DateTimeField, TextField, FloatField, CharField, DateField
)
from config_data.config import DB_PATH

# Подключение к базе данных SQLite по пути из конфигурации
db = SqliteDatabase(DB_PATH)


class BaseModel(Model):
    """Базовая модель Peewee, содержащая ссылку на базу данных."""
    class Meta:
        database = db


class User(BaseModel):
    """
    Модель пользователя Telegram.

    Атрибуты:
        user_id (int): Идентификатор пользователя Telegram (primary key).
        username (str): Имя пользователя (логин).
        first_name (str): Имя пользователя.
        last_name (Optional[str]): Фамилия пользователя (может быть None).
    """
    user_id = IntegerField(primary_key=True)
    username = TextField()
    first_name = TextField()
    last_name = TextField(null=True)


class History(BaseModel):
    """
    Модель истории поиска и бронирования отелей.

    Атрибуты:
        id (int): Уникальный автоинкрементный идентификатор записи.
        user (ForeignKeyField): Ссылка на пользователя.
        search_date (datetime): Дата и время поиска/сохранения записи (по умолчанию текущее время).
        booking_link (str): Ссылка для бронирования (если есть).
        description (str): Описание номера/предложения.
        price (float): Цена предложения.
        currency (Optional[str]): Валюта.
        check_in_date (Optional[datetime.date]): Дата заезда.
        check_out_date (Optional[datetime.date]): Дата выезда.
        latitude (float): Широта расположения отеля.
        longitude (float): Долгота расположения отеля.
        radius (int): Радиус поиска, км.
        city_name (Optional[str]): Название города.
        hotel_name (Optional[str]): Название отеля.
        hotel_id (Optional[str]): Идентификатор отеля.
        adult_count (Optional[int]): Количество взрослых гостей.
    """
    id = AutoField()
    user = ForeignKeyField(User, backref='histories')
    search_date = DateTimeField(default=datetime.datetime.now)
    booking_link = TextField()
    description = TextField()
    price = FloatField()
    currency = CharField(null=True)
    check_in_date = DateField(null=True)
    check_out_date = DateField(null=True)
    latitude = FloatField()
    longitude = FloatField()
    radius = IntegerField()
    city_name = CharField(null=True)
    hotel_name = CharField(null=True)
    hotel_id = CharField(null=True)
    adult_count = IntegerField(null=True)


def create_tables() -> None:
    """
    Создаёт таблицы в базе данных, если они ещё не существуют.
    Подключается к базе, создаёт таблицы User и History, затем закрывает соединение.
    """
    db.connect()
    db.create_tables([User, History], safe=True)
    db.close()