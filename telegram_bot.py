import asyncio
import logging
import random
import string
import time
import imaplib
import email
import re
import threading
import queue
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from playwright.sync_api import sync_playwright
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Matikan logging httpx yang ganggu
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# --- KONFIGURASI GMAIL ---
IMAP_SERVER = "imap.gmail.com"
GMAIL_USER = "irvansindu653@gmail.com"
GMAIL_APP_PASSWORD = "kptfthkzgotmwjgu"

# --- LIST DOMAIN ---
DOMAINS = [
    "digitexa.biz.id",
    "irvansindu.online", 
    "irvanmail.store",
    "irvanstore.web.id",
    "zemio.biz.id",
    "zitemo.biz.id",
    "irvantra.web.id",
    "fivanstore.my.id",
    "itemku.biz.id",
    "fivanstore.shop",
    "docverter.web.id",
    "premiuminaja.biz.id",
    "capcutinaja.web.id",
    "capcuters.web.id",
    "belidisiniaja.shop",
    "bluebez.site",
    "caratdeul.xyz",
    "cuanbos.lol",
    "dapurhoki.baby",
    "mpobaraka.sbs",
    "qsmail.lifestyle",
    "qsmail.one",
    "qubayarin.com",
    "rosiebel.my.id",
    "sawerkarya.com",
]

# --- USER SESSION DATA ---
user_sessions = {}

class UserSession:
    def __init__(self):
        self.domain = None
        self.password = None
        self.target_url = None
        self.account_count = 1
        self.current_step = None

def get_verification_code(target_email, retries=40, delay=3):
    """Hanya mengambil kode dari email yang header 'To'-nya cocok dengan target_email."""
    print(f"[*] Menunggu email masuk KHUSUS untuk: {target_email}...")
    
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        mail.select("inbox")
        
        for i in range(retries):
            # Ambil semua email dari CapCut (Kita filter manual di Python biar akurat)
            status, messages = mail.search(None, '(FROM "CapCut")')
            
            if status == "OK":
                email_ids = messages[0].split()
                # Balik urutan agar mengecek dari yang TERBARU (paling belakang)
                reversed_ids = email_ids[::-1]
                
                # Cek 5 email terakhir saja biar cepat (asumsi email baru pasti di atas)
                for eid in reversed_ids[:5]:
                    try:
                        _, msg_data = mail.fetch(eid, "(RFC822)")
                        msg = email.message_from_bytes(msg_data[0][1])
                        
                        # Cek Header 'To'
                        to_header = msg["To"] or ""
                        
                        # JIKA target_email ada di dalam header 'To'
                        if target_email in to_header:
                            subject = msg["Subject"] or ""
                            body = ""
                            
                            # Decoding Body
                            if msg.is_multipart():
                                for part in msg.walk():
                                    if part.get_content_type() in ["text/plain", "text/html"]:
                                        payload = part.get_payload(decode=True)
                                        if payload:
                                            charset = part.get_content_charset() or 'utf-8'
                                            try: body += payload.decode(charset, errors='replace')
                                            except: body += payload.decode('utf-8', errors='replace')
                            else:
                                payload = msg.get_payload(decode=True)
                                if payload:
                                    charset = msg.get_content_charset() or 'utf-8'
                                    try: body = payload.decode(charset, errors='replace')
                                    except: body = payload.decode('utf-8', errors='replace')

                            # Cari kode 6 digit
                            full_text = f"{subject} {body}"
                            match = re.search(r'\b\d{6}\b', full_text)
                            
                            if match:
                                code = match.group(0)
                                print(f"[+] KODE COCOK DITEMUKAN: {code} (Untuk: {target_email})")
                                mail.logout()
                                return code
                        else:
                            # Debugging (Opsional): Email ini bukan untuk target kita
                            # print(f"    - Skip email untuk {to_header}")
                            pass

                    except Exception as e:
                        print(f"[!] Gagal baca salah satu email: {e}")
                        continue
            
            # Jika belum ketemu yang cocok
            print(f"    ...menunggu email yang pas ({i+1}/{retries})")
            time.sleep(delay)
            
            # Refresh koneksi/search setiap loop
            mail.select("inbox")
            
        print("[-] Timeout: Tidak ada email yang cocok.")
        mail.logout()
        return None

    except Exception as e:
        print(f"[!] Error IMAP Fatal: {e}")
        return None

