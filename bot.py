import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL")
BOT_USERNAME = os.getenv("BOT_USERNAME", "LuxDropOfficialBot")

async def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing. Put it in .env; never share it.")
    if not WEBAPP_URL or not WEBAPP_URL.startswith("https://"):
        raise RuntimeError("WEBAPP_URL must be a public HTTPS URL.")
    bot = Bot(TOKEN)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✨ Открыть LUX DROP", web_app=WebAppInfo(url=WEBAPP_URL))
        ]])
        await message.answer(
            "Добро пожаловать в LUX DROP!\n"
            "Коллекции, мини-игры и ежедневные виртуальные награды.\n"
            "Все очки и предметы в прототипе виртуальные и не имеют денежной стоимости.",
            reply_markup=keyboard
        )

    print(f"Bot @{BOT_USERNAME} is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
