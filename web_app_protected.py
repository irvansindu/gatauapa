from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for
import threading
import queue
import random
import string
import time
import imaplib
import email
import re
import os
from datetime import datetime
from playwright.sync_api import sync_playwright
import json
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Secret key untuk session

# --- KONFIGURASI GMAIL ---
IMAP_SERVER = "imap.gmail.com"
GMAIL_USER = "irvansindu653@gmail.com"
GMAIL_APP_PASSWORD = "kptfthkzgotmwjgu"

# --- KONFIGURASI AKSES WEB ---
# Ganti kode akses sesuai keinginan
ACCESS_CODE = "capcut123"
# Atau bisa pakai environment variable
# ACCESS_CODE = os.environ.get('WEB_ACCESS_CODE', 'capcut123')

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

# Global variables
active_tasks = {}
task_results = {}

def get_verification_code(target_email, retries=40, delay=3):
    """Mencari kode verifikasi dari email CapCut"""
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        mail.select("inbox")
        
        for i in range(retries):
            status, messages = mail.search(None, '(FROM "CapCut")')
            
            if status == "OK":
                email_ids = messages[0].split()
                reversed_ids = email_ids[::-1]
                
                for eid in reversed_ids[:5]:
                    try:
                        _, msg_data = mail.fetch(eid, "(RFC822)")
                        msg = email.message_from_bytes(msg_data[0][1])
                        
                        to_header = msg["To"] or ""
                        
                        if target_email in to_header:
                            subject = msg["Subject"] or ""
                            body = ""
                            
                            if msg.is_multipart():
                                for part in msg.walk():
                                    if part.get_content_type() in ["text/plain", "text/html"]:
                                        payload = part.get_payload(decode=True)
                                        if payload:
                                            charset = part.get_content_charset() or 'utf-8'
                                            try: 
                                                body += payload.decode(charset, errors='replace')
                                            except: 
                                                body += payload.decode('utf-8', errors='replace')
                            else:
                                payload = msg.get_payload(decode=True)
                                if payload:
                                    charset = msg.get_content_charset() or 'utf-8'
                                    try: 
                                        body += payload.decode(charset, errors='replace')
                                    except: 
                                        body += payload.decode('utf-8', errors='replace')

                            full_text = f"{subject} {body}"
                            match = re.search(r'\b\d{6}\b', full_text)
                            
                            if match:
                                code = match.group(0)
                                mail.logout()
                                return code
                                
                    except Exception as e:
                        continue
            
            time.sleep(delay)
            mail.select("inbox")
            
        mail.logout()
        return None
        
    except Exception as e:
        print(f"[!] Error IMAP: {e}")
        return None

def create_capcut_account(task_id, target_url, domain, password, result_queue):
    """Membuat satu akun CapCut"""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()

            # Generate Email
            random_user = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            full_email = f"{random_user}@{domain}"
            
            # Update progress
            if task_id in active_tasks:
                active_tasks[task_id]['current_email'] = full_email
                active_tasks[task_id]['status'] = 'processing'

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
                pass

            # 5. Input OTP
            try:
                page.wait_for_selector('.verification_code_input-number', state="visible", timeout=10000)
                
                otp_code = get_verification_code(full_email)
                
                if otp_code:
                    page.locator('.verification_code_input-number').first.click()
                    page.keyboard.type(otp_code, delay=100)
                    
                    time.sleep(3)
                    if page.locator('text="Wrong verification code"').is_visible():
                        browser.close()
                        result_queue.put((None, None))
                        return
                    else:
                        time.sleep(2)
                else:
                    browser.close()
                    result_queue.put((None, None))
                    return
            except Exception as e:
                browser.close()
                result_queue.put((None, None))
                return

            # 6. Final Steps
            try:
                page.wait_for_selector('#create-bottom', state="visible", timeout=5000)
                page.locator('#create-bottom').click()
            except: pass

            try:
                page.wait_for_selector('.JoinPanelBtn-DMxDtv', state="visible", timeout=5000)
                page.locator('.JoinPanelBtn-DMxDtv').click()
            except:
                pass

            time.sleep(3)
            browser.close()
            
            result_queue.put((full_email, password))
            
    except Exception as e:
        result_queue.put((None, None))

def generate_filename():
    """Generate filename unik"""
    random_word = ''.join(random.choices(string.ascii_lowercase, k=8))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"accounts_{random_word}_{timestamp}.txt"

