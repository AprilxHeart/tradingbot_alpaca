"""
Configuration management for trading bot
"""
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration class"""
    
    # Alpaca API
    ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
    ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")
    ALPACA_BASE_URL = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets/v2")
    
    # Trading symbols
    SYMBOLS: List[str] = os.getenv("SYMBOLS", "GLD,NVDA,AMD,TSLA").split(",")
    
    # Strategy parameters
    EMA_SHORT = int(os.getenv("EMA_SHORT", "10"))
    EMA_LONG = int(os.getenv("EMA_LONG", "30"))
    RSI_PERIOD = int(os.getenv("RSI_PERIOD", "14"))
    RSI_OVERSOLD = float(os.getenv("RSI_OVERSOLD", "50"))
    
    # Risk management
    MAX_RISK_PER_TRADE = float(os.getenv("MAX_RISK_PER_TRADE", "0.02"))
    STOP_LOSS_PCT = float(os.getenv("STOP_LOSS_PCT", "0.03"))
    TAKE_PROFIT_PCT = float(os.getenv("TAKE_PROFIT_PCT", "0.06"))
    MAX_OPEN_POSITIONS = int(os.getenv("MAX_OPEN_POSITIONS", "10"))
    
    # Data settings
    DATA_PERIOD = os.getenv("DATA_PERIOD", "3mo")
    DATA_INTERVAL = os.getenv("DATA_INTERVAL", "1d")
    
    # Execution mode
    DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
    SKIP_MARKET_CHECK = os.getenv("SKIP_MARKET_CHECK", "false").lower() == "true"
    
    # Database
    DB_PATH = os.getenv("DB_PATH", "data/trading_bot.db")
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/trading_bot.log")
    
    # Retry settings
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    RETRY_DELAY = int(os.getenv("RETRY_DELAY", "5"))
    
    # Lock file
    LOCK_FILE = os.getenv("LOCK_FILE", "data/bot.lock")
    
    # Watchdog settings
    MAX_MEMORY_MB = int(os.getenv("MAX_MEMORY_MB", "500"))
    MAX_CONSECUTIVE_FAILURES = int(os.getenv("MAX_CONSECUTIVE_FAILURES", "5"))
    MAX_RUN_TIME_HOURS = int(os.getenv("MAX_RUN_TIME_HOURS", "168"))  # 1 week
    
    # Daemon settings
    RUN_INTERVAL_SECONDS = int(os.getenv("RUN_INTERVAL_SECONDS", "3600"))  # 1 hour
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        if not cls.ALPACA_API_KEY or not cls.ALPACA_SECRET_KEY:
            raise ValueError("ALPACA_API_KEY and ALPACA_SECRET_KEY must be set")
        
        if cls.MAX_RISK_PER_TRADE <= 0 or cls.MAX_RISK_PER_TRADE > 0.1:
            raise ValueError("MAX_RISK_PER_TRADE must be between 0 and 0.1")
        
        if cls.STOP_LOSS_PCT <= 0 or cls.STOP_LOSS_PCT > 0.2:
            raise ValueError("STOP_LOSS_PCT must be between 0 and 0.2")
        
        return True


config = Config()
