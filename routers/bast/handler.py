from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile, ForceReply
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from datetime import datetime
from .gsheet import get_gsheet_data
from .docgen import generate_bast_pdf
import logging
import os
import re
import tempfile
import asyncio

router = Router()
logger = logging.getLogger(__name__)

class BASTForm(StatesGroup):
    waiting_for_info = State()
    waiting_for_sn = State()

PROMPT = (
    "📄 Silakan isi data berikut (copy lalu isi atau ketik manual):\n\n"
    "Nama Perusahaan :\n"
    "Yang Menyerahkan :\n"
    "Yang Menerima :\n"
    "Tanggal :"
)

@router.message(F.text == "/bast")
async def cmd_bast(message: Message, state: FSMContext):
    await state.set_state(BASTForm.waiting_for_info)
    await state.update_data(_user_id=message.from_user.id)

    await message.answer(
        PROMPT,
        reply_markup=ForceReply(input_field_placeholder="Isi sesuai format di atas...")
    )

    async def timeout():
        await asyncio.sleep(300)
        current_state = await state.get_state()
        if current_state == BASTForm.waiting_for_info.state:
            await message.answer("⌛ Waktu habis. Proses BAST dibatalkan otomatis.")
            await state.clear()

    asyncio.create_task(timeout())

@router.callback_query(F.data == "menu_bast")
async def callback_bast(call: CallbackQuery, state: FSMContext):
    await call.message.delete()
    await cmd_bast(call.message, state)

@router.message(BASTForm.waiting_for_info)
async def input_info(message: Message, state: FSMContext):
    user_data = await state.get_data()
    if message.from_user.id != user_data.get("_user_id"):
        await message.reply("❌ Hanya pengguna yang memulai proses yang dapat mengisi data.")
        return

    text = message.text.strip()
    data = {}

    patterns = {
        "nama_perusahaan": r"(?i)^nama perusahaan\s*:\s*(.+)",
        "yang_menyerahkan": r"(?i)^yang menyerahkan\s*:\s*(.+)",
        "yang_menerima": r"(?i)^yang menerima\s*:\s*(.+)",
        "tanggal": r"(?i)^tanggal\s*:\s*(.+)"
    }

    for line in text.splitlines():
        line = line.strip()
        for key, pattern in patterns.items():
            match = re.match(pattern, line)
            if match and key not in data:
                data[key] = match.group(1).strip()

    missing = [k for k in patterns if k not in data]
    if missing:
        await message.reply("❌ Format tidak lengkap. Mohon isi semua data:\n- " + "\n- ".join(missing))
        return

    info = {
        "nama_perusahaan": data["nama_perusahaan"],
        "nama_proyek": "-",
        "pihak_1": data["yang_menyerahkan"],
        "pihak_2": data["yang_menerima"],
        "lokasi": "-",
        "tanggal": data["tanggal"]
    }

    await state.update_data(info=info)
    await state.set_state(BASTForm.waiting_for_sn)

    await message.answer(
        "📦 Sekarang kirimkan SN perangkat (1 SN per baris).",
        reply_markup=ForceReply(input_field_placeholder="SN1\nSN2\nSN3")
    )

    async def timeout():
        await asyncio.sleep(300)
        current_state = await state.get_state()
        if current_state == BASTForm.waiting_for_sn.state:
            await message.answer("⌛ Waktu habis. Proses BAST dibatalkan otomatis.")
            await state.clear()

    asyncio.create_task(timeout())

@router.message(BASTForm.waiting_for_sn)
async def input_sn(message: Message, state: FSMContext):
    user_data = await state.get_data()
    if message.from_user.id != user_data.get("_user_id"):
        await message.reply("❌ Hanya pengguna yang memulai proses yang dapat mengisi data.")
        return

    try:
        sn_list = [line.strip() for line in message.text.strip().split("\n") if line.strip()]
        if not sn_list:
            await message.answer("❌ Tidak ada SN yang dikirim.")
            return

        raw_data = get_gsheet_data()
        sn_data_map = {}
        for row in raw_data:
            sn = row.get("sn") or row.get("SN")
            kode_material = row.get("kode_material") or row.get("kode") or row.get("Kode Material")
            nama_barang = row.get("nama_barang") or row.get("nama") or row.get("Nama Barang")
            if sn and kode_material and nama_barang:
                sn_data_map[sn] = {
                    "kode_material": kode_material,
                    "nama_barang": nama_barang
                }

        matched_data = []
        for sn in sn_list:
            if sn in sn_data_map:
                entry = sn_data_map[sn]
                matched_data.append({
                    "no": len(matched_data) + 1,
                    "sn": sn,
                    "kode_material": entry["kode_material"],
                    "nama_barang": entry["nama_barang"],
                    "jumlah": 1,
                    "satuan": "unit",
                    "keterangan": ""
                })
            else:
                await message.answer(f"⚠️ SN `{sn}` tidak ditemukan di database.")

        if not matched_data:
            await message.answer("❌ Tidak ada SN yang valid ditemukan. Proses dibatalkan.")
            await state.clear()
            return

        info = user_data["info"]
        pdf_bytes = generate_bast_pdf(info, matched_data)

        safe_nama_perusahaan = re.sub(r"[^a-zA-Z0-9]", "_", info["nama_perusahaan"])
        safe_tanggal = re.sub(r"[^a-zA-Z0-9]", "_", info["tanggal"])
        filename = f"BAST_{safe_nama_perusahaan}_{safe_tanggal}.pdf"

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(pdf_bytes)
            temp_path = tmp_file.name

        await message.answer_document(FSInputFile(temp_path, filename=filename), caption="✅ Berikut dokumen BAST kamu.")
        os.remove(temp_path)
        await state.clear()

    except Exception as e:
        logger.exception(f"Gagal memproses input SN: {e}")
        await message.answer("❌ Terjadi kesalahan saat memproses SN. Silakan coba lagi.")
        await state.clear()
