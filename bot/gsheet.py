from datetime import datetime
import gspread
from bot.config import GOOGLE_CREDENTIALS_PATH, GOOGLE_SHEET_NAME, GOOGLE_SHEET_SURTUG_NAME

# Fungsi fleksibel untuk semua jenis sheet
def append_to_gsheet(sheet_name: str, row_data: list):
    gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)
    sh = gc.open(GOOGLE_SHEET_NAME)
    worksheet = sh.worksheet(sheet_name)
    worksheet.append_row(row_data)

# Khusus untuk PPI agar tetap kompatibel
def append_ppi_to_gsheet(data: dict, user: str):
    row = [
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        user,
        data["nama_mitra"],
        data["nama_ptl"],
        data["no_pa"],
        data["pelanggan"],
        data["alamat_pelanggan"],
        data["cp_pelanggan"],
        data["layanan"],
        data["tujuan_pop"],
        data["penanggung_jawab"],
        data["tanggal_order"],
        data["target_bai"]
    ]
    append_to_gsheet("PPI", row)

# Fungsi nomor unik untuk SURTUG
def get_next_surtug_number():
    gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)
    sh = gc.open(GOOGLE_SHEET_SURTUG_NAME)
    worksheet = sh.worksheet("SURTUG")

    from datetime import datetime
    now = datetime.now()
    prefix = now.strftime("%m%d")  # MMDD

    records = worksheet.col_values(2)[1:]  # ambil kolom C (nomor surat)
    nomor_urut = 1

    for row in reversed(records):
        if row.startswith(prefix):
            try:
                nomor_urut = int(row[4:6]) + 1
                break
            except:
                continue

    urut_str = f"{nomor_urut:02d}"
    kode_unit = "008"
    wilayah = "SBUJBBICON+"
    tahun = now.strftime("%Y")

    return f"{prefix}{urut_str}/STG/{kode_unit}/{wilayah}/{tahun}"

def append_surtug_to_gsheet(row_data: list):
    gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)
    sh = gc.open(GOOGLE_SHEET_SURTUG_NAME)
    worksheet = sh.worksheet("SURTUG")
    worksheet.append_row(row_data)
