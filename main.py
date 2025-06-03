import loader
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from api import api
from handlers import handlers
from config_data import config

# import sqlite3
# import os
# import telebot
# from dotenv import load_dotenv
#
#
# dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
#
# if os.path.exists(dotenv_path):
#     load_dotenv(dotenv_path)
#
# TOKEN = os.getenv('TOKEN')
# DATABASE_URL = os.getenv('DATABASE_URL')
#

bot = loader.bot

# bot = telebot.TeleBot(TOKEN)

# # Обработчик команд /start и /help
# @bot.message_handler(commands=["start", "help"])
# def send_welcome(message):
#     bot.reply_to(message, "Привет! Я бот. Напиши мне что-нибудь, и попробуем поговорить!")
#
#
# @bot.message_handler(func=lambda message: "привет" in message.text.lower())
# def greet_back(message):
#     # bot.send_message(message.chat.id, 'Новое сообщение!')
#     bot.reply_to(message, "Привет! Fuck off")


# def gen_markup():
#     # Создаём объекты кнопок.
#     button_1 = InlineKeyboardButton(text="Собаки 🦮", callback_data="dog")
#     button_2 = InlineKeyboardButton(text="Кошки 🐈", callback_data="cat")
#
#
#     # Создаём объект клавиатуры, добавляя в него кнопки.
#     keyboard = InlineKeyboardMarkup()
#     keyboard.add(button_1, button_2)
#     return keyboard
#
#
#
# @bot.message_handler(commands=["start"])
# def start_message(message):
#     bot.send_message(
#         message.from_user.id,
#         "Какое животное тебе нравится больше?",
#         reply_markup=gen_markup(),  # Отправляем клавиатуру.
#     )
#
# @bot.callback_query_handler(
#     func=lambda callback_query: (
#         callback_query.data  # Обращаемся к callback_data, указанной при создании кнопки.
#         == "dog"
#     )
# )
# def dog_answer(callback_query):
#     # Удаляем клавиатуру.
#     bot.edit_message_reply_markup(
#         callback_query.from_user.id, callback_query.message.message_id
#     )
#     # Отправляем сообщение пользователю.
#     bot.send_message(
#         callback_query.from_user.id,
#         "Я тоже люблю собак, они так мило машут хвостиком!",
#     )
#
# @bot.callback_query_handler(
#     func=lambda callback_query: (
#         callback_query.data  # Обращаемся к callback_data, указанной при создании кнопки.
#         == "cat"
#     )
# )
# def cat_answer(callback_query):
#     # Удаляем клавиатуру.
#     bot.edit_message_reply_markup(
#         callback_query.from_user.id, callback_query.message.message_id
#     )
#     # Отправляем сообщение пользователю.
#     bot.send_message(
#         callback_query.from_user.id,
#         "Я тоже люблю кошек, они так умилительно мурлыкают!",
#     )
if __name__ == "__main__":
    bot.infinity_polling()