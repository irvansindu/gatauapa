# CapCut Account Creator Telegram Bot

## 📋 Fitur
- ✅ 25 pilihan domain email
- ✅ Custom password
- ✅ Custom link registrasi CapCut
- ✅ Set jumlah akun (1-50)
- ✅ Progress real-time via Telegram
- ✅ Otomasi lengkap dengan Playwright

## 🚀 Cara Install

### 1. Install Dependencies
```bash
pip install python-telegram-bot playwright
playwright install
```

### 2. Setup Bot Token
1. Buat bot di [@BotFather](https://t.me/botfather)
2. Dapatkan token bot
3. Ganti `YOUR_BOT_TOKEN_HERE` di file `telegram_bot.py`

### 3. Setup Gmail
- Pastikan IMAP Gmail sudah aktif
- Gunakan App Password (bukan password biasa)
- Update konfigurasi Gmail di file jika perlu

## 🛠 Cara Pakai

### Commands:
- `/start` - Memulai bot
- `/setup` - Mulai konfigurasi
- `/status` - Lihat status konfigurasi

### Langkah-langkah:
1. **Start Bot** - Kirim `/start`
2. **Setup** - Kirim `/setup`
3. **Pilih Domain** - Klik domain dari inline keyboard
4. **Set Password** - Kirim password yang diinginkan
5. **Input Link** - Kirim link registrasi CapCut
6. **Set Jumlah** - Kirim jumlah akun (1-50)
7. **Start** - Klik tombol "MULAI"

## 📧 Domain Tersedia
- digitexa.biz.id
- irvansindu.online
- irvanmail.store
- irvanstore.web.id
- zemio.biz.id
- zitemo.biz.id
- irvantra.web.id
- fivanstore.my.id
- itemku.biz.id
- fivanstore.shop
- docverter.web.id
- premiuminaja.biz.id
- capcutinaja.web.id
- capcuters.web.id
- belidisiniaja.shop
- bluebez.site
- caratdeul.xyz
- cuanbos.lol
- dapurhoki.baby
- mpobaraka.sbs
- qsmail.lifestyle
- qsmail.one
- qubayarin.com
- rosiebel.my.id
- sawerkarya.com

## 🔥 Jalankan Bot
```bash
python telegram_bot.py
```

## 🖥️ Upload ke RDP

### Files yang perlu diupload:
1. **`telegram_bot.py`** - File bot utama
2. **`requirements.txt`** - Daftar dependencies

### Buat requirements.txt:
```txt
python-telegram-bot==22.6
playwright==1.57.0
```

### Setup di RDP:
```bash
# 1. Install Python (jika belum ada)
# Download dari python.org

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Playwright browsers
playwright install

# 4. Jalankan bot
python telegram_bot.py
```

### Optional (Auto-start):
```bash
# Buat start.bat untuk auto-run
@echo off
cd /d C:\path\to\bot
python telegram_bot.py
pause
```

## ⚠️ Catatan
- Bot berjalan di background (headless)
- **5 worker paralel** - 5x lebih cepat dari sebelumnya
- Setiap akun membutuhkan waktu ~12-20 detik (dengan 5 worker)
- Pastikan koneksi internet stabil
- Email verification otomatis via IMAP

## 🛡️ Keamanan
- Gunakan App Password Gmail
- Jangan share bot token ke publik
- Password akun akan dikirim via private chat
