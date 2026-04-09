# Deployment Guide

Complete guide for deploying the trading bot to a VPS for 24/7 operation.

## 📋 Prerequisites

- VPS with Ubuntu 20.04+ (recommended: 1GB RAM, 1 CPU)
- SSH access to VPS
- Alpaca API keys (paper or live)
- Basic Linux command line knowledge

## 🚀 Quick Deployment

### Option 1: Automated Setup

```bash
# SSH into your VPS
ssh user@your-vps-ip

# Download and run setup script
wget https://raw.githubusercontent.com/your-repo/deploy/setup_vps.sh
chmod +x setup_vps.sh
./setup_vps.sh
```

### Option 2: Manual Setup

#### 1. Prepare VPS

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3 python3-pip python3-venv git -y

# Create bot directory
sudo mkdir -p /opt/trading-bot
sudo chown $USER:$USER /opt/trading-bot
```

#### 2. Clone and Setup

```bash
# Clone repository
cd /opt
git clone <your-repo-url> trading-bot
cd trading-bot

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### 3. Configure

```bash
# Copy and edit configuration
cp .env.example .env
nano .env

# Add your Alpaca API credentials
# Set DRY_RUN=true for testing
```

#### 4. Test

```bash
# Activate virtual environment
source venv/bin/activate

# Check configuration
python cli.py config

# Run health check
python cli.py health

# Check status
python cli.py status

# Test run (dry run mode)
python cli.py run
```

## ⏰ Scheduling Options

### Option A: Cron Job (Recommended)

Best for running bot at specific times (e.g., market open).

```bash
# Edit crontab
crontab -e

# Add one of these lines:

# Run at 9:30 AM on weekdays (market open)
30 9 * * 1-5 cd /opt/trading-bot && /opt/trading-bot/venv/bin/python /opt/trading-bot/cli.py run >> /opt/trading-bot/logs/cron.log 2>&1

# Run every hour during market hours (9 AM - 4 PM)
0 9-16 * * 1-5 cd /opt/trading-bot && /opt/trading-bot/venv/bin/python /opt/trading-bot/cli.py run >> /opt/trading-bot/logs/cron.log 2>&1

# Health check at 9:00 AM
0 9 * * 1-5 cd /opt/trading-bot && /opt/trading-bot/venv/bin/python /opt/trading-bot/cli.py health >> /opt/trading-bot/logs/health.log 2>&1
```

### Option B: Systemd Service

Best for continuous operation.

```bash
# Install service
cd /opt/trading-bot
chmod +x deploy/install_service.sh
./deploy/install_service.sh

# Start service
sudo systemctl start trading-bot

# Check status
sudo systemctl status trading-bot

# View logs
sudo journalctl -u trading-bot -f

# Stop service
sudo systemctl stop trading-bot
```

## 📊 Monitoring

### View Logs

```bash
# Real-time monitoring
tail -f /opt/trading-bot/logs/trading_bot.log

# Last 100 lines
tail -n 100 /opt/trading-bot/logs/trading_bot.log

# Search for errors
grep ERROR /opt/trading-bot/logs/trading_bot.log

# View cron logs
tail -f /opt/trading-bot/logs/cron.log
```

### Check Status

```bash
cd /opt/trading-bot
source venv/bin/activate

# Account and market status
python cli.py status

# Open positions
python cli.py positions

# Health check
python cli.py health
```

### Database Inspection

```bash
# Install sqlite3
sudo apt install sqlite3

# Query database
sqlite3 /opt/trading-bot/data/trading_bot.db

# Useful queries:
SELECT * FROM positions WHERE status='OPEN';
SELECT * FROM trades ORDER BY created_at DESC LIMIT 10;
SELECT * FROM signals ORDER BY created_at DESC LIMIT 10;
```

## 🔒 Security Best Practices

### 1. Secure API Keys

```bash
# Restrict .env file permissions
chmod 600 /opt/trading-bot/.env

# Verify
ls -la /opt/trading-bot/.env
# Should show: -rw------- (only owner can read/write)
```

### 2. Firewall Setup

```bash
# Enable firewall
sudo ufw enable

# Allow SSH
sudo ufw allow ssh

# Check status
sudo ufw status
```

### 3. Regular Updates

```bash
# Update bot code
cd /opt/trading-bot
git pull
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Restart service if using systemd
sudo systemctl restart trading-bot
```

