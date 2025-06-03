from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from config_data import config
import sqlite3
import os
import telebot
from dotenv import load_dotenv




dotenv_path = os.path.join(os.path.dirname(__file__), '.env')

if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)

TOKEN = os.getenv('TOKEN')
DATABASE_URL = os.getenv('DATABASE_URL')

bot = telebot.TeleBot(TOKEN)