def create_capcut_account(target_url, domain, password, user_id, context):
    """Fungsi untuk membuat satu akun CapCut - berjalan di thread terpisah"""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page_context = browser.new_context()
            page = page_context.new_page()

            # Generate Email
            random_user = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            full_email = f"{random_user}@{domain}"
            
            # Kirim progress ke user via thread-safe method
            try:
                asyncio.run_coroutine_threadsafe(
                    context.bot.send_message(
                        chat_id=user_id,
                        text=f"🔄 Membuat akun dengan email: `{full_email}`",
                        parse_mode='Markdown'
                    ),
                    context.application.loop
                )
            except:
                pass

            # 1. Buka Link
            page.goto(target_url)
            
            # 2. Input Email
            page.locator('input[name="signUsername"]').fill(full_email)
            time.sleep(1)
            page.locator('.lv_sign_in_panel_wide-primary-button').click()

            # 3. Input Password
            page.wait_for_selector('input[type="password"]', state="visible")
            page.locator('input[type="password"]').fill(password)
            time.sleep(0.5)
            page.locator('.lv_sign_in_panel_wide-sign-in-button').click()

            # 4. Tanggal Lahir
            try:
                page.wait_for_selector('.gate_birthday-picker-input', state="visible", timeout=5000)
                page.locator('.gate_birthday-picker-input').fill(str(random.randint(2000, 2005)))

                try: page.locator('span:text-matches("Bulan|Month", flags="i")').click()
                except: page.locator('.lv-select-view-value').nth(0).click()
                page.locator('.lv-select-option').first.click()

                try: page.locator('span:text-matches("Hari|Day", flags="i")').click()
                except: page.locator('.lv-select-view-value').nth(1).click()
                page.locator('.lv-select-option').nth(3).click()

                time.sleep(0.5)
                page.locator('.lv_sign_in_panel_wide-birthday-next').click()
            except:
                print("[!] Step ulang tahun terlewat, lanjut.")

            # 5. Input OTP
            try:
                page.wait_for_selector('.verification_code_input-number', state="visible", timeout=10000)
                
                otp_code = get_verification_code(full_email)
                
                if otp_code:
                    page.locator('.verification_code_input-number').first.click()
                    page.keyboard.type(otp_code, delay=100)
                    
                    time.sleep(3)
                    if page.locator('text="Wrong verification code"').is_visible():
                        print("[!] KODE SALAH")
                        browser.close()
                        return None, None
                    else:
                        time.sleep(2)
                else:
                    print("[!] Gagal mendapatkan OTP")
                    browser.close()
                    return None, None
            except Exception as e:
                print(f"[!] Error bagian OTP: {e}")
                browser.close()
                return None, None

            # 6. Final Steps
            try:
                page.wait_for_selector('#create-bottom', state="visible", timeout=5000)
                page.locator('#create-bottom').click()
            except: pass

            try:
                page.wait_for_selector('.JoinPanelBtn-DMxDtv', state="visible", timeout=5000)
                page.locator('.JoinPanelBtn-DMxDtv').click()
                print("[SUCCESS] JOIN SUCCESS!")
            except:
                print("[?] Selesai. Cek browser.")

            time.sleep(3)
            browser.close()
            
            return full_email, password
            
    except Exception as e:
        print(f"[!] Error creating account: {e}")
        return None, None