## 🔧 Troubleshooting

### Bot Not Running

```bash
# Check if process is running
ps aux | grep python

# Check lock file
ls -la /opt/trading-bot/data/bot.lock

# Remove stale lock
rm /opt/trading-bot/data/bot.lock

# Check cron logs
tail -f /opt/trading-bot/logs/cron.log
```

### API Connection Issues

```bash
# Test API connection
cd /opt/trading-bot
source venv/bin/activate
python cli.py health

# Check network
ping api.alpaca.markets

# Verify credentials
python cli.py config
```

### Database Issues

```bash
# Backup database
cp /opt/trading-bot/data/trading_bot.db /opt/trading-bot/data/trading_bot.db.backup

# Reset database (WARNING: deletes all data)
rm /opt/trading-bot/data/trading_bot.db
python cli.py run  # Will recreate database
```

### Permission Issues

```bash
# Fix ownership
sudo chown -R $USER:$USER /opt/trading-bot

# Fix permissions
chmod +x /opt/trading-bot/cli.py
chmod +x /opt/trading-bot/bot.py
```

## 📈 Performance Optimization

### 1. Log Rotation

```bash
# Install logrotate config
sudo nano /etc/logrotate.d/trading-bot
```

Add:
```
/opt/trading-bot/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0644 your_username your_username
}
```

### 2. Database Maintenance

```bash
# Vacuum database monthly
sqlite3 /opt/trading-bot/data/trading_bot.db "VACUUM;"

# Archive old trades
sqlite3 /opt/trading-bot/data/trading_bot.db "DELETE FROM trades WHERE created_at < date('now', '-90 days');"
```

## 🔄 Backup Strategy

### Automated Backup Script

```bash
# Create backup script
nano /opt/trading-bot/backup.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR="/opt/trading-bot/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup database
cp /opt/trading-bot/data/trading_bot.db $BACKUP_DIR/trading_bot_$DATE.db

# Backup logs
tar -czf $BACKUP_DIR/logs_$DATE.tar.gz /opt/trading-bot/logs/

# Keep only last 30 days
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

```bash
# Make executable
chmod +x /opt/trading-bot/backup.sh

# Add to crontab (daily at 6 AM)
0 6 * * * /opt/trading-bot/backup.sh >> /opt/trading-bot/logs/backup.log 2>&1
```

## 📧 Email Alerts (Optional)

### Setup Email Notifications

```bash
# Install mailutils
sudo apt install mailutils -y

# Create alert script
nano /opt/trading-bot/alert.sh
```

Add:
```bash
#!/bin/bash
cd /opt/trading-bot
source venv/bin/activate

# Run health check
if ! python cli.py health > /dev/null 2>&1; then
    echo "Trading bot health check failed!" | mail -s "Trading Bot Alert" your@email.com
fi
```

```bash
# Make executable
chmod +x /opt/trading-bot/alert.sh

# Add to crontab (check every hour)
0 * * * * /opt/trading-bot/alert.sh
```

## 🎯 Production Checklist

Before going live:

- [ ] Test with DRY_RUN=true for at least 1 week
- [ ] Verify all API credentials are correct
- [ ] Confirm risk management parameters
- [ ] Setup monitoring and alerts
- [ ] Configure log rotation
- [ ] Setup automated backups
- [ ] Test recovery from failures
- [ ] Document your strategy parameters
- [ ] Set appropriate position limits
- [ ] Verify market hours handling
- [ ] Test with small capital first

## 🆘 Emergency Procedures

### Stop All Trading Immediately

```bash
# Stop cron jobs
crontab -e
# Comment out all trading bot lines

# Stop systemd service
sudo systemctl stop trading-bot

# Remove lock file
rm /opt/trading-bot/data/bot.lock

# Close all positions manually via Alpaca dashboard
```

### Rollback to Previous Version

```bash
cd /opt/trading-bot
git log  # Find commit hash
git checkout <commit-hash>
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart trading-bot
```

## 📞 Support

For issues:
1. Check logs: `tail -f /opt/trading-bot/logs/trading_bot.log`
2. Run health check: `python cli.py health`
3. Review configuration: `python cli.py config`
4. Check Alpaca API status: https://status.alpaca.markets/

---

**Remember**: Always test thoroughly with paper trading before using real money!
