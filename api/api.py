import requests
import os

API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL")

# def get_data(endpoint, params=None):
#     headers = {
#         "X-RapidAPI-Key": API_KEY,
#         "X-RapidAPI-Host": "booking-com15.p.rapidapi.com"
#     }
#     url = f"{BASE_URL}/{endpoint}"
#     response = requests.get(url, headers=headers, params=params)
#     response.raise_for_status()
#     return response.json()

def search_destination(query):
    url = f"{BASE_URL}/api/v1/hotels/searchDestination"
    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "booking-com15.p.rapidapi.com"
    }
    params = {"query": query}
    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    return response.json()