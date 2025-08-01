from telebot.handler_backends import State, StatesGroup

class BookingStates(StatesGroup):
    waiting_for_city = State()
    waiting_for_radius = State()
    waiting_for_checkin_date = State()
    waiting_for_adults_count = State()
    waiting_for_sorting = State()
    waiting_for_hotels = State()


