from config_data import config
import telebot
from telebot.storage import StateMemoryStorage
from telebot import custom_filters


state_storage = StateMemoryStorage()
bot = telebot.TeleBot(config.FATHERS_TOKEN, state_storage=state_storage)
bot.add_custom_filter(custom_filters.StateFilter(bot))

bot.set_my_commands([telebot.types.BotCommand(*cmd) for cmd in config.DEFAULT_COMMANDS])

api_key = config.API_KEY
api_secret = config.API_SECRET
token_url = config.TOKEN_URL