def create_capcut_account_thread(target_url, domain, password, user_id, context, result_queue):
    """Wrapper function untuk thread"""
    result = create_capcut_account(target_url, domain, password, user_id, context)
    result_queue.put(result)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk /start command"""
    user_id = update.effective_user.id
    user_sessions[user_id] = UserSession()
    
    # Create inline keyboard
    keyboard = [
        [InlineKeyboardButton("🚀 Setup Akun Baru", callback_data="start_setup")],
        [InlineKeyboardButton("❓ Bantuan", callback_data="show_help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Create custom keyboard
    custom_keyboard = [
        ["🚀 Mulai Bot", "❓ Help"],
        ["📊 Status"]
    ]
    reply_markup_custom = ReplyKeyboardMarkup(custom_keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "🤖 *Selamat datang di CapCut Account Creator Bot!*\n\n"
        "Bot ini akan membantu kamu membuat akun CapCut otomatis.\n\n"
        "Pilih menu di bawah untuk memulai:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    
    # Send message with custom keyboard
    await update.message.reply_text(
        "🎯 *Menu Cepat:*\n\n"
        "Gunakan tombol di bawah untuk akses cepat:",
        reply_markup=reply_markup_custom,
        parse_mode='Markdown'
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk help command"""
    help_text = """
📖 *BANTUAN BOT CAPCUT*

🔹 *Cara Penggunaan:*
1. Klik 🚀 Setup Akun Baru
2. Pilih domain email (25 pilihan)
3. Set password akun
4. Input link registrasi CapCut
5. Tentukan jumlah akun (1-50)
6. Klik MULAI untuk proses otomatis

🔹 *Commands:*
• /start - Menu utama
• /setup - Langsung ke setup
• /status - Lihat konfigurasi aktif

🔹 *Fitur:*
✅ 25 domain email tersedia
✅ Custom password
✅ Custom link registrasi
✅ Jumlah akun bisa diatur
✅ Progress real-time
✅ File otomatis terkirim

🔹 *Note:*
• Proses 1 akun ±30-60 detik
• File akun dikirim otomatis
• Format: email@domain.com | password
    """
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk /setup command"""
    user_id = update.effective_user.id
    
    if user_id not in user_sessions:
        user_sessions[user_id] = UserSession()
    
    # Create domain selection keyboard
    keyboard = []
    for i, domain in enumerate(DOMAINS):
        keyboard.append([InlineKeyboardButton(domain, callback_data=f"domain_{domain}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "📧 *Pilih Domain Email:*\n\n"
        "Pilih salah satu domain dari daftar berikut:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk inline keyboard buttons"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    session = user_sessions.get(user_id)
    
    if not session:
        session = UserSession()
        user_sessions[user_id] = session
    
    data = query.data
    
    if data == "start_setup":
        # Trigger setup
        await setup_from_callback(update, context, user_id)
    elif data == "show_help":
        # Show help
        await help_from_callback(update, context)
    elif data.startswith("domain_"):
        domain = data.replace("domain_", "")
        session.domain = domain
        session.current_step = "password"
        
        await query.edit_message_text(
            f"✅ Domain dipilih: `{domain}`\n\n"
            f"🔐 Sekarang kirim password yang ingin kamu gunakan:\n"
            f"_Contoh: password123_",
            parse_mode='Markdown'
        )
    
    elif data.startswith("confirm_"):
        action = data.replace("confirm_", "")
        
        if action == "start":
            # Start creating accounts
            target_url = session.target_url
            domain = session.domain
            password = session.password
            count = session.account_count
            
            await query.edit_message_text(
                f"🚀 *Memulai pembuatan {count} akun...*\n\n"
                f"📧 Domain: `{domain}`\n"
                f"🔐 Password: `{password}`\n"
                f"🔗 Link: `{target_url}`\n\n"
                f"⏳ Proses dimulai...",
                parse_mode='Markdown'
            )
            
            # Create accounts in background
            asyncio.create_task(create_accounts_batch(user_id, context, target_url, domain, password, count))

async def setup_from_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    """Setup dari callback button"""
    if user_id not in user_sessions:
        user_sessions[user_id] = UserSession()
    
    # Create domain selection keyboard
    keyboard = []
    for i, domain in enumerate(DOMAINS):
        keyboard.append([InlineKeyboardButton(domain, callback_data=f"domain_{domain}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        "📧 *Pilih Domain Email:*\n\n"
        "Pilih salah satu domain dari daftar berikut:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def help_from_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help dari callback button"""
    help_text = """
📖 *BANTUAN BOT CAPCUT*

🔹 *Cara Penggunaan:*
1. Klik 🚀 Setup Akun Baru
2. Pilih domain email (25 pilihan)
3. Set password akun
4. Input link registrasi CapCut
5. Tentukan jumlah akun (1-50)
6. Klik MULAI untuk proses otomatis

🔹 *Commands:*
• /start - Menu utama
• /setup - Langsung ke setup
• /status - Lihat konfigurasi aktif

🔹 *Fitur:*
✅ 25 domain email tersedia
✅ Custom password
✅ Custom link registrasi
✅ Jumlah akun bisa diatur
✅ Progress real-time
✅ File otomatis terkirim

🔹 *Note:*
• Proses 1 akun ±30-60 detik
• File akun dikirim otomatis
• Format: email@domain.com | password
    """
    
    try:
        await update.callback_query.edit_message_text(help_text, parse_mode='Markdown')
    except:
        # If message can't be edited, send new message
        await context.bot.send_message(
            chat_id=update.effective_user.id,
            text=help_text,
            parse_mode='Markdown'
        )

