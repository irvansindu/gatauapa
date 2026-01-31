# CapCut Account Creator Bot - VPS Requirements

## System Requirements
- **OS**: Ubuntu 18.04+, CentOS 7+, Debian 9+
- **Python**: 3.7 or higher
- **RAM**: Minimum 2GB (4GB recommended)
- **Storage**: Minimum 5GB free space
- **Network**: Stable internet connection

## Dependencies (requirements.txt)
```
python-telegram-bot==22.6
playwright==1.57.0
```

## Installation Commands
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python & pip
sudo apt install -y python3 python3-pip python3-venv

# Install system dependencies for Playwright
sudo apt install -y \
    build-essential \
    libnss3-dev \
    libatk-bridge2.0-dev \
    libdrm2 \
    libxkbcommon-dev \
    libxcomposite-dev \
    libxdamage-dev \
    libxrandr-dev \
    libgbm-dev \
    libxss-dev \
    libasound2-dev

# Create virtual environment (optional)
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Make script executable
chmod +x start.sh

# Run the bot
./start.sh
```

## Panel VPS Setup
1. Upload files to `/home/username/bot/`
2. Extract if uploaded as zip
3. Run: `chmod +x start.sh`
4. Run: `./start.sh`

## Auto-start with PM2
```bash
# Install PM2
npm install -g pm2

# Create PM2 config
pm2 start start.sh --name capcut-bot

# Save PM2 config
pm2 save

# Setup PM2 startup
pm2 startup
```

## Troubleshooting
- **Permission denied**: Run `chmod +x start.sh`
- **Python not found**: Install Python3 with `sudo apt install python3`
- **Playwright issues**: Run `playwright install-deps`
- **Port blocked**: Check firewall settings
