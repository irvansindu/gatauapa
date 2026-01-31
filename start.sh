#!/bin/bash

# CapCut Account Creator Bot - Linux VPS Setup
# ========================================

echo "========================================"
echo "   CapCut Account Creator Bot Setup"
echo "========================================"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed!"
    echo "Installing Python3..."
    
    # Ubuntu/Debian
    if command -v apt &> /dev/null; then
        sudo apt update
        sudo apt install -y python3 python3-pip
    # CentOS/RHEL
    elif command -v yum &> /dev/null; then
        sudo yum install -y python3 python3-pip
    # Other
    else
        echo "Please install Python3 manually"
        exit 1
    fi
fi

echo "✅ Python3 found: $(python3 --version)"

# Check if files exist
if [ ! -f "telegram_bot.py" ]; then
    echo "❌ telegram_bot.py not found!"
    exit 1
fi

if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt not found!"
    exit 1
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
python3 -m pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
python3 -m playwright install

# Create logs directory
mkdir -p logs

# Set permissions
chmod +x start.sh

echo
echo "========================================"
echo "✅ Setup completed!"
echo "========================================"
echo
echo "🚀 Starting CapCut Account Creator Bot..."
echo "📝 Logs will be saved to logs/bot.log"
echo "🛑 Press Ctrl+C to stop the bot"
echo "========================================"
echo

# Start the bot with logging
python3 telegram_bot.py 2>&1 | tee logs/bot.log
