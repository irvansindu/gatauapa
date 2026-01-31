# CapCut Account Creator - Protected Web Setup

## 🔐 Web App dengan Kode Akses

### Files yang diperlukan:
1. **`web_app_protected.py`** - Web app dengan proteksi login
2. **`templates/login.html`** - Halaman login
3. **`templates/index.html`** - Dashboard (sudah ditambah logout)

## 🚀 Cara Setup:

### 1. Install Dependencies
```bash
pip install flask playwright
playwright install
```

### 2. Konfigurasi Kode Akses
Edit file `web_app_protected.py`:
```python
# Ganti kode akses sesuai keinginan
ACCESS_CODE = "capcut123"
# Atau pakai environment variable
ACCESS_CODE = os.environ.get('WEB_ACCESS_CODE', 'capcut123')
```

### 3. Jalankan Web App
```bash
python web_app_protected.py
```

### 4. Akses Web
- Buka browser: `http://localhost:5000` atau `http://YOUR_IP:5000`
- Masukkan kode akses: `capcut123`
- Klik "Masuk ke Dashboard"

## 🔒 Fitur Keamanan:

### 1. Session Protection
- ✅ Session dengan secret key
- ✅ Auto-logout setelah session expired
- ✅ Proteksi semua API routes

### 2. Access Control
- ✅ Login required untuk semua halaman
- ✅ API hanya bisa diakses setelah login
- ✅ Auto-redirect ke login jika belum authenticated

### 3. Secure Features
- ✅ Password input type (hidden)
- ✅ Session management
- ✅ Logout functionality

## 🌐 Access Routes:

### Public Routes:
- `/` - Halaman login
- `/auth` - Proses autentikasi (POST)

### Protected Routes:
- `/app` - Dashboard utama
- `/create_accounts` - API buat akun
- `/task_status/<task_id>` - API cek status
- `/download/<filename>` - Download file
- `/task_results/<task_id>` - API hasil
- `/logout` - Logout

## 📱 Cara Pakai:

### 1. Login Screen
- Akses: `http://localhost:5000`
- Masukkan kode akses
- Klik login

### 2. Dashboard
- Setelah login, redirect ke `/app`
- Gunakan seperti biasa
- Klik logout untuk keluar

### 3. Auto-Logout
- Session akan expired otomatis
- Bisa logout manual dengan tombol logout

## 🔧 Customization:

### Ganti Kode Akses:
```python
# Edit di web_app_protected.py
ACCESS_CODE = "KODE_BARU_ANDA"
```

### Atur Session Timeout:
```python
# Tambah di app config
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=1)
```

### Custom Login Page:
Edit `templates/login.html` untuk ubah tampilan.

## 🚀 Production Deployment:

### 1. Environment Variable
```bash
export WEB_ACCESS_CODE="kode_rahasia_anda"
export FLASK_SECRET_KEY="secret_key_panjang"
```

### 2. Nginx Setup
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3. SSL Certificate
```bash
sudo certbot --nginx -d yourdomain.com
```

## 📋 Keuntungan:

✅ **Aman** - Hanya orang dengan kode akses yang bisa masuk
✅ **Simple** - Tidak perlu database atau user management
✅ **Flexible** - Bisa ganti kode akses kapan saja
✅ **Professional** - Ada login dan logout system
✅ **Secure** - Session protection dan API protection

## 🎯 Next Steps:

1. **Ganti kode akses** dengan yang unik
2. **Test login** dengan kode baru
3. **Deploy ke VPS** dengan domain
4. **Share kode akses** hanya ke orang yang diizinkan

Web app sekarang aman dan hanya bisa diakses dengan kode akses! 🔐
