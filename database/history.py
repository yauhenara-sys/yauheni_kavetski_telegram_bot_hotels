import datetime
from typing import Optional, List, Union, Dict, Any
from .models import History, User


def save_history(
    user_obj: User,
    booking_link: str,
    description: str,
    price: float,
    currency: str,
    check_in_date: Optional[datetime.date],
    check_out_date: Optional[datetime.date],
    latitude: float,
    longitude: float,
    radius: int,
    city_name: Optional[str] = None,
    hotel_name: Optional[str] = None,
    hotel_id: Optional[Union[int, str]] = None,
    adult_count: Optional[int] = None
) -> None:
    """
    Сохраняет запись истории поиска/бронирования в базу данных.

    Args:
        user_obj (User): Объект пользователя из базы.
        booking_link (str): Ссылка для бронирования (может быть пустой).
        description (str): Описание номера или предложения.
        price (float): Цена предложения.
        currency (str): Валюта цены.
        check_in_date (Optional[datetime.date]): Дата заезда.
        check_out_date (Optional[datetime.date]): Дата выезда.
        latitude (float): Широта отеля.
        longitude (float): Долгота отеля.
        radius (int): Радиус поиска (в километрах).
        city_name (Optional[str], optional): Название города. Defaults to None.
        hotel_name (Optional[str], optional): Название отеля. Defaults to None.
        hotel_id (Optional[Union[int, str]], optional): Идентификатор отеля. Defaults to None.
        adult_count (Optional[int], optional): Количество взрослых гостей. Defaults to None.

    Returns:
        None
    """
    History.create(
        user=user_obj,
        booking_link=booking_link,
        description=description,
        price=price,
        currency=currency,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        latitude=latitude,
        longitude=longitude,
        radius=radius,
        city_name=city_name,
        hotel_name=hotel_name,
        hotel_id=hotel_id,
        adult_count=adult_count,
        search_date=datetime.datetime.now()
    )


def get_user_history(user_obj: User, limit: int = 10) -> List[History]:
    """
    Получить последние записи истории пользователя из базы.

    Args:
        user_obj (User): Объект пользователя.
        limit (int, optional): Максимальное число возвращаемых записей. По умолчанию 10.

    Returns:
        List[History]: Список записей истории, отсортированных по дате поиска (новые первыми).
    """
    query = (
        History
        .select()
        .where(History.user == user_obj)
        .order_by(History.search_date.desc())
        .limit(limit)
    )
    return list(query)


def save_view_history(
    user_id: int,
    chat_id: int,
    hotel: Dict[str, Any],
    city_name: Optional[str],
    check_in_val: Union[str, datetime.date],
    check_out_val: Union[str, datetime.date],
    adult_count: Optional[int],
    radius: Optional[int] = 0
) -> None:
    """
    Сохраняет информацию о просмотренном отеле в историю пользователя.

    Args:
        user_id (int): Идентификатор пользователя Telegram.
        chat_id (int): Идентификатор чата Telegram.
        hotel (Dict[str, Any]): Словарь с данными отеля. Должен содержать ключи:
            'price', 'room_description', 'latitude', 'longitude', 'name', 'hotel_id', 'adult_count' (опционально).
        city_name (Optional[str]): Название города.
        check_in_val (Union[str, datetime.date]): Дата заезда (строка 'YYYY-MM-DD' или datetime.date).
        check_out_val (Union[str, datetime.date]): Дата выезда (строка 'YYYY-MM-DD' или datetime.date).
        adult_count (Optional[int]): Количество взрослых гостей.
        radius (Optional[int], optional): Радиус поиска в километрах. Defaults to 0.

    Returns:
        None
    """
    try:
        user = User.get(User.user_id == user_id)
    except User.DoesNotExist:
        user = User.create(
            user_id=user_id,
            username='',
            first_name='',
            last_name=''
        )

    booking_link = ''  # При просмотре ссылки бронирования ещё нет
    description = hotel.get('room_description', '')

    price_str = hotel.get('price', '0')
    currency = ''
    try:
        parts = price_str.strip().split()
        price = float(parts[0].replace(',', '.'))
        if len(parts) > 1:
            currency = parts[1]
    except Exception:
        price = 0.0

    latitude = hotel.get('latitude', 0.0) or 0.0
    longitude = hotel.get('longitude', 0.0) or 0.0

    def parse_date(val: Union[str, datetime.date]) -> Optional[datetime.date]:
        if isinstance(val, datetime.date):
            return val
        elif isinstance(val, str):
            try:
                return datetime.datetime.strptime(val, '%Y-%m-%d').date()
            except Exception:
                return None
        else:
            return None

    check_in_date = parse_date(check_in_val)
    check_out_date = parse_date(check_out_val)

    try:
        radius_to_save = int(radius)
    except (TypeError, ValueError):
        radius_to_save = 0

    save_history(
        user_obj=user,
        booking_link=booking_link,
        description=description,
        price=price,
        currency=currency,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        latitude=latitude,
        longitude=longitude,
        radius=radius_to_save,
        city_name=city_name,
        hotel_name=hotel.get('name', ''),
        hotel_id=hotel.get('hotel_id'),
        adult_count=hotel.get('adult_count')
    )