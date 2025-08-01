from typing import Optional
import datetime
from telegram_bot_calendar import DetailedTelegramCalendar
from telebot.types import Message, CallbackQuery
from keyboards.inline.keyboard import create_adults_keyboard
from states.states import BookingStates
from loader import bot


LSTEP_RU = {
    'y': 'год',
    'm': 'месяц',
    'd': 'день'
}


@bot.message_handler(state=BookingStates.waiting_for_checkin_date)
def show_checkin_calendar(message: Message) -> None:
    """
    Обработчик выбора даты заезда.
    Отправляет пользователю календарь с выбором даты минимум с текущей даты.
    """
    today: datetime.date = datetime.date.today()
    calendar, step = DetailedTelegramCalendar(min_date=today, locale='ru').build()
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        data['choosing'] = 'check_in'
    bot.send_message(
        message.chat.id,
        f"Выберите {LSTEP_RU.get(step, step)} даты заезда",
        reply_markup=calendar
    )


@bot.callback_query_handler(func=DetailedTelegramCalendar.func())
def process_calendar_selection(call: CallbackQuery) -> None:
    """
    Обработка выбора даты в календаре (заезд или выезд).
    В зависимости от выбора обновляет состояние и предлагает следующий шаг.
    """
    bot.answer_callback_query(call.id)

    with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        choosing: Optional[str] = data.get('choosing')
        if choosing is None:
            return

        if choosing == 'check_in':
            min_date: Optional[datetime.date] = datetime.date.today()
        elif choosing == 'check_out':
            min_date_raw = data.get('check_in')
            if isinstance(min_date_raw, str):
                min_date = datetime.datetime.strptime(min_date_raw, '%Y-%m-%d').date()
            else:
                min_date = min_date_raw
            min_date = min_date + datetime.timedelta(days=1) if min_date else None
        else:
            min_date = None

    calendar = DetailedTelegramCalendar(min_date=min_date, locale='ru')
    result, key, step = calendar.process(call.data)

    if not result and key:
        try:
            bot.edit_message_text(
                f"Выберите {LSTEP_RU.get(step, step)} даты заезда" if choosing == 'check_in' else f"Выберите {LSTEP_RU.get(step, step)} даты выезда",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=key
            )
        except Exception:
            # При ошибке обновления — отправляем отдельным сообщением
            bot.send_message(
                call.message.chat.id,
                f"Выберите {LSTEP_RU.get(step, step)} дату",
                reply_markup=key
            )
        return

    if result:
        with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
            if choosing == 'check_in':
                data['check_in'] = result
                data.pop('check_out', None)
                data['choosing'] = 'check_out'

                calendar_checkout, step_checkout = DetailedTelegramCalendar(min_date=result, locale='ru').build()
                try:
                    bot.edit_message_text(
                        f"Выберите {LSTEP_RU.get(step_checkout, step_checkout)} даты выезда",
                        call.message.chat.id,
                        call.message.message_id,
                        reply_markup=calendar_checkout
                    )
                except Exception:
                    bot.send_message(
                        call.message.chat.id,
                        f"Выберите {LSTEP_RU.get(step_checkout, step_checkout)} даты выезда",
                        reply_markup=calendar_checkout
                    )
            elif choosing == 'check_out':
                data['check_out'] = result
                data['choosing'] = None

                check_in_str = data['check_in'].strftime('%d.%m.%Y') if hasattr(data['check_in'], 'strftime') else str(data['check_in'])
                check_out_str = data['check_out'].strftime('%d.%m.%Y') if hasattr(data['check_out'], 'strftime') else str(data['check_out'])

                try:
                    bot.edit_message_text(
                        f"Вы выбрали даты:\nЗаезд: {check_in_str}\nВыезд: {check_out_str}",
                        call.message.chat.id,
                        call.message.message_id,
                        reply_markup=None
                    )
                except Exception:
                    bot.send_message(
                        call.message.chat.id,
                        f"Вы выбрали даты:\nЗаезд: {check_in_str}\nВыезд: {check_out_str}"
                    )

                # Переход к следующему шагу — выбор количества гостей
                bot.set_state(call.message.from_user.id, BookingStates.waiting_for_adults_count, call.message.chat.id)
                keyboard = create_adults_keyboard()
                bot.send_message(call.message.chat.id, 'На какое количество человек вы бронируете номер?', reply_markup=keyboard)