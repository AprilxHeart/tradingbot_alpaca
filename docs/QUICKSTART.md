# Quick Start Guide

Get your trading bot running in 5 minutes!

## 🚀 Local Setup (Testing)

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure

```bash
# Copy example config
cp .env.example .env

# Edit with your Alpaca API keys
# Windows:
notepad .env
# Linux/Mac:
nano .env
```

Add your credentials:
```
ALPACA_API_KEY=your_key_here
ALPACA_SECRET_KEY=your_secret_here
```

### 3. Test

```bash
# Check configuration
python cli.py config

# Run health check
python cli.py health

# Check account status
python cli.py status
```

### 4. Run Bot (Dry Run)

```bash
# This won't place real orders (DRY_RUN=true by default)
python cli.py run
```

Check logs:
```bash
# Windows:
type logs\trading_bot.log
# Linux/Mac:
cat logs/trading_bot.log
```

## 📊 Understanding the Output

### Successful Run Example:
```
2024-01-15 09:30:15 | INFO | bot | Starting trading bot execution
2024-01-15 09:30:16 | INFO | bot | Health check passed | equity=100000.0
2024-01-15 09:30:17 | INFO | bot | Processing symbol | symbol=NVDA
2024-01-15 09:30:18 | INFO | data.market_data | Fetched 90 bars | symbol=NVDA
2024-01-15 09:30:19 | INFO | strategy.signals | BUY signal generated | symbol=NVDA
2024-01-15 09:30:20 | INFO | execution.broker | DRY RUN: Would place order | symbol=NVDA
```

## 🎯 Next Steps

### Go Live (Use Real Money)

⚠️ **WARNING**: Only after thorough testing!

1. Edit `.env`:
```
DRY_RUN=false
```

2. Run again:
```bash
python cli.py run
```

### Schedule Automatic Runs

#### Windows (Task Scheduler)
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., Daily at 9:30 AM)
4. Action: Start a program
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `C:\path\to\cli.py run`
   - Start in: `C:\path\to\project`

#### Linux/Mac (Cron)
```bash
crontab -e

# Add this line (runs at 9:30 AM on weekdays):
30 9 * * 1-5 cd /path/to/project && /path/to/venv/bin/python cli.py run
```

## 🔍 Monitoring

### Check Status Anytime
```bash
python cli.py status
```

### View Positions
```bash
python cli.py positions
```

### View Logs
```bash
# Real-time
tail -f logs/trading_bot.log

# Last 50 lines
tail -n 50 logs/trading_bot.log
```

## ⚙️ Customize Strategy

Edit `.env` to adjust:

```bash
# Symbols to trade
SYMBOLS=NVDA,AMD,TSLA

# Strategy parameters
EMA_SHORT=10
EMA_LONG=30

# Risk management
MAX_RISK_PER_TRADE=0.02  # 2% per trade
STOP_LOSS_PCT=0.03       # 3% stop loss
TAKE_PROFIT_PCT=0.06     # 6% take profit
MAX_OPEN_POSITIONS=5     # Max 5 positions
```

## 🆘 Troubleshooting

### "Cannot get account info"
- Check your API keys in `.env`
- Verify keys have trading permissions on Alpaca dashboard

### "Market is closed"
- Bot only trades when market is open
- Run during market hours (9:30 AM - 4:00 PM ET, Mon-Fri)

### "Another instance is already running"
- Remove lock file: `rm data/bot.lock` (Linux/Mac) or `del data\bot.lock` (Windows)

### No signals generated
- Check if you have enough historical data
- Verify symbols are valid
- Review strategy parameters

## 📚 Learn More

- [Full README](README_NEW.md) - Complete documentation
- [Deployment Guide](DEPLOYMENT.md) - VPS setup for 24/7 operation
- [Alpaca Docs](https://alpaca.markets/docs/) - API documentation

## ✅ Safety Checklist

Before going live:
- [ ] Tested with DRY_RUN=true for at least 1 week
- [ ] Verified API keys are correct
- [ ] Understood risk management settings
- [ ] Reviewed and adjusted position limits
- [ ] Tested with small capital first
- [ ] Setup monitoring and alerts
- [ ] Know how to stop the bot quickly

## 🛑 Emergency Stop

To stop all trading immediately:

1. Set `DRY_RUN=true` in `.env`
2. Remove any scheduled tasks/cron jobs
3. Close positions manually on Alpaca dashboard

---

**Happy Trading! 🚀**

Remember: Start small, test thoroughly, and never risk more than you can afford to lose.
