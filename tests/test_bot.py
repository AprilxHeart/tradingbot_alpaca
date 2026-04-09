"""
Basic tests for trading bot
Run with: python -m pytest tests/
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import Config
from data.database import Database
from risk.manager import RiskManager


def test_config_validation():
    """Test configuration validation"""
    # This will raise if config is invalid
    Config.validate()
    assert Config.ALPACA_API_KEY is not None
    assert Config.ALPACA_SECRET_KEY is not None


def test_database_initialization():
    """Test database initialization"""
    db = Database(":memory:")  # Use in-memory database - init_db is called in __init__
    
    # Test saving position
    position_id = db.save_position(
        symbol="TEST",
        side="BUY",
        qty=10,
        entry_price=100.0,
        stop_loss=97.0,
        take_profit=106.0,
        order_id="test_order_123",
        trade_id="test_trade_123"
    )
    
    assert position_id > 0
    
    # Test retrieving position
    position = db.get_open_position("TEST")
    assert position is not None
    assert position['symbol'] == "TEST"
    assert position['qty'] == 10


def test_risk_manager():
    """Test risk management calculations"""
    risk_mgr = RiskManager(
        max_risk_per_trade=0.02,
        stop_loss_pct=0.03,
        take_profit_pct=0.06,
        max_open_positions=10
    )
    
    # Test position size calculation
    account_value = 10000
    entry_price = 100
    stop_loss = 97
    
    qty = risk_mgr.calculate_position_size(account_value, entry_price, stop_loss)
    assert qty > 0
    
    # Test stop loss calculation
    sl = risk_mgr.calculate_stop_loss(100, 'BUY')
    assert sl == 97.0
    
    # Test take profit calculation
    tp = risk_mgr.calculate_take_profit(100, 'BUY')
    assert tp == 106.0
    
    # Test position limit
    can_open = risk_mgr.can_open_position(5, "TEST", None)
    assert can_open is True
    
    can_open = risk_mgr.can_open_position(10, "TEST", None)
    assert can_open is False


def test_trade_validation():
    """Test trade validation"""
    risk_mgr = RiskManager(0.02, 0.03, 0.06, 10)
    
    # Valid trade
    valid = risk_mgr.validate_trade("TEST", 10, 100, 10000)
    assert valid is True
    
    # Invalid quantity
    valid = risk_mgr.validate_trade("TEST", 0, 100, 10000)
    assert valid is False
    
    # Invalid price
    valid = risk_mgr.validate_trade("TEST", 10, 0, 10000)
    assert valid is False
    
    # Trade value exceeds account
    valid = risk_mgr.validate_trade("TEST", 1000, 100, 10000)
    assert valid is False


if __name__ == "__main__":
    print("Running tests...")
    test_config_validation()
    print("✓ Config validation passed")
    
    test_database_initialization()
    print("✓ Database initialization passed")
    
    test_risk_manager()
    print("✓ Risk manager passed")
    
    test_trade_validation()
    print("✓ Trade validation passed")
    
    print("\nAll tests passed!")
