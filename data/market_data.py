"""
Market data fetching with error handling
"""
import time
from datetime import datetime, timedelta
from typing import Optional, Dict
import pandas as pd
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from core.logger import get_logger

logger = get_logger(__name__)


class MarketDataClient:
    """Wrapper for Alpaca market data with retry logic"""
    
    def __init__(self, api_key: str, secret_key: str, max_retries: int = 3, retry_delay: int = 5):
        self.client = StockHistoricalDataClient(api_key=api_key, secret_key=secret_key)
        self.max_retries = max_retries
        self.retry_delay = retry_delay
    
    def get_bars(self, symbol: str, timeframe: TimeFrame, start: datetime, 
                 end: Optional[datetime] = None, limit: Optional[int] = None) -> Optional[pd.DataFrame]:
        """Get historical bars with retry logic"""
        for attempt in range(self.max_retries):
            try:
                request_params = StockBarsRequest(
                    symbol_or_symbols=[symbol],
                    timeframe=timeframe,
                    start=start,
                    end=end,
                    limit=limit
                )
                
                bars = self.client.get_stock_bars(request_params)
                
                if bars and symbol in bars:
                    df = bars[symbol].df
                    logger.info(f"Fetched {len(df)} bars", symbol=symbol, timeframe=str(timeframe))
                    return df
                else:
                    logger.warning(f"No data returned", symbol=symbol)
                    return None
                    
            except Exception as e:
                logger.error(f"Attempt {attempt + 1}/{self.max_retries} failed: {str(e)}", 
                           symbol=symbol, error=type(e).__name__)
                
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    logger.info(f"Retrying in {wait_time}s", symbol=symbol)
                    time.sleep(wait_time)
                else:
                    logger.error(f"All retry attempts failed", symbol=symbol)
                    return None
        
        return None
    
    def get_latest_price(self, symbol: str) -> Optional[float]:
        """Get latest price for symbol"""
        try:
            end = datetime.now()
            start = end - timedelta(days=1)
            
            df = self.get_bars(symbol, TimeFrame.Minute, start, end, limit=1)
            
            if df is not None and not df.empty:
                return float(df['close'].iloc[-1])
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get latest price: {str(e)}", symbol=symbol)
            return None
