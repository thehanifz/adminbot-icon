import gspread
from oauth2client.service_account import ServiceAccountCredentials
import logging
import os
from bot.config import DOCUMENT_NAME, SHEET_NAME, GOOGLE_CREDENTIALS_PATH
logger = logging.getLogger(__name__)


def get_gsheet_data():
    try:
        if not os.path.exists(GOOGLE_CREDENTIALS_PATH):
            logger.error(f"File kredensial '{GOOGLE_CREDENTIALS_PATH}' tidak ditemukan.")
            return []

        logger.info("Menghubungkan ke Google Sheet...")
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_CREDENTIALS_PATH, scope)
        client = gspread.authorize(creds)

        sheet = client.open(DOCUMENT_NAME).worksheet(SHEET_NAME)

        # Ambil semua nilai (raw), lalu baca baris pertama sebagai header manual
        values = sheet.get_all_values()
        headers = values[0]

        # Tentukan header yang valid secara manual
        expected_headers = ["Material", "Description", "Serial number"]

        # Ambil index kolom yang sesuai
        header_indices = {key: headers.index(key) for key in expected_headers}

        cleaned_data = []
        for row in values[1:]:
            try:
                sn = row[header_indices["Serial number"]].strip()
                kode = row[header_indices["Material"]].strip()
                nama = row[header_indices["Description"]].strip()

                if sn and kode and nama:
                    cleaned_data.append({
                        "sn": sn,
                        "kode_material": kode,
                        "nama_barang": nama
                    })
            except IndexError:
                logger.warning(f"Baris tidak valid dilewati: {row}")
                continue

        logger.info(f"Total data valid: {len(cleaned_data)}")
        return cleaned_data

    except Exception as e:
        logger.exception(f"Gagal membaca Google Sheet: {e}")
        return []
