import time
import random
import string
import imaplib
import email
import re
from playwright.sync_api import sync_playwright

# --- KONFIGURASI ---
IMAP_SERVER = "imap.gmail.com"
GMAIL_USER = "irvansindu653@gmail.com"
GMAIL_APP_PASSWORD = "kptfthkzgotmwjgu"

TARGET_URL = "https://www.capcut.com/sv2/ZS91kHfcsCRFF-fVvom/"
DOMAIN = "@fivanstore.shop"
FIXED_PASSWORD = "fivanstoreaja"

def get_verification_code(target_email, retries=40, delay=3):
    """
    Hanya mengambil kode dari email yang header 'To'-nya cocok dengan target_email.
    """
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

def run_bot():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        print(f"[*] Membuka URL: {TARGET_URL}")
        page.goto(TARGET_URL)

        # 1. Generate Email & Input
        random_user = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
        full_email = f"{random_user}{DOMAIN}"
        print(f"[*] Email Generated: {full_email}")
        
        page.locator('input[name="signUsername"]').fill(full_email)
        time.sleep(1)
        page.locator('.lv_sign_in_panel_wide-primary-button').click()

        # 2. Password
        page.wait_for_selector('input[type="password"]', state="visible")
        page.locator('input[type="password"]').fill(FIXED_PASSWORD)
        time.sleep(0.5)
        page.locator('.lv_sign_in_panel_wide-sign-in-button').click()

        # 3. Tanggal Lahir
        print("[*] Mengisi data lahir...")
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

        # 4. Input OTP (LOGIKA BARU)
        print(f"[*] Menunggu OTP...")
        try:
            page.wait_for_selector('.verification_code_input-number', state="visible", timeout=10000)
            
            # KITA KIRIM EMAIL TARGET KE FUNGSI
            otp_code = get_verification_code(full_email)
            
            if otp_code:
                page.locator('.verification_code_input-number').first.click()
                page.keyboard.type(otp_code, delay=100)
                print("[*] OTP Diinput.")
                
                # Cek apakah error "Wrong code" muncul
                time.sleep(3)
                if page.locator('text="Wrong verification code"').is_visible():
                    print("[!] KODE SALAH TERDETEKSI! Mungkin email delay. Coba manual.")
                    time.sleep(20) # Beri waktu user input manual kalau mau
                else:
                    print("[*] OTP Sepertinya benar.")
                    time.sleep(2)
            else:
                print("[!] Gagal mendapatkan OTP yang sesuai.")
                browser.close()
                return
        except Exception as e:
            print(f"[!] Error bagian OTP: {e}")
            time.sleep(10)
            browser.close()
            return

        # 5. Final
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

        time.sleep(10)
        browser.close()

if __name__ == "__main__":
    run_bot()