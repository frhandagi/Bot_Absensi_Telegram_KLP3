from telegram.ext import Updater, CommandHandler, MessageHandler, Filters
import math
import csv
from datetime import datetime
import os

TOKEN = "Masukan Token Telegram Mu"

OFFICE_LAT = "Masukan Kordinat Latitude"
OFFICE_LON = "Masukan Kordinat Longitude"
MAX_DISTANCE = "Maximal Jarak Dalam Meter"  # meter

CSV_FILE = "absensi.csv"

# Simpan biodata user (sementara, RAM)
users = {}

def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["nama", "nim", "tanggal", "status"])

def start(update, context):
    user_id = update.message.from_user.id
    if user_id not in users:
        update.message.reply_text(
            "👋 Selamat datang!\n\n"
            "Silakan isi biodata dengan format:\n"
            "/daftar Nama Lengkap | NIM\n\n"
            "Contoh:\n"
            "/daftar Farhan Fakhrezi | 22040123"
        )
    else:
        update.message.reply_text(
            "📍 Biodata sudah terdaftar.\n"
            "Silakan kirim *Live Location* untuk absensi."
        )

def daftar(update, context):
    user_id = update.message.from_user.id
    text = update.message.text.replace("/daftar", "").strip()

    if "|" not in text:
        update.message.reply_text(
            "❌ Format salah.\nGunakan:\n/daftar Nama | NIM"
        )
        return

    nama, nim = text.split("|", 1)
    nama = nama.strip()
    nim = nim.strip()

    if not nama or not nim:
        update.message.reply_text("❌ Nama dan NIM tidak boleh kosong.")
        return

    users[user_id] = {
        "nama": nama,
        "nim": nim
    }

    update.message.reply_text(
        f"✅ Biodata tersimpan\n\n"
        f"Nama: {nama}\n"
        f"NIM: {nim}\n\n"
        f"📍 Sekarang kirim *Live Location* untuk absensi."
    )

def lokasi(update, context):
    user_id = update.message.from_user.id

    if user_id not in users:
        update.message.reply_text(
            "❗ Kamu belum mengisi biodata.\n"
            "Gunakan perintah:\n"
            "/daftar Nama | NIM"
        )
        return

    loc = update.message.location
    if not loc:
        return

    d = distance(loc.latitude, loc.longitude, OFFICE_LAT, OFFICE_LON)

    tanggal = datetime.now().strftime("%Y-%m-%d")
    status = "HADIR" if d <= MAX_DISTANCE else "TIDAK HADIR"

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            users[user_id]["nama"],
            users[user_id]["nim"],
            tanggal,
            status
        ])

    update.message.reply_text(
        f"📝 Absensi tercatat\n\n"
        f"Nama: {users[user_id]['nama']}\n"
        f"NIM: {users[user_id]['nim']}\n"
        f"Tanggal: {tanggal}\n"
        f"Status: {status}"
    )

def distance(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dl / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def main():
    init_csv()

    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("daftar", daftar))
    dp.add_handler(MessageHandler(Filters.location, lokasi))

    print("🤖 Bot absensi siap digunakan...")
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
