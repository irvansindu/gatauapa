# CapCut Account Creator - Railway Deployment Guide

## 🚀 **Deploy ke Railway (Easy Setup)**

### **Step 1 - Prepare Files**

#### **1. Buat `requirements.txt` untuk Railway:**
```txt
flask==2.3.3
playwright==1.57.0
gunicorn==21.2.0
```

#### **2. Buat `Procfile` (Railway config):**
```
web: gunicorn web_app_protected:app --host 0.0.0.0 --port $PORT
```

#### **3. Update `web_app_protected.py` untuk Railway:**
```python
# Tambah di bagian atas
import os

# Update port untuk Railway
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
```

---

### **Step 2 - Upload ke GitHub**

#### **1. Buat GitHub Repository:**
```bash
# 1. Login ke GitHub
# 2. Create new repository: capcut-web-app
# 3. Upload semua files
```

#### **2. Git Commands:**
```bash
git init
git add .
git commit -m "Initial commit - CapCut Web App"
git branch -M main
git remote add origin https://github.com/username/capcut-web-app.git
git push -u origin main
```

---

### **Step 3 - Deploy ke Railway**

#### **1. Buat Railway Account:**
- 🌐 **Website**: [railway.app](https://railway.app)
- 📧 **Signup** dengan GitHub
- 💳 **Add payment method** (wajib untuk deploy)

#### **2. Deploy Project:**
1. **Login** ke Railway
2. **Click "New Project"**
3. **"Deploy from GitHub repo"**
4. **Pilih repository** `capcut-web-app`
5. **Click "Deploy Now"**

#### **3. Set Environment Variables:**
```bash
# Di Railway dashboard → Settings → Variables
WEB_ACCESS_CODE=capcut123
FLASK_ENV=production
PYTHON_VERSION=3.9
```

---

### **Step 4 - Configuration**

#### **1. Railway Automatic Setup:**
- ✅ **Auto detect** Python app
- ✅ **Auto install** requirements.txt
- ✅ **Auto assign** domain
- ✅ **Auto SSL** certificate

#### **2. Wait for Deployment:**
- ⏳ **Build time**: 2-5 menit
- ⏳ **Install Playwright**: 3-5 menit
- ✅ **Ready**: Web app live!

---

### **Step 5 - Access Web App**

#### **1. Railway Domain:**
```
https://your-app-name.railway.app
```

#### **2. Custom Domain (Optional):**
```bash
# 1. Go to Railway → Settings → Domains
# 2. Add custom domain: yourdomain.com
# 3. Update DNS: CNAME to railway.app
# 4. Auto SSL included
```

---

## 🔧 **Troubleshooting Railway**

### **Common Issues:**

#### **1. Build Failed - Playwright:**
```bash
# Solution: Tambah build script
# Buat file: scripts/install.sh
#!/bin/bash
playwright install chromium
```

#### **2. Port Error:**
```python
# Pastikan di web_app_protected.py:
port = int(os.environ.get('PORT', 5000))
app.run(host='0.0.0.0', port=port)
```

#### **3. Memory Limit:**
- **Free tier**: 512MB RAM
- **Paid tier**: 1GB+ RAM
- **Solution**: Upgrade plan jika memory error

---

## 💰 **Railway Pricing**

### **Free Tier:**
- ✅ **$0** - 500 hours/month
- ❌ **Sleeps after 15min inactivity**
- ❌ **Not suitable for production**

### **Paid Tier:**
- ✅ **$5/month** - No sleep
- ✅ **$10/month** - More resources
- ✅ **$20/month** - High performance

---

## 🎯 **Best Practices for Railway**

### **1. Optimize for Production:**
```python
# Di web_app_protected.py
app.config['ENV'] = 'production'
app.config['DEBUG'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'fallback')
```

### **2. Handle Railway Sleep:**
```python
# Add health check endpoint
@app.route('/health')
def health():
    return {'status': 'ok', 'timestamp': datetime.now().isoformat()}
```

### **3. Monitor Usage:**
- 📊 **Railway dashboard** - Monitor usage
- 📊 **Logs** - Check errors
- 📊 **Metrics** - Performance tracking

---

## 📱 **Client Access**

### **For Rental Clients:**
1. **Web URL**: `https://your-app.railway.app`
2. **Access Code**: `capcut123` (customizable)
3. **Features**: Full dashboard
4. **Support**: Help with setup

### **Custom Domain Setup:**
```bash
# 1. Client buat domain
# 2. Update DNS ke Railway
# 3. Auto SSL certificate
# 4. Professional appearance
```

---

## 🚀 **Railway vs Others**

### **Railway Advantages:**
- ✅ **Easy setup** - Git deploy
- ✅ **Auto SSL** - HTTPS included
- ✅ **Auto scaling** - Resource management
- ✅ **Good performance** - Fast response

### **Railway Limitations:**
- ❌ **Cost** - $5/month minimum
- ❌ **Playwright** - Heavy resource usage
- ❌ **Memory** - Need paid tier

---

## 📋 **Deployment Checklist**

### **Before Deploy:**
- ✅ **GitHub repo** created
- ✅ **requirements.txt** complete
- ✅ **Procfile** configured
- ✅ **Environment variables** set

### **After Deploy:**
- ✅ **Test web app** functionality
- ✅ **Test login** with access code
- ✅ **Test account creation** feature
- ✅ **Test file download**

### **Client Handoff:**
- ✅ **Web URL** provided
- ✅ **Access code** shared
- ✅ **User guide** included
- ✅ **Support contact** given

---

## 🎉 **Success Metrics**

### **What Works on Railway:**
- ✅ **Web interface** - Fast loading
- ✅ **Login system** - Secure access
- ✅ **Account creation** - Full functionality
- ✅ **File download** - Working properly

### **What to Monitor:**
- 📊 **Uptime** - Should be 99%+
- 📊 **Response time** - Under 2 seconds
- 📊 **Error rate** - Below 1%
- 📊 **User satisfaction** - Positive feedback

---

**Railway deployment siap! 🚀**

**Web app akan online dalam 5 menit!**
