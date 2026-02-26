import telebot
from telebot import types
import random
from db import *
import os
from dotenv import load_dotenv


load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')

bot = telebot.TeleBot(BOT_TOKEN)

class Command():
    ADD_WORD = 'Добавить слово ➕'
    DELETE_WORD = 'Удалить слово🔙'
    NEXT = 'Дальше ⏭'


@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    ensure_user_exists(user_id)
    bot.send_message(message.chat.id, "🇬🇧 Привет! Я бот для изучения английского.")
    cards(message)


@bot.message_handler(commands=['cards'])
def cards(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    
    bot.delete_state(user_id, chat_id)
    
    data = get_random_word_and_fake_options(user_id)
    if not data:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(Command.ADD_WORD)
        bot.send_message(message.chat.id, "Нет слов для изучения. Добавьте слово!", reply_markup=markup)
        return

    correct_en, correct_ru, fake_options = data
    options = [correct_en] + fake_options
    random.shuffle(options)
    
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    for word in options:
        markup.add(word)
    markup.add(Command.NEXT, Command.ADD_WORD, Command.DELETE_WORD)
    
    bot.send_message(message.chat.id, f"Выбери перевод слова:\n\n🇷🇺 {correct_ru}", reply_markup=markup)

    # Сохраняем правильный ответ в состоянии пользователя
    bot.set_state(user_id, "waiting_for_answer", message.chat.id)
    with bot.retrieve_data(user_id, message.chat.id) as data:
        data['correct'] = correct_en
        data['russian'] = correct_ru


@bot.message_handler(func=lambda message: message.text == Command.NEXT)
def next_card(message):
    bot.delete_state(message.from_user.id, message.chat.id)
    cards(message)


@bot.message_handler(func=lambda message: message.text == Command.ADD_WORD)
def add_word_start(message):
    msg = bot.send_message(
        message.chat.id,
        "Введите слово в формате: английское русский\nПример: house дом"
    )
    bot.register_next_step_handler(msg, save_new_word)


def save_new_word(message):
    try:
        text = message.text.strip().split()
        if len(text) != 2:
            bot.send_message(message.chat.id, "Ошибка! Нужно два слова через пробел.")
            return
        
        en, ru = text[0].lower(), text[1].lower()
        
        if not en.isalpha() or not ru.isalpha():
            bot.send_message(message.chat.id, "Ошибка! Только буквы можно.")
            return
        
        add_user_word(message.from_user.id, en, ru)
        bot.send_message(message.chat.id, f"✅ Слово добавлено: {en} - {ru}")
        cards(message)
        
    except Exception as e:
        bot.send_message(message.chat.id, "Что-то пошло не так, попробуй еще раз")


@bot.message_handler(func=lambda message: message.text == Command.DELETE_WORD)
def delete_word_start(message):
    msg = bot.send_message(
        message.chat.id,
        "Введите английское слово для удаления:"
    )
    bot.register_next_step_handler(msg, delete_word)


def delete_word(message):
    en = message.text.strip().lower()
    delete_user_word(message.from_user.id, en)
    bot.send_message(message.chat.id, f"✅ Слово '{en}' удалено")
    cards(message)


@bot.message_handler(func=lambda message: True)
def check_answer(message):
    user_id = message.from_user.id
    chat_id = message.chat.id

    if bot.get_state(user_id, chat_id) == "waiting_for_answer":
        with bot.retrieve_data(user_id, chat_id) as data:
            correct = data.get('correct')
            russian = data.get('russian')

        if correct and message.text == correct:
            bot.send_message(chat_id, f"✅ Верно! {russian} - {correct}")
            bot.delete_state(user_id, chat_id)
            cards(message)
        else:
            bot.send_message(chat_id, f"❌ Неправильно! Попробуй еще раз:\n{russian}")
    else:
        bot.send_message(chat_id, "Нажми /cards чтобы начать")


if __name__ == '__main__':
    print("Бот запущен...")
    bot.infinity_polling()






