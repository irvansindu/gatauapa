# CapCut Account Creator Web - Domain Setup Guide

## 🌐 Cara Setup Web dengan Domain Sendiri

### Method 1: Nginx Reverse Proxy (Recommended)
```bash
# Install Nginx
sudo apt install nginx

# Create config file
sudo nano /etc/nginx/sites-available/capcut-bot

# Add this config:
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

# Enable site
sudo ln -s /etc/nginx/sites-available/capcut-bot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Install SSL (optional but recommended)
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

### Method 2: Cloudflare Tunnel (Free & Easy)
```bash
# Install cloudflared
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# Login to Cloudflare
cloudflared tunnel login

# Create tunnel
cloudflared tunnel create capcut-bot

# Create config file
mkdir -p ~/.cloudflared
nano ~/.cloudflared/config.yml

# Add config:
tunnel: capcut-bot
credentials-file: ~/.cloudflared/[TUNNEL_ID].json

ingress:
  - hostname: yourdomain.com
    service: http://localhost:5000
  - service: http_status:404

# Run tunnel
cloudflared tunnel run capcut-bot
```

### Method 3: Subdomain Setup
```nginx
# For subdomain (bot.yourdomain.com)
server {
    listen 80;
    server_name bot.yourdomain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Method 4: Direct IP with Port
```bash
# If you want to use IP:PORT directly
# Just run the app and access: http://YOUR_IP:5000

# Make sure port 5000 is open in firewall
sudo ufw allow 5000
```

## 🔧 Web App Configuration

### Update web_app.py for production:
```python
# Already configured for public access:
app.run(host='0.0.0.0', port=5000, debug=False)
```

### Environment Setup:
```bash
# Set production environment
export FLASK_ENV=production
export FLASK_DEBUG=0

# Or modify web_app.py:
import os
os.environ['FLASK_ENV'] = 'production'
```

## 🚀 Auto-start with Systemd

### Create systemd service:
```bash
sudo nano /etc/systemd/system/capcut-web.service
```

```ini
[Unit]
Description=CapCut Account Creator Web
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/capcut-bot
Environment=FLASK_ENV=production
ExecStart=/home/ubuntu/capcut-bot/venv/bin/python web_app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl enable capcut-web
sudo systemctl start capcut-web
sudo systemctl status capcut-web
```

## 📋 Domain Requirements

### DNS Settings:
- **A Record**: `yourdomain.com` → `YOUR_SERVER_IP`
- **Optional**: `www.yourdomain.com` → `YOUR_SERVER_IP`
- **Subdomain**: `bot.yourdomain.com` → `YOUR_SERVER_IP`

### Firewall Settings:
```bash
# Allow HTTP/HTTPS
sudo ufw allow 80
sudo ufw allow 443

# Allow direct port (if needed)
sudo ufw allow 5000

# Allow Nginx
sudo ufw allow 'Nginx Full'
```

## 🌐 Access Options

1. **Domain**: `https://yourdomain.com`
2. **Subdomain**: `https://bot.yourdomain.com`
3. **IP Direct**: `http://YOUR_IP:5000`
4. **Cloudflare Tunnel**: `https://yourdomain.com`

## 🔒 SSL Certificate

### Let's Encrypt (Free):
```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### Auto-renewal:
```bash
# Test renewal
sudo certbot renew --dry-run

# Auto-renewal is already configured
```

## 📱 Mobile Access

Web app sudah responsive dan bisa diakses dari:
- 📱 **Mobile phones**
- 💻 **Desktop browsers**
- 📋 **Tablets**

## 🎯 Next Steps

1. **Choose method** (Nginx recommended)
2. **Setup domain DNS**
3. **Configure reverse proxy**
4. **Install SSL certificate**
5. **Test access**

Web app siap diakses dengan domain sendiri! 🚀
