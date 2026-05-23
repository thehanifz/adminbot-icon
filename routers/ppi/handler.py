from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile, ForceReply
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from datetime import datetime, timedelta
from .docgen import generate_docx_bytes
from bot.gsheet import append_ppi_to_gsheet
import logging
import tempfile
import os
import asyncio

router = Router()
logger = logging.getLogger(__name__)

class PPIForm(StatesGroup):
    waiting_for_data = State()

# Timeout FSM otomatis (5 menit)
async def fsm_timeout(state: FSMContext, message: Message, delay=300):
    await asyncio.sleep(delay)
    if await state.get_state():
        await message.answer("⏱ Proses PPI dibatalkan karena tidak ada input selama 5 menit.")
        await state.clear()

# Fungsi umum untuk memulai proses PPI
async def start_ppi_flow(message: Message, state: FSMContext):
    await message.answer(
        "Silakan masukkan data untuk PPI dalam format:\n\n"
        "Nama Mitra :\n"
        "Nama PTL :\n"
        "Nomor PA :\n"
        "Pelanggan :\n"
        "Alamat Pelanggan :\n"
        "Contact Person Pelanggan :\n"
        "Layanan :\n"
        "Tujuan POP / JB Petik :\n"
        "Penanggung Jawab Pekerjaan :\n"
        "Tanggal Order PPI (YYYY-MM-DD) :\n"
        "Note :",
        reply_markup=ForceReply()
    )
    await state.set_state(PPIForm.waiting_for_data)
    await state.update_data(
        user_id=message.from_user.id,
        user_name=message.from_user.full_name
    )
    asyncio.create_task(fsm_timeout(state, message))

# Perintah manual: /ppi
@router.message(F.text == "/ppi")
async def ppi_command(message: Message, state: FSMContext):
    await start_ppi_flow(message, state)

# Callback dari tombol menu_ppi
@router.callback_query(F.data == "menu_ppi")
async def ppi_callback(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer()
    await start_ppi_flow(callback.message, state)

# Proses input user
@router.message(PPIForm.waiting_for_data, F.text)
async def process_ppi_data(message: Message, state: FSMContext):
    user_data = await state.get_data()

#    if message.from_user.id != user_data.get("user_id"):
#        await message.answer("⚠️ Hanya pengguna yang memulai proses yang bisa isi data.")
#        return

    logger.info(f"📩 Input PPI diterima dari {message.from_user.full_name}")
    logger.debug(f"📝 Pesan mentah:\n{message.text}")

    # Parsing data dari format blok
    lines = message.text.splitlines()
    data = {
        "nama_mitra": "", "nama_ptl": "", "no_pa": "", "pelanggan": "", "alamat_pelanggan": "",
        "cp_pelanggan": "", "layanan": "", "tujuan_pop": "", "penanggung_jawab": "", "tanggal_order": "", "note": "", "target_bai": ""
    }

    for line in lines:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip() or "-"
        
        if "mitra" in key:
            data["nama_mitra"] = value
        elif "ptl" in key:
            data["nama_ptl"] = value
        elif "nomor pa" in key:
            data["no_pa"] = value
        elif "alamat pelanggan" in key:
            data["alamat_pelanggan"] = value
        elif "pelanggan" == key:
            data["pelanggan"] = value
        elif "contact" in key:
            data["cp_pelanggan"] = value
        elif "layanan" in key:
            data["layanan"] = value
        elif "tujuan" in key:
            data["tujuan_pop"] = value
        elif "penanggung" in key:
            data["penanggung_jawab"] = value
        elif "tanggal" in key:
            data["tanggal_order"] = value
        elif "note" in key:
            data["note"] = value

    logger.debug("📦 Hasil parsing data:")
    for k, v in data.items():
        logger.debug(f"{k}: {v}")

    # Hitung target BAI otomatis
    try:
        tanggal_obj = datetime.strptime(data["tanggal_order"], "%Y-%m-%d")
        data["target_bai"] = (tanggal_obj + timedelta(days=9)).strftime("%Y-%m-%d")
    except Exception as e:
        logger.warning(f"❌ Gagal parsing tanggal_order: {data['tanggal_order']} | {e}")
        data["target_bai"] = "-"

    # Simpan ke Google Sheet
    try:
        append_ppi_to_gsheet(data, user=user_data.get("user_name", "-"))
        logger.info("✅ Data berhasil ditulis ke Google Sheet")
    except Exception as e:
        logger.error(f"❌ Gagal tulis ke Google Sheet: {e}")

    # Generate dan kirim DOCX
    try:
        doc_stream = generate_docx_bytes(data)
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
            tmp.write(doc_stream.read())
            tmp_path = tmp.name

        await message.answer_document(
            document=FSInputFile(tmp_path, filename=f"PPI_PA_{data['no_pa']}.docx")
        )
        os.remove(tmp_path)
        logger.info("✅ Dokumen berhasil dikirim dan file lokal dihapus")
    except Exception as e:
        logger.error(f"❌ Gagal generate atau kirim dokumen: {e}")
        await message.answer("⚠️ Terjadi kesalahan saat membuat dokumen.")

    await state.clear()
