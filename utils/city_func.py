from typing import Optional, List, Dict, Any, Tuple, Union
import loader
from amadeus import ResponseError
from api import api

bot = loader.bot

def get_city_coordinates(city_name: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Получить координаты центра города (latitude, longitude) через Amadeus API.
    Использует reference_data.locations.cities.get с keyword=city_name.
    Используется в обработчике city.py

    Args:
        city_name (str): Название города для поиска.

    Returns:
        Tuple[Optional[float], Optional[float]]: Координаты (широта, долгота) или (None, None), если не найдено или произошла ошибка.
    """
    try:
        response = api.citylocation.get(keyword=city_name, max=5)
        cities = response.data
        if not cities:
            return None, None
        city_info = cities[0]
        geo_code = city_info.get('geoCode', {})
        lat = geo_code.get('latitude')
        lon = geo_code.get('longitude')
        return lat, lon
    except ResponseError as e:
        # Здесь можно заменить print на логирование, если нужно
        print(f"Ошибка получения координат города '{city_name}': {e}")
        return None, None


def get_hotel_data(city_name: str, iata_code: Optional[str]) -> Union[str, Any]:
    """
    Получить данные отелей по коду города IATA через Amadeus API.
    Используется в функции get_hotels_by_city

    Args:
        city_name (str): Название города.
        iata_code (Optional[str]): IATA код города.

    Returns:
        Union[str, Any]: Ответ API с данными отелей или строка с сообщением об ошибке.
    """
    if not iata_code:
        return f"Город '{city_name}' не найден."
    response = api.hotellist.hotels.by_city.get(cityCode=iata_code)
    return response


def get_hotels_by_city(city_name: str, iata_code: Optional[str]) -> str:
    """
    Получить список отелей по названию города и коду IATA,
    вернуть строку с первыми 5 именами отелей или сообщение об ошибке.
    Используется в обработчике city.py

    Args:
        city_name (str): Название города.
        iata_code (Optional[str]): IATA код города.

    Returns:
        str: Форматированный список отелей или сообщение ошибки.
    """
    hotel_data = get_hotel_data(city_name, iata_code)

    if isinstance(hotel_data, str):
        return hotel_data
    try:
        hotel_names = [hotel.get('name', 'Название не найдено') for hotel in hotel_data.data[:5]]
        if not hotel_names:
            return "Отели не найдены."
        return "\n".join(hotel_names)
    except ResponseError as e:
        return f"Ошибка при поиске отелей: {e}"


def get_cities_by_name(city_name: str) -> List[Dict[str, Any]]:
    """
    Получение списка городов по названию с их странами, кодами IATA и geoCode,
    через Amadeus API hotellist с параметром subType='CITY'.
    Используется в обработчике city.py

    Args:
        city_name (str): Название города для поиска.

    Returns:
        List[Dict[str, Any]]: Список городов в формате словарей с ключами:
            'name', 'country', 'iataCode', 'geoCode'.
            Пустой список при ошибке или если города не найдены.
    """
    try:
        response = api.hotellist.get(keyword=city_name, subType='CITY')
        if response.data:
            cities = []
            for city in response.data:
                cities.append({
                    'name': city.get('name'),
                    'country': city.get('address', {}).get('countryName', 'Неизвестно'),
                    'iataCode': city.get('iataCode'),
                    'geoCode': city.get('geoCode', {})
                })
            return cities
        else:
            return []
    except ResponseError:
        return []