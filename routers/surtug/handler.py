from aiogram import Router, F
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup,
    FSInputFile, ForceReply
)
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from datetime import datetime
from .docgen import generate_surtug_docx_bytes, convert_docx_to_pdf
from bot.gsheet import append_surtug_to_gsheet, get_next_surtug_number
import os
import tempfile
import asyncio

router = Router()

# --- FSM STATE ---
class SuratTugasForm(StatesGroup):
    pilih_pemberi = State()
    waiting_for_data = State()

# --- FUNGSI: Baca list template dan tampilkan nama bagus ---
def list_pemberi_tugas():
    template_dir = "templates"
    prefix = "surtug_"
    suffix = ".docx"
    hasil = {}
    for f in os.listdir(template_dir):
        if f.startswith(prefix) and f.endswith(suffix):
            slug = f[len(prefix):-len(suffix)]  # e.g. m_ryan_nur_haq
            display = slug.replace("_", " ").title()
            hasil[slug] = display
    return hasil  # dict: {slug: display name}

# --- TIMEOUT FSM dengan pesan ---
async def fsm_timeout(state: FSMContext, message: Message, delay=300):
    await asyncio.sleep(delay)
    if await state.get_state():
        await message.answer("⏱ Proses surat tugas dibatalkan karena tidak ada input selama 5 menit.")
        await state.clear()

# --- TAMPILKAN PILIHAN PEMBERI ---
async def show_pemberi_tugas_interface(target, state: FSMContext):
    pemberi_dict = list_pemberi_tugas()
    if not pemberi_dict:
        await target.answer("❌ Tidak ada template surat tugas.")
        return

    buttons = [
        InlineKeyboardButton(text=display, callback_data=f"surtug_{slug}")
        for slug, display in pemberi_dict.items()
    ]
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[buttons[i:i+2] for i in range(0, len(buttons), 2)]
    )
    await target.answer("📌 Pilih pemberi tugas:", reply_markup=keyboard)
    await state.set_state(SuratTugasForm.pilih_pemberi)

# --- /surtug atau menu_surtug ---
@router.message(F.text == "/surtug")
async def handle_surtug_start(message: Message, state: FSMContext):
    await show_pemberi_tugas_interface(message, state)

@router.callback_query(F.data == "menu_surtug")
async def handle_menu_surtug(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_reply_markup(reply_markup=None)  # hapus tombol
    await show_pemberi_tugas_interface(callback.message, state)

# --- Callback: pilih pemberi tugas ---
@router.callback_query(SuratTugasForm.pilih_pemberi)
async def handle_pilih_pemberi(callback: CallbackQuery, state: FSMContext):
    slug_pemberi = callback.data.replace("surtug_", "")
    display_name = slug_pemberi.replace("_", " ").title()

    await state.update_data(
        nama_pemberi=slug_pemberi,
        user_id=callback.from_user.id,
        user_name=callback.from_user.full_name
    )

    await callback.message.edit_text(f"📄 Pemberi tugas: {display_name}")
    await callback.message.answer(
        f"👤 {callback.from_user.full_name}, silakan isi data berikut:\n\n"
        "Nama Tim:\nJabatan:\nUraian Tugas:\nTanggal Mulai :\n"
        "Tanggal Akhir :\nLokasi:",
        reply_markup=ForceReply()
    )

    await state.set_state(SuratTugasForm.waiting_for_data)
    asyncio.create_task(fsm_timeout(state, callback.message))

# --- Proses input data ---
@router.message(SuratTugasForm.waiting_for_data, F.text)
async def process_surtug_data(message: Message, state: FSMContext):
    user_data = await state.get_data()
    if message.from_user.id != user_data.get("user_id"):
        await message.answer("⚠️ Hanya pengguna yang memulai proses yang bisa isi data.")
        return

    lines = message.text.splitlines()
    data = {
        "nama_tim": "", "jabatan": "", "uraian_tugas": "",
        "tanggal_mulai": "", "tanggal_akhir": "", "lokasi": ""
    }

    for line in lines:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip() or "-"
        if "tim" in key:
            data["nama_tim"] = value
        elif "jabatan" in key:
            data["jabatan"] = value
        elif "uraian" in key:
            data["uraian_tugas"] = value
        elif "mulai" in key:
            data["tanggal_mulai"] = value
        elif "akhir" in key:
            data["tanggal_akhir"] = value
        elif "lokasi" in key:
            data["lokasi"] = value

    nama_pemberi = user_data.get("nama_pemberi")
    nama_pengisi = user_data.get("user_name", "-")
    nomor_surat = get_next_surtug_number()
    bulan_id = {
        "01": "Januari", "02": "Februari", "03": "Maret", "04": "April",
        "05": "Mei", "06": "Juni", "07": "Juli", "08": "Agustus",
        "09": "September", "10": "Oktober", "11": "November", "12": "Desember"
    }
    today = datetime.now()
    tanggal_surat = f"{today.day} {bulan_id[today.strftime('%m')]} {today.year}"


    context = {
        "nomor_surat": nomor_surat,
        "tanggal_surat": tanggal_surat,
        **data,
        "nama_pemberi": nama_pemberi.replace("_", " ").title()
    }

    try:
        docx_bytes = generate_surtug_docx_bytes(context, template_name=nama_pemberi)
    except FileNotFoundError:
        await message.answer("❌ Template surat tugas tidak ditemukan.")
        await state.clear()
        return

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        tmp.write(docx_bytes)
        tmp.flush()
        tmp_path = tmp.name

    pdf_path = convert_docx_to_pdf(tmp_path)
    lokasi_clean = data["lokasi"].replace(" ", "_")
    pdf_name = f"Surat Tugas {lokasi_clean}.pdf"

    await message.answer_document(
        FSInputFile(pdf_path, filename=pdf_name),
        caption=f"✅ Surat Tugas #{nomor_surat} berhasil dibuat."
    )

    append_surtug_to_gsheet([
        datetime.now().isoformat(),
        nomor_surat,
        data["nama_tim"],
        data["jabatan"],
        data["uraian_tugas"],
        data["tanggal_mulai"],
        data["tanggal_akhir"],
        data["lokasi"],
        context["nama_pemberi"],
        nama_pengisi
    ])

    os.remove(tmp_path)
    os.remove(pdf_path)
    await state.clear()
