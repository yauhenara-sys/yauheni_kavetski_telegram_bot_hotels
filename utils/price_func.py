import math
from typing import Union


def calculate_distance(
    lat1: Union[float, int],
    lon1: Union[float, int],
    lat2: Union[float, int],
    lon2: Union[float, int]
) -> float:
    """
    Вычисляет расстояние между двумя географическими точками в километрах
    с использованием формулы haversine. Используется в обработчике price.py

    Args:
        lat1 (float | int): Широта первой точки в градусах.
        lon1 (float | int): Долгота первой точки в градусах.
        lat2 (float | int): Широта второй точки в градусах.
        lon2 (float | int): Долгота второй точки в градусах.

    Returns:
        float: Расстояние между двумя точками в километрах.
    """
    R = 6371  # радиус Земли в километрах

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2)

    c = 2 * math.asin(math.sqrt(a))

    distance = R * c
    return distance