import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import WebAppInfo, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.utils.keyboard import ReplyKeyboardBuilder

# --- SOZLAMALAR ---
TOKEN = "8722809648:AAHjahfyEhVbpLAM8T9tzRrVDyJnsZvnkAU"
ADMIN_ID = 8052376816
CHANNELS = ["@micegroup"]
WEB_APP_URL = "https://v0-mice-clicker-game-zeta.vercel.app/"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Foydalanuvchilar ro'yxati
users_list = set()


# --- MENYULAR ---

def get_user_menu():
    """Oddiy foydalanuvchilar uchun pastki menyu"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🐭 O'yinni boshlash", web_app=WebAppInfo(url=WEB_APP_URL))]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_admin_menu():
    """Faqat siz uchun (Admin) pastki menyu"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💰 Coin qo'shish"), KeyboardButton(text="📊 Statistika")],
            [KeyboardButton(text="📢 Xabar yuborish")],
            [KeyboardButton(text="🐭 O'yinga kirish (Admin)", web_app=WebAppInfo(url=WEB_APP_URL))]
        ],
        resize_keyboard=True
    )
    return keyboard


# --- FUNKSIYALAR ---

async def check_sub(user_id):
    for channel in CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
            if member.status in ["left", "kicked"]:
                return False
        except:
            return False
    return True


# --- HANDLERLAR ---

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    user_id = message.from_user.id
    users_list.add(user_id)

    # 1. ADMIN BO'LSA
    if user_id == ADMIN_ID:
        await message.answer(
            "Xush kelibsiz, Admin! Sizning boshqaruv panelingiz tayyor 👇",
            reply_markup=get_admin_menu()
        )
        return

    # 2. ODDIY FOYDALANUVCHI BO'LSA
    is_sub = await check_sub(user_id)
    if is_sub:
        await message.answer(
            f"Salom {message.from_user.first_name}! Mice coin to'plash uchun pastdagi tugmani bosing 👇",
            reply_markup=get_user_menu()
        )
    else:
        # Obuna bo'lmagan bo'lsa
        buttons = [[InlineKeyboardButton(text="Kanalga obuna bo'lish ➕", url=f"https://t.me/{ch[1:]}")] for ch in
                   CHANNELS]
        buttons.append([InlineKeyboardButton(text="Tekshirish ✅", callback_data="check_status")])
        await message.answer(
            "Botdan foydalanish uchun kanalimizga obuna bo'ling:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
        )


# Obuna tekshirish (Inline tugma uchun)
@dp.callback_query(F.data == "check_status")
async def check_callback(callback: types.CallbackQuery):
    if await check_sub(callback.from_user.id):
        await callback.message.delete()
        await callback.message.answer(
            "Rahmat! Obuna tasdiqlandi. O'yinni boshlang 👇",
            reply_markup=get_user_menu()
        )
    else:
        await callback.answer("Hali obuna bo'lmadingiz! ❌", show_alert=True)


# --- ADMIN TUGMALARI MANTIQI ---

@dp.message(F.text == "📊 Statistika")
async def admin_stats(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        total = len(users_list)
        # Faollarni tekshirish (tezkor usul)
        await message.answer(f"📊 **Bot Statistikasi:**\n\n👤 Jami foydalanuvchilar: {total}")


@dp.message(F.text == "💰 Coin qo'shish")
async def admin_add_coin(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer(
            "Coin qo'shish uchun quyidagicha yozing:\n\n`/add_coin ID MIQDOR` \n\nMisol: `/add_coin 1234567 10000`",
            parse_mode="Markdown")


@dp.message(F.text == "📢 Xabar yuborish")
async def admin_broadcast(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer(
            "Hamma foydalanuvchilarga xabar yuborish uchun quyidagicha yozing:\n\n`/send MATN` \n\nMisol: `/send Ertaga yangilanish bo'ladi!`")


# --- ADMIN BUYRUQLARI (TEXT) ---

@dp.message(F.text.startswith("/add_coin"))
async def process_add(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        try:
            parts = message.text.split()
            target_id, amount = int(parts[1]), parts[2]
            await bot.send_message(target_id, f"🎁 **Xushxabar!**\nAdmin hisobingizga {amount} Mice coin qo'shdi! 🐭")
            await message.answer(f"✅ ID: {target_id} ga {amount} coin qo'shildi.")
        except:
            await message.answer("Xato! Format: `/add_coin ID MIQDOR`")


@dp.message(F.text.startswith("/send"))
async def process_send(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        text = message.text.replace("/send", "").strip()
        if not text: return
        count = 0
        for uid in users_list:
            try:
                await bot.send_message(uid, text)
                count += 1
                await asyncio.sleep(0.05)
            except:
                pass
        await message.answer(f"✅ {count} ta foydalanuvchiga yuborildi.")


# --- ASOSIY QISM ---
async def main():
    logging.basicConfig(level=logging.INFO)
    print("Bot ishga tushdi (Admin menyusi bilan)...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())