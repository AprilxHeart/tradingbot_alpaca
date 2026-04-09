"""
Integration tests for the trading bot
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
os.environ['DRY_RUN'] = 'true'

from config.settings import config
from data.database import Database
from risk.manager import RiskManager
from strategy.indicators import calculate_ema, calculate_rsi
import pandas as pd
import numpy as np


def test_full_workflow():
    """Test complete workflow"""
    print("Testing full workflow...")
    
    # 1. Database - init_db is called in __init__
    db = Database(":memory:")
    
    # 2. Save position
    position_id = db.save_position(
        symbol="TEST",
        side="BUY",
        qty=10,
        entry_price=100.0,
        stop_loss=97.0,
        take_profit=106.0,
        order_id="test_order",
        trade_id="test_trade"
    )
    assert position_id > 0
    
    # 3. Get position
    position = db.get_open_position("TEST")
    assert position is not None
    assert position['symbol'] == "TEST"
    
    # 4. Risk management
    risk_mgr = RiskManager(0.02, 0.03, 0.06, 10)
    qty = risk_mgr.calculate_position_size(10000, 100, 97)
    assert qty > 0
    
    # 5. Indicators
    prices = pd.Series([100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110])
    ema = calculate_ema(prices, 5)
    assert len(ema) == len(prices)
    
    rsi = calculate_rsi(prices, 5)
    assert len(rsi) == len(prices)
    
    print("✓ Full workflow test passed")


def test_config_loading():
    """Test configuration loading"""
    print("Testing configuration...")
    
    assert config.ALPACA_API_KEY is not None
    assert config.ALPACA_SECRET_KEY is not None
    assert config.DRY_RUN is True
    assert config.MAX_RISK_PER_TRADE > 0
    assert config.STOP_LOSS_PCT > 0
    
    print("✓ Configuration test passed")


def test_database_operations():
    """Test database operations"""
    print("Testing database operations...")
    
    db = Database(":memory:")  # init_db is called in __init__
    
    # Test signal
    signal_id = db.save_signal("TEST", "BUY", 100.0)
    assert signal_id > 0
    
    signal = db.get_last_signal("TEST")
    assert signal is not None
    assert signal['signal_type'] == "BUY"
    
    # Test trade
    trade_id = db.save_trade(
        "TEST", "BUY", 10, 100.0,
        "order_123", "trade_123", "FILLED"
    )
    assert trade_id > 0
    
    # Test position close
    position_id = db.save_position(
        "TEST2", "BUY", 5, 200.0,
        194.0, 212.0, "order_456", "trade_456"
    )
    db.close_position(position_id)
    
    position = db.get_open_position("TEST2")
    assert position is None  # Should be closed
    
    print("✓ Database operations test passed")


def test_risk_calculations():
    """Test risk management calculations"""
    print("Testing risk calculations...")
    
    risk_mgr = RiskManager(0.02, 0.03, 0.06, 10)
    
    # Test stop loss
    sl_buy = risk_mgr.calculate_stop_loss(100, 'BUY')
    assert sl_buy == 97.0
    
    sl_sell = risk_mgr.calculate_stop_loss(100, 'SELL')
    assert sl_sell == 103.0
    
    # Test take profit
    tp_buy = risk_mgr.calculate_take_profit(100, 'BUY')
    assert tp_buy == 106.0
    
    tp_sell = risk_mgr.calculate_take_profit(100, 'SELL')
    assert tp_sell == 94.0
    
    # Test position size
    qty = risk_mgr.calculate_position_size(10000, 100, 97)
    assert qty > 0
    assert qty <= 100  # Reasonable size
    
    # Test validation
    valid = risk_mgr.validate_trade("TEST", 10, 100, 10000)
    assert valid is True
    
    invalid = risk_mgr.validate_trade("TEST", 0, 100, 10000)
    assert invalid is False
    
    print("✓ Risk calculations test passed")


def test_indicators():
    """Test technical indicators"""
    print("Testing indicators...")
    
    # Create sample data
    np.random.seed(42)
    prices = pd.Series(100 + np.cumsum(np.random.randn(100)))
    
    # Test EMA
    ema_short = calculate_ema(prices, 10)
    ema_long = calculate_ema(prices, 30)
    
    assert len(ema_short) == len(prices)
    assert len(ema_long) == len(prices)
    assert not ema_short.isna().all()
    
    # Test RSI
    rsi = calculate_rsi(prices, 14)
    assert len(rsi) == len(prices)
    
    # RSI should be between 0 and 100
    valid_rsi = rsi.dropna()
    assert (valid_rsi >= 0).all()
    assert (valid_rsi <= 100).all()
    
    print("✓ Indicators test passed")


if __name__ == "__main__":
    print("Running integration tests...\n")
    
    test_config_loading()
    test_database_operations()
    test_risk_calculations()
    test_indicators()
    test_full_workflow()
    
    print("\n✅ All integration tests passed!")
