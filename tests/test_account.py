"""Test Alpaca account and permissions"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from alpaca.trading.client import TradingClient

load_dotenv()

api_key = os.getenv("ALPACA_API_KEY")
secret_key = os.getenv("ALPACA_SECRET_KEY")

print("Testing Alpaca API Connection")
print("=" * 60)

try:
    client = TradingClient(api_key, secret_key, paper=True)
    
    # Get account info
    account = client.get_account()
    print("\n✓ Account Info:")
    print(f"  Account Number: {account.account_number}")
    print(f"  Status: {account.status}")
    print(f"  Equity: ${float(account.equity):,.2f}")
    print(f"  Cash: ${float(account.cash):,.2f}")
    print(f"  Buying Power: ${float(account.buying_power):,.2f}")
    print(f"  Trading Blocked: {account.trading_blocked}")
    print(f"  Pattern Day Trader: {account.pattern_day_trader}")
    
    # Check market status
    clock = client.get_clock()
    print(f"\n✓ Market Status:")
    print(f"  Is Open: {clock.is_open}")
    print(f"  Next Open: {clock.next_open}")
    print(f"  Next Close: {clock.next_close}")
    
    # Try to get positions
    positions = client.get_all_positions()
    print(f"\n✓ Positions: {len(positions)} open positions")
    
    print("\n" + "=" * 60)
    print("✓ API Connection Successful!")
    print("\nNote: Paper trading accounts may have limited historical data access.")
    print("Historical data might only be available for recent dates or require")
    print("a paid subscription for extended history.")
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    print(f"Error type: {type(e).__name__}")
