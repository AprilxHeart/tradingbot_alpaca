#!/bin/bash
# Install systemd service for trading bot

set -e

echo "Installing trading bot systemd service..."

# Get current user
CURRENT_USER=$(whoami)

# Copy service file and replace username
sudo cp deploy/trading-bot.service /etc/systemd/system/
sudo sed -i "s/YOUR_USERNAME/$CURRENT_USER/g" /etc/systemd/system/trading-bot.service

# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable trading-bot

echo ""
echo "Service installed successfully!"
echo ""
echo "Commands:"
echo "  Start:   sudo systemctl start trading-bot"
echo "  Stop:    sudo systemctl stop trading-bot"
echo "  Status:  sudo systemctl status trading-bot"
echo "  Logs:    sudo journalctl -u trading-bot -f"
echo ""