def save_accounts_to_file(filename, accounts):
    """Save akun ke file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"CAPCUT ACCOUNTS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            for account in accounts:
                clean_account = account.replace("📧 ", "").replace("🔐 ", "")
                f.write(f"{clean_account}\n")
        
        return True
    except Exception as e:
        print(f"[!] Error saving file: {e}")
        return False

def create_accounts_batch(task_id, target_url, domain, password, count):
    """Create multiple accounts dengan threading"""
    created_accounts = []
    failed_count = 0
    
    # Update task status
    active_tasks[task_id]['total'] = count
    active_tasks[task_id]['completed'] = 0
    active_tasks[task_id]['failed'] = 0
    active_tasks[task_id]['status'] = 'running'
    
    # Create threads
    threads = []
    result_queues = []
    
    for i in range(count):
        result_queue = queue.Queue()
        result_queues.append(result_queue)
        
        thread = threading.Thread(
            target=create_capcut_account,
            args=(task_id, target_url, domain, password, result_queue)
        )
        threads.append(thread)
        thread.start()
        
        # Limit concurrent threads to 5
        if len(threads) >= 5 or i == count - 1:
            for thread in threads:
                thread.join()
            
            # Get results
            for result_queue in result_queues:
                email, passw = result_queue.get()
                
                if email and passw:
                    created_accounts.append(f"📧 {email} | 🔐 {passw}")
                    active_tasks[task_id]['completed'] += 1
                else:
                    failed_count += 1
                    active_tasks[task_id]['failed'] += 1
            
            threads = []
            result_queues = []
    
    # Save to file
    filename = generate_filename()
    save_success = save_accounts_to_file(filename, created_accounts)
    
    # Update final status
    active_tasks[task_id]['status'] = 'completed'
    active_tasks[task_id]['filename'] = filename if save_success else None
    task_results[task_id] = {
        'accounts': created_accounts,
        'filename': filename if save_success else None,
        'total': count,
        'success': len(created_accounts),
        'failed': failed_count
    }

# --- ROUTES ---

@app.route('/')
def login():
    """Halaman login dengan kode akses"""
    return render_template('login.html')

@app.route('/auth', methods=['POST'])
def auth():
    """Proses autentikasi"""
    access_code = request.form.get('access_code', '')
    
    if access_code == ACCESS_CODE:
        session['authenticated'] = True
        return redirect(url_for('index'))
    else:
        return render_template('login.html', error='Kode akses salah!')

@app.route('/logout')
def logout():
    """Logout dan hapus session"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/app')
def index():
    """Halaman utama web app (dengan proteksi)"""
    if not session.get('authenticated'):
        return redirect(url_for('login'))
    
    return render_template('index.html', domains=DOMAINS)

@app.route('/create_accounts', methods=['POST'])
def create_accounts():
    """API untuk create accounts (dengan proteksi)"""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    data = request.json
    target_url = data.get('target_url')
    domain = data.get('domain')
    password = data.get('password')
    count = int(data.get('count', 1))
    
    # Generate task ID
    task_id = f"task_{int(time.time())}_{random.randint(1000, 9999)}"
    
    # Initialize task
    active_tasks[task_id] = {
        'target_url': target_url,
        'domain': domain,
        'password': password,
        'count': count,
        'total': count,
        'completed': 0,
        'failed': 0,
        'status': 'starting',
        'current_email': None,
        'start_time': datetime.now().isoformat()
    }
    
    # Start task in background
    thread = threading.Thread(
        target=create_accounts_batch,
        args=(task_id, target_url, domain, password, count)
    )
    thread.start()
    
    return jsonify({
        'success': True,
        'task_id': task_id
    })

@app.route('/task_status/<task_id>')
def task_status(task_id):
    """API untuk cek status task (dengan proteksi)"""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    if task_id in active_tasks:
        return jsonify({
            'success': True,
            'task': active_tasks[task_id]
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Task not found'
        })

@app.route('/download/<filename>')
def download_file(filename):
    """Download file (dengan proteksi)"""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    try:
        return send_file(filename, as_attachment=True)
    except:
        return jsonify({'success': False, 'error': 'File not found'})

@app.route('/task_results/<task_id>')
def get_task_results(task_id):
    """API untuk get task results (dengan proteksi)"""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    if task_id in task_results:
        return jsonify({
            'success': True,
            'results': task_results[task_id]
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Results not found'
        })

if __name__ == '__main__':
    # Run on all interfaces (0.0.0.0) untuk public access
    # Support Railway environment
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
