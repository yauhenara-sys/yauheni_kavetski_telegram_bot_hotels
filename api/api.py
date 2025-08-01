from config_data import config
from amadeus import Client, ResponseError


api_key = config.API_KEY
api_secret = config.API_SECRET
token_url = config.TOKEN_URL





amadeus = Client(
        client_id=config.API_KEY,
        client_secret=config.API_SECRET,
        hostname='production'
    )


hotellist = amadeus.reference_data.locations
hotelsearch = amadeus.shopping.hotel_offers_search
hotelrating = amadeus.e_reputation.hotel_sentiments
hotelorder = amadeus.booking.hotel_orders
citylocation = amadeus.reference_data.locations.cities
amadeus = amadeus
