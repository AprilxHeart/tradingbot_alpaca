"""
Legacy main.py - Use bot.py or cli.py instead

This file is kept for backward compatibility.
For production use, run: python cli.py run
"""
from dotenv import load_dotenv
import os

load_dotenv()

# Load from .env
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")
ALPACA_BASE_URL = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets/v2")

if __name__ == "__main__":
    print("=" * 60)
    print("⚠️  This is the legacy main.py file")
    print("=" * 60)
    print()
    print("For production use, please run:")
    print("  python cli.py run")
    print()
    print("Available commands:")
    print("  python cli.py health     - Check system health")
    print("  python cli.py status     - Show account status")
    print("  python cli.py positions  - Show open positions")
    print("  python cli.py config     - Show configuration")
    print("  python cli.py run        - Run the trading bot")
    print()
    print("=" * 60)
    
    # Quick account check
    try:
        from alpaca.trading.client import TradingClient
        
        trading_client = TradingClient(ALPACA_API_KEY, ALPACA_SECRET_KEY, paper=True)
        account = trading_client.get_account()
        
        print()
        print("Account Information:")
        print(f"  Equity: ${float(account.equity):,.2f}")
        print(f"  Cash: ${float(account.cash):,.2f}")
        print(f"  Buying Power: ${float(account.buying_power):,.2f}")
        print(f"  Trading Blocked: {account.trading_blocked}")
        print()
        print("✓ API connection successful!")
        print()
        
    except Exception as e:
        print()
        print(f"✗ Error connecting to Alpaca API: {str(e)}")
        print()
        print("Please check your .env file:")
        print("  ALPACA_API_KEY")
        print("  ALPACA_SECRET_KEY")
        print("  ALPACA_BASE_URL")
        print()
    
    print("=" * 60)
