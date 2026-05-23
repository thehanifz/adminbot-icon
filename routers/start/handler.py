from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

router = Router()
print("✅ /start router dimuat")

# Simpan ID pesan tombol untuk dihapus setelah klik menu
@router.message(F.text == "/start")
async def cmd_start(message: types.Message):
    print(f"📩 /start diterima dari: {message.from_user.full_name}")
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 PPI", callback_data="menu_ppi")],
        [InlineKeyboardButton(text="📄 Surat Tugas", callback_data="menu_surtug")],
        [InlineKeyboardButton(text="📦 BAST KP Tasik", callback_data="menu_bast")],
    ])

    sent = await message.answer("👋 Selamat datang! Silakan pilih menu:", reply_markup=keyboard)
"""
# Handler tombol menu PPI
@router.callback_query(F.data == "menu_ppi")
async def start_menu_ppi(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=None)  # hapus tombol
    await callback.answer()  # tutup loading animasi

# Handler tombol menu Surat Tugas
@router.callback_query(F.data == "menu_surtug")
async def start_menu_surtug(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=None)  # hapus tombol
    await callback.answer()
"""