#!/bin/bash
# VPS Setup Script for Trading Bot

set -e

echo "=========================================="
echo "Trading Bot VPS Setup"
echo "=========================================="

# Update system
echo "Updating system..."
sudo apt update && sudo apt upgrade -y

# Install Python 3.10+
echo "Installing Python..."
sudo apt install python3 python3-pip python3-venv git -y

# Create bot directory
BOT_DIR="/opt/trading-bot"
echo "Creating bot directory at $BOT_DIR..."
sudo mkdir -p $BOT_DIR
sudo chown $USER:$USER $BOT_DIR

# Clone repository (update with your repo URL)
echo "Cloning repository..."
cd /opt
if [ -d "$BOT_DIR/.git" ]; then
    echo "Repository already exists, pulling latest..."
    cd $BOT_DIR
    git pull
else
    echo "Enter your repository URL:"
    read REPO_URL
    git clone $REPO_URL $BOT_DIR
    cd $BOT_DIR
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate and install dependencies
echo "Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Setup configuration
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file with your credentials"
    echo "Run: nano $BOT_DIR/.env"
else
    echo ".env file already exists"
fi

# Create necessary directories
mkdir -p logs data

# Set permissions
chmod +x cli.py bot.py

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit configuration: nano $BOT_DIR/.env"
echo "2. Test configuration: cd $BOT_DIR && source venv/bin/activate && python cli.py config"
echo "3. Run health check: python cli.py health"
echo "4. Test bot: python cli.py run"
echo "5. Setup cron job: crontab -e"
echo ""
echo "Example cron job (runs at 9:30 AM on weekdays):"
echo "30 9 * * 1-5 cd $BOT_DIR && $BOT_DIR/venv/bin/python $BOT_DIR/cli.py run >> $BOT_DIR/logs/cron.log 2>&1"
echo ""
