import logging
import random
import json
import requests

from aiogram import Bot, Dispatcher, executor, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from config import TOKEN, WEATHER_API

logging.basicConfig(
    level=logging.INFO,
    filename="bot.log",
    format="%(asctime)s - %(message)s"
)

bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

menu = ReplyKeyboardMarkup(resize_keyboard=True)

menu.add(
    KeyboardButton("/help"),
    KeyboardButton("/about")
)

menu.add(
    KeyboardButton("/random"),
    KeyboardButton("/fact")
)

menu.add(
    KeyboardButton("/rate"),
    KeyboardButton("/game")
)

# Добавим кнопку в меню для удобного тестирования FSM
menu.add(
    KeyboardButton("/checknumber")
)

class NumberState(StatesGroup):
    waiting_number = State()

def save_user(user_id, name):
    data = {}
    try:
        with open("users.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except:
        pass

    data[str(user_id)] = name

    with open("users.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# ---------------- БАЗОВЫЕ КОМАНДЫ ----------------
@dp.message_handler(commands=["start"])
async def start(message: types.Message):
    save_user(message.from_user.id, message.from_user.first_name)
    await message.answer(
        f"Привет, {message.from_user.first_name}!\n"
        "Я Telegram бот-помощник 🤖",
        reply_markup=menu
    )

@dp.message_handler(commands=["help"])
async def help_command(message: types.Message):
    text = """
Доступные команды:

/start - запуск бота
/help - помощь
/about - о боте

/calc 2 + 2
/random
/weather Астана
/rate
/fact

/checknumber - анализ числа
/game - угадай число
"""
    await message.answer(text)

@dp.message_handler(commands=["about"])
async def about(message: types.Message):
    await message.answer(
        "Этот бот создан на Python с использованием aiogram."
    )

# ---------------- ШАГ 8: FSM СОСТОЯНИЯ (ПЕРЕНЕСЕНО НАВЕРХ) ----------------

# 1. Вызываем команду: Бот отправляет вопрос и переходит в режим ожидания
@dp.message_handler(commands=["checknumber"])
async def ask_number(message: types.Message):
    await message.answer("Введите число:")
    await NumberState.waiting_number.set()

# 2. Вы вводите число: Бот обрабатывает именно этот ответ
@dp.message_handler(state=NumberState.waiting_number)
async def process_number(message: types.Message, state: FSMContext):
    try:
        number = int(message.text)
        result = ""

        if number % 2 == 0:
            result += "Четное число\n"
        else:
            result += "Нечетное число\n"

        if number > 0:
            result += "Положительное"
        elif number < 0:
            result += "Отрицательное"
        else:
            result += "Это ноль"

        await message.answer(result)
    except:
        await message.answer("Введите именно число!")

    await state.finish()

# ---------------- ОСТАЛЬНЫЕ КОМАНДЫ ----------------
@dp.message_handler(commands=["calc"])
async def calculator(message: types.Message):
    try:
        expression = message.text.replace("/calc", "").strip()
        result = eval(expression)
        await message.answer(f"Результат: {result}")
    except:
        await message.answer("Пример:\n/calc 2 + 2")

@dp.message_handler(commands=["random"])
async def random_number(message: types.Message):
    number = random.randint(1, 100)
    await message.answer(f"Случайное число: {number}")

@dp.message_handler(commands=["weather"])
async def weather(message: types.Message):
    try:
        city = message.text.replace("/weather", "").strip()
        url = (
            f"https://api.openweathermap.org/data/2.5/weather?"
            f"q={city}&appid={WEATHER_API}&units=metric&lang=ru"
        )
        data = requests.get(url).json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        await message.answer(f"Погода в городе {city}:\n{temp}°C\n{desc}")
    except:
        await message.answer("Ошибка получения погоды.")

@dp.message_handler(commands=["rate"])
async def rates(message: types.Message):
    url = "https://api.exchangerate-api.com/v4/latest/USD"
    data = requests.get(url).json()
    kzt = data["rates"]["KZT"]
    rub = data["rates"]["RUB"]
    await message.answer(
        f"Курс валют:\n"
        f"USD → KZT: {kzt}\n"
        f"USD → RUB: {rub}"
    )

@dp.message_handler(commands=["fact"])
async def fact(message: types.Message):
    facts = [
        "У осьминога 3 сердца.",
        "Молния горячее Солнца.",
        "Кошки спят около 70% жизни.",
        "Самая высокая гора — Эверест."
    ]
    await message.answer(random.choice(facts))

secret_number = random.randint(1, 10)

@dp.message_handler(commands=["game"])
async def game(message: types.Message):
    global secret_number
    guess = random.randint(1, 10)
    if guess == secret_number:
        await message.answer(f"Ты угадал число {secret_number}! 🎉")
    else:
        await message.answer(f"Не угадал 😢\nБыло число {secret_number}")
    secret_number = random.randint(1, 10)

# ---------------- ТЕКСТ И НЕИЗВЕСТНЫЕ КОМАНДЫ (В САМОМ КОНЦЕ!) ----------------
@dp.message_handler(lambda message: message.text.lower() == "привет")
async def hello(message: types.Message):
    await message.answer("Привет! 😊")

@dp.message_handler(lambda message: message.text.startswith("/"))
async def unknown(message: types.Message):
    known = [
        "/start", "/help", "/about", "/calc", "/random",
        "/weather", "/rate", "/fact", "/checknumber", "/game"
    ]
    if message.text.split()[0] not in known:
        await message.answer("Неизвестная команда ❌")

@dp.message_handler()
async def smart_answers(message: types.Message):
    text = message.text.lower()
    if "холодно" in text and "астане" in text:
        await message.answer("Лучше проверить через:\n/weather Астана")
    elif "курс доллара" in text:
        await message.answer("Используй команду /rate")

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)