# Production-Ready Alpaca Trading Bot

A robust, safe, and production-ready automated trading bot for 24/7 execution on VPS.

## ✨ Features

- ✅ **Idempotency** - Prevents duplicate orders
- ✅ **Error Handling** - Comprehensive error handling with retry logic
- ✅ **State Management** - SQLite database for persistent state
- ✅ **Risk Management** - Position sizing, stop loss, take profit
- ✅ **Logging** - Detailed logging of all operations
- ✅ **Dry Run Mode** - Test without real money
- ✅ **Process Lock** - Prevents multiple instances
- ✅ **Multi-Symbol** - Trade multiple assets simultaneously
- ✅ **CLI Interface** - Easy command-line management

## 🚀 Quick Start

```bash
# 1. Install dependencies
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
nano .env  # Add your Alpaca API keys

# 3. Test
python cli.py health
python cli.py status

# 4. Run (Dry Run)
python cli.py run
```

## 📁 Project Structure

```
.
├── bot.py              # Main bot orchestrator
├── cli.py              # CLI interface
├── config/             # Configuration
├── core/               # Logger, Lock, Watchdog
├── data/               # Database, Market data
├── execution/          # Broker interface
├── risk/               # Risk management
├── strategy/           # Indicators, Signals
├── tests/              # Tests
├── deploy/             # Deployment scripts
└── docs/               # Documentation
```

## 🎯 CLI Commands

```bash
python cli.py run        # Run bot once
python cli.py daemon     # Run continuously (24/7)
python cli.py status     # Show account status
python cli.py positions  # Show open positions
python cli.py health     # Health check
python cli.py config     # Show configuration
python cli.py watchdog   # Check watchdog status
```

## ⚙️ Configuration

Edit `.env` file:

```bash
# API Keys
ALPACA_API_KEY=your_key
ALPACA_SECRET_KEY=your_secret

# Symbols
SYMBOLS=GLD,NVDA,AMD,TSLA

# Strategy
EMA_SHORT=10
EMA_LONG=30

# Risk Management
MAX_RISK_PER_TRADE=0.02  # 2%
STOP_LOSS_PCT=0.03       # 3%
TAKE_PROFIT_PCT=0.06     # 6%
MAX_OPEN_POSITIONS=10

# Execution
DRY_RUN=true  # false for live trading
```

## 🖥️ VPS Deployment

```bash
# Install on VPS
cd /opt
git clone https://github.com/AprilxHeart/tradingbot_alpaca.git trading-bot
cd trading-bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env

# Setup Cron (runs daily at 9:30 AM)
crontab -e
# Add this line:
30 9 * * 1-5 cd /opt/trading-bot && /opt/trading-bot/venv/bin/python /opt/trading-bot/cli.py run >> /opt/trading-bot/logs/cron.log 2>&1
```

## 📊 Monitoring

```bash
# View logs in real-time
tail -f logs/trading_bot.log

# Check status
python cli.py status

# View positions
python cli.py positions
```

## 🛡️ Safety Features

1. **Idempotency** - Checks existing positions and orders before placing new ones
2. **Error Handling** - Retries all API calls with exponential backoff
3. **Risk Management** - Automatic position sizing, stop loss, take profit
4. **State Tracking** - Persistent database tracking
5. **Process Lock** - Prevents multiple instances

## 📚 Documentation

- [Quick Start Guide](docs/QUICKSTART.md) - Getting started
- [Deployment Guide](docs/DEPLOYMENT.md) - VPS deployment
- [Daemon Mode](docs/DAEMON_MODE.md) - Continuous operation 24/7

## 🔄 Daemon Mode (Continuous Operation)

For 24/7 continuous operation with auto-restart:

```bash
# Run daemon mode
python cli.py daemon

# Check watchdog
python cli.py watchdog

# Install systemd service
sudo cp deploy/trading-bot-daemon.service /etc/systemd/system/
sudo systemctl enable trading-bot-daemon
sudo systemctl start trading-bot-daemon
```

Features:
- ✅ Auto-restart on failures
- ✅ Memory leak prevention
- ✅ Health monitoring
- ✅ Graceful shutdown

## 🧪 Testing

```bash
# Run all tests
python run_tests.py

# Run specific test
python tests/test_bot.py

# Test with dry run
DRY_RUN=true python cli.py run
```

## ⚠️ Disclaimer

This software is for educational purposes only. Trading involves risk. Past performance does not guarantee future results. Use at your own risk.

---

**Built for safe, reliable automated trading** 🚀
