"""Test Alpaca data API"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime, timedelta
from dotenv import load_dotenv
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame

load_dotenv()

api_key = os.getenv("ALPACA_API_KEY")
secret_key = os.getenv("ALPACA_SECRET_KEY")

client = StockHistoricalDataClient(api_key=api_key, secret_key=secret_key)

# Test with SPY (most liquid ETF)
symbol = "SPY"
end_date = datetime(2024, 11, 15)  # Use older date
start_date = datetime(2024, 10, 1)

print(f"Testing {symbol} from {start_date.date()} to {end_date.date()}")
print("=" * 60)

# Try with IEX feed
try:
    print("\n1. Trying IEX feed...")
    request = StockBarsRequest(
        symbol_or_symbols=[symbol],
        timeframe=TimeFrame.Day,
        start=start_date,
        end=end_date,
        feed="iex"
    )
    bars = client.get_stock_bars(request)
    if bars and symbol in bars:
        df = bars[symbol].df
        print(f"✓ Success! Got {len(df)} bars")
        print(df.head())
    else:
        print("✗ No data returned")
except Exception as e:
    print(f"✗ Error: {e}")

# Try with SIP feed
try:
    print("\n2. Trying SIP feed...")
    request = StockBarsRequest(
        symbol_or_symbols=[symbol],
        timeframe=TimeFrame.Day,
        start=start_date,
        end=end_date,
        feed="sip"
    )
    bars = client.get_stock_bars(request)
    if bars and symbol in bars:
        df = bars[symbol].df
        print(f"✓ Success! Got {len(df)} bars")
        print(df.head())
    else:
        print("✗ No data returned")
except Exception as e:
    print(f"✗ Error: {e}")

# Try without specifying feed
try:
    print("\n3. Trying default feed...")
    request = StockBarsRequest(
        symbol_or_symbols=[symbol],
        timeframe=TimeFrame.Day,
        start=start_date,
        end=end_date
    )
    bars = client.get_stock_bars(request)
    if bars and symbol in bars:
        df = bars[symbol].df
        print(f"✓ Success! Got {len(df)} bars")
        print(df.head())
        print(f"\nLatest close price: ${df['close'].iloc[-1]:.2f}")
    else:
        print("✗ No data returned")
except Exception as e:
    print(f"✗ Error: {e}")