def generate_filename(user_id):
    """Generate filename dengan format user_id + kata acak"""
    random_word = ''.join(random.choices(string.ascii_lowercase, k=8))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"accounts_{user_id}_{random_word}_{timestamp}.txt"

def save_accounts_to_file(filename, accounts):
    """Save daftar akun ke file txt dengan format sederhana"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"CAPCUT ACCOUNTS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            for account in accounts:
                # Hapus emoji dan format, ambil email | password saja
                clean_account = account.replace("📧 ", "").replace("🔐 ", "")
                f.write(f"{clean_account}\n")
        
        return True
    except Exception as e:
        print(f"[!] Error saving file: {e}")
        return False

async def create_accounts_batch(user_id, context, target_url, domain, password, count):
    """Create multiple accounts using 5 parallel workers"""
    created_accounts = []
    failed_count = 0
    
    await context.bot.send_message(
        chat_id=user_id,
        text=f"🚀 *Memulai pembuatan {count} akun dengan 5 worker paralel...*\n\n"
             f"📧 Domain: `{domain}`\n"
             f"🔐 Password: `{password}`\n"
             f"🔗 Link: `{target_url}`\n\n"
             f"⏳ Proses dimulai...",
        parse_mode='Markdown'
    )
    
    # Create tasks for all accounts
    tasks = []
    for i in range(count):
        tasks.append((target_url, domain, password, user_id, context, i+1, count))
    
    # Use ThreadPoolExecutor with 5 workers
    with ThreadPoolExecutor(max_workers=5) as executor:
        # Submit all tasks
        future_to_index = {
            executor.submit(create_capcut_account_thread_wrapper, *task): i 
            for i, task in enumerate(tasks)
        }
        
        # Process completed tasks
        completed = 0
        for future in as_completed(future_to_index):
            try:
                result = future.result()
                email, passw = result
                
                if email and passw:
                    created_accounts.append(f"📧 {email} | 🔐 {passw}")
                    
                    # Send progress update
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=f"✅ Akun berhasil dibuat!\n"
                             f"📧 `{email}`\n"
                             f"🔐 `{passw}`\n"
                             f"📊 Progress: {len(created_accounts)}/{count}",
                        parse_mode='Markdown'
                    )
                else:
                    failed_count += 1
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=f"❌ Akun gagal dibuat!\n"
                             f"📊 Progress: {len(created_accounts)}/{count} (Failed: {failed_count})"
                    )
                
                completed += 1
                
            except Exception as e:
                failed_count += 1
                await context.bot.send_message(
                    chat_id=user_id,
                    text=f"❌ Error: {str(e)}\n"
                         f"📊 Progress: {len(created_accounts)}/{count} (Failed: {failed_count})"
                )
    
    # Save to file
    filename = generate_filename(user_id)
    save_success = save_accounts_to_file(filename, created_accounts)
    
    # Send final summary
    summary_text = f"🎉 *Proses Selesai!*\n\n"
    summary_text += f"✅ Total berhasil: {len(created_accounts)}/{count} akun\n"
    summary_text += f"❌ Total gagal: {failed_count} akun\n\n"
    
    if save_success:
        summary_text += f"📁 *File tersimpan:* `{filename}`\n\n"
    
    summary_text += f"📋 *Daftar Akun:*\n" + "\n".join(created_accounts)
    
    # Send file if exists
    if save_success and os.path.exists(filename):
        try:
            await context.bot.send_document(
                chat_id=user_id,
                document=open(filename, 'rb'),
                caption=f"📁 File akun berhasil disimpan: {filename}"
            )
        except Exception as e:
            print(f"[!] Error sending file: {e}")
    
    await context.bot.send_message(
        chat_id=user_id,
        text=summary_text,
        parse_mode='Markdown'
    )

def create_capcut_account_thread_wrapper(target_url, domain, password, user_id, context, account_num, total):
    """Wrapper untuk thread dengan parameter tambahan"""
    try:
        result = create_capcut_account(target_url, domain, password, user_id, context)
        return result
    except Exception as e:
        print(f"[!] Error in thread {account_num}/{total}: {e}")
        return None, None

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk text messages"""
    user_id = update.effective_user.id
    session = user_sessions.get(user_id)
    
    if not session:
        await update.message.reply_text("Silakan mulai dengan /setup terlebih dahulu!")
        return
    
    text = update.message.text
    
    if session.current_step == "password":
        session.password = text
        session.current_step = "url"
        
        await update.message.reply_text(
            f"✅ Password disimpan: `{text}`\n\n"
            f"🔗 Sekarang kirim link registrasi CapCut:\n"
            f"_Contoh: https://www.capcut.com/sv2/xxxx/_",
            parse_mode='Markdown'
        )
    
    elif session.current_step == "url":
        if "capcut.com" in text:
            session.target_url = text
            session.current_step = "count"
            
            await update.message.reply_text(
                f"✅ Link disimpan: `{text}`\n\n"
                f"🔢 Sekarang kirim jumlah akun yang ingin dibuat:\n"
                f"_Contoh: 5_",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                "❌ Link tidak valid! Pastikan link mengandung 'capcut.com'\n"
                "Silakan coba lagi:"
            )
    
    elif session.current_step == "count":
        try:
            count = int(text)
            if 1 <= count <= 50:
                session.account_count = count
                
                # Show confirmation
                keyboard = [[InlineKeyboardButton("🚀 MULAI", callback_data="confirm_start")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    f"✅ *Konfigurasi Selesai!*\n\n"
                    f"📧 Domain: `{session.domain}`\n"
                    f"🔐 Password: `{session.password}`\n"
                    f"🔗 Link: `{session.target_url}`\n"
                    f"🔢 Jumlah: `{count}` akun\n\n"
                    f"Klik tombol di bawah untuk memulai:",
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text("❌ Jumlah akun harus antara 1-50!")
        except ValueError:
            await update.message.reply_text("❌ Masukkan angka yang valid!")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk /status command"""
    user_id = update.effective_user.id
    session = user_sessions.get(user_id)
    
    if not session:
        await update.message.reply_text("Belum ada sesi aktif. Silakan mulai dengan /setup")
        return
    
    status_text = f"📊 *Status Konfigurasi:*\n\n"
    
    if session.domain:
        status_text += f"📧 Domain: `{session.domain}`\n"
    else:
        status_text += f"📧 Domain: ❌ Belum dipilih\n"
    
    if session.password:
        status_text += f"🔐 Password: `{session.password}`\n"
    else:
        status_text += f"🔐 Password: ❌ Belum diset\n"
    
    if session.target_url:
        status_text += f"🔗 Link: `{session.target_url}`\n"
    else:
        status_text += f"🔗 Link: ❌ Belum diset\n"
    
    status_text += f"🔢 Jumlah akun: `{session.account_count}`\n"
    
    await update.message.reply_text(status_text, parse_mode='Markdown')

def main():
    """Main function to run the bot"""
    # Ganti dengan token bot kamu
    BOT_TOKEN = "8184993520:AAHA4nr552vBCqs0T25ImDyottMTProOGz4"
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("setup", setup))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CallbackQueryHandler(button_callback))
    # Handler untuk tombol keyboard kustom
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.Regex("^🚀 Mulai Bot$"), setup))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.Regex("^❓ Help$"), help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.Regex("^📊 Status$"), status))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Run the bot
    print("Bot CapCut Account Creator dimulai!")
    application.run_polling()

if __name__ == '__main__':
    main()
