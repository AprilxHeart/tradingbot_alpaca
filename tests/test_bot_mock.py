"""Test bot with mock data"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Create mock data
dates = pd.date_range(end=datetime(2024, 11, 15), periods=90, freq='D')
np.random.seed(42)

# Generate realistic price data
base_price = 100
returns = np.random.normal(0.001, 0.02, len(dates))
prices = base_price * (1 + returns).cumprod()

df = pd.DataFrame({
    'open': prices * (1 + np.random.normal(0, 0.005, len(dates))),
    'high': prices * (1 + np.abs(np.random.normal(0.01, 0.005, len(dates)))),
    'low': prices * (1 - np.abs(np.random.normal(0.01, 0.005, len(dates)))),
    'close': prices,
    'volume': np.random.randint(1000000, 10000000, len(dates))
}, index=dates)

print("Mock Market Data")
print("=" * 60)
print(f"\nData shape: {df.shape}")
print(f"Date range: {df.index[0].date()} to {df.index[-1].date()}")
print(f"\nLast 5 days:")
print(df.tail())

# Test strategy
from strategy.signals import SignalGenerator

signal_gen = SignalGenerator(ema_short=10, ema_long=30, rsi_period=14, rsi_oversold=50)
signal = signal_gen.generate_signal(df, "TEST")

print(f"\n" + "=" * 60)
print(f"Signal Generated:")
print(f"  Symbol: TEST")
print(f"  Signal: {signal['signal']}")
print(f"  Price: ${signal['price']:.2f}")
if 'ema_short' in signal:
    print(f"  EMA Short: ${signal['ema_short']:.2f}")
    print(f"  EMA Long: ${signal['ema_long']:.2f}")
if 'rsi' in signal:
    print(f"  RSI: {signal['rsi']:.2f}")
print("=" * 60)

if signal['signal'] == 'BUY':
    print("\n✓ BUY signal detected! Bot would execute trade in live mode.")
elif signal['signal'] == 'SELL':
    print("\n✓ SELL signal detected! Bot would close position in live mode.")
else:
    print("\n○ HOLD - No actionable signal at this time.")

print("\nNote: This is mock data for testing. Real bot needs actual market data.")
print("To fix: Set Windows system clock to current date (2024) or wait for market hours.")
