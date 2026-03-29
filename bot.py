import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder

TOKEN = "8631725881:AAFW8uvcgs5gWxsnHNv-z_ybj3EN_GeKw1U"

bot = Bot(token=TOKEN)
dp = Dispatcher()

user_custom_data = {}  # для хранения выбора "свое количество"

# --- СТАРТ ---
@dp.message(CommandStart())
async def start(message: Message):
    photo = FSInputFile("Start.jpg")
    kb = InlineKeyboardBuilder()
    kb.button(text="📢 Перейти в канал", callback_data="channel")
    kb.button(text="🛍 Купить подписчиков", callback_data="buy")
    kb.button(text="❓ Помощь", callback_data="help")
    kb.adjust(1)
    await message.answer_photo(
        photo=photo,
        caption=f"""
👾Добро пожаловать в CHEVIP👾

Привет, {message.from_user.first_name}

❤️‍🔥Что тут есть?❤️‍🔥
🚀 покупка подписчиков
🛍 дешёвые цены
🌐 переход в канал

👇Выбери свое👇
""",
        reply_markup=kb.as_markup()
    )

# --- ПОМОЩЬ ---
@dp.callback_query(F.data == "help")
async def help_cmd(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer("""
📖 Как заказать подписчиков:

1️⃣ Выбери платформу  
2️⃣ Выбери услугу  
3️⃣ Выбери количество  
4️⃣ Скопируй текст  
5️⃣ Напиши менеджеру  

👩‍💻 @elbukaevaa
""")

# --- НАЗАД ---
@dp.callback_query(F.data == "back")
async def back(callback: CallbackQuery):
    await callback.answer()
    await start(callback.message)

# --- ПЕРЕЙТИ В КАНАЛ ---
@dp.callback_query(F.data == "channel")
async def channel(callback: CallbackQuery):
    await callback.answer()
    msg = await callback.message.answer("Загрузка 0%")
    for i in range(0, 101, 10):
        await asyncio.sleep(0.05)
        await msg.edit_text(f"Загрузка {i}%")
    kb = InlineKeyboardBuilder()
    kb.button(text="👉 Перейти", url="https://t.me/themeloveee")
    kb.button(text="⬅ Назад", callback_data="back")
    kb.adjust(1)
    await msg.edit_text("Добро пожаловать в канал 👇", reply_markup=kb.as_markup())

# --- ВЫБОР ПЛАТФОРМЫ ---
@dp.callback_query(F.data == "buy")
async def buy(callback: CallbackQuery):
    await callback.answer()
    photo = FSInputFile("plat.jpg")
    kb = InlineKeyboardBuilder()
    kb.button(text="YouTube", callback_data="yt")
    kb.button(text="TikTok", callback_data="tt")
    kb.button(text="Instagram", callback_data="inst")
    kb.button(text="Telegram", callback_data="tg")
    kb.button(text="⬅ Назад", callback_data="back")
    kb.adjust(2, 2, 1)
    await callback.message.answer_photo(photo=photo, caption="👇Выбери платформу👇", reply_markup=kb.as_markup())

# --- ВЫБОР УСЛУГИ ---
def service_kb(platform):
    kb = InlineKeyboardBuilder()
    kb.button(text="Подписчики", callback_data=f"{platform}_sub")
    kb.button(text="Просмотры", callback_data=f"{platform}_view")
    kb.button(text="Лайки", callback_data=f"{platform}_like")
    kb.button(text="⬅ Назад", callback_data="buy")
    kb.adjust(2, 1, 1)
    return kb

@dp.callback_query(F.data.in_(["yt", "tt", "inst", "tg"]))
async def platform(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer("Выбери вариант 👇", reply_markup=service_kb(callback.data).as_markup())

# --- ВЫБОР КОЛИЧЕСТВА ---
def amount_kb(tag):
    kb = InlineKeyboardBuilder()
    for i in ["100", "500", "1000", "2500", "5000"]:
        kb.button(text=i, callback_data=f"{tag}_{i}")
    kb.button(text="Свое", callback_data=f"{tag}_custom")
    kb.button(text="⬅ Назад", callback_data="buy")
    kb.adjust(2, 2, 2)
    return kb

@dp.callback_query(F.data.contains("_sub") | F.data.contains("_view") | F.data.contains("_like"))
async def choose_amount(callback: CallbackQuery):
    await callback.answer()
    tag = callback.data
    photo = FSInputFile("kol.jpg")
    await callback.message.answer_photo(photo=photo, caption="Выберите количество 🤏", reply_markup=amount_kb(tag).as_markup())

# --- ФИКСИРОВАННЫЕ КОЛИЧЕСТВА ---
@dp.callback_query(F.data.split("_")[-1].isdigit())
async def final_fixed(callback: CallbackQuery):
    await callback.answer()
    parts = callback.data.split("_")
    platform = parts[0]
    service = parts[1]
    amount = parts[2]
    text = f"""Вы выбрали:
Платформа: {platform}
Услуга: {service}
Количество: {amount}

Скопируйте этот текст, чтобы отправить менеджеру:
Хочу заказать {amount} {service} на {platform}
"""
    kb = InlineKeyboardBuilder()
    kb.button(text="✍️ Написать менеджеру", url="https://t.me/elbukaevaa")
    kb.adjust(1)
    await callback.message.answer(text, reply_markup=kb.as_markup())

# --- СВОЕ КОЛИЧЕСТВО ---
@dp.callback_query(F.data.endswith("_custom"))
async def custom_amount(callback: CallbackQuery):
    await callback.answer()
    user_custom_data[callback.from_user.id] = callback.data  # сохранили выбор платформы и услуги
    await callback.message.answer("Напиши своё количество:")

@dp.message()
async def custom_text(message: Message):
    user_id = message.from_user.id
    if user_id in user_custom_data:
        tag = user_custom_data.pop(user_id)
        platform, service = tag.split("_")[0], tag.split("_")[1]
        amount = message.text
        text = f"""Вы выбрали:
Платформа: {platform}
Услуга: {service}
Количество: {amount}

Скопируйте этот текст, чтобы отправить менеджеру:
Хочу заказать {amount} {service} на {platform}
"""
        kb = InlineKeyboardBuilder()
        kb.button(text="✍️ Написать менеджеру", url="https://t.me/elbukaevaa")
        kb.adjust(1)
        await message.answer(text, reply_markup=kb.as_markup())

# --- ЗАПУСК ---
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())