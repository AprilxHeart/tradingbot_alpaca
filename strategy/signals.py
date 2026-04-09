"""
Trading signal generation
"""
from typing import Optional, Dict
import pandas as pd
from strategy.indicators import calculate_ema, calculate_rsi
from core.logger import get_logger

logger = get_logger(__name__)


class SignalGenerator:
    """Generate trading signals based on strategy"""
    
    def __init__(self, ema_short: int, ema_long: int, rsi_period: int, rsi_oversold: float):
        self.ema_short = ema_short
        self.ema_long = ema_long
        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
    
    def generate_signal(self, df: pd.DataFrame, symbol: str) -> Optional[Dict]:
        """
        Generate trading signal based on EMA crossover and RSI
        Returns: {'signal': 'BUY'/'SELL'/'HOLD', 'price': float, 'indicators': dict}
        """
        try:
            if df is None or df.empty or len(df) < max(self.ema_long, self.rsi_period):
                logger.warning(f"Insufficient data for signal generation", symbol=symbol)
                return None
            
            # Calculate indicators
            df['ema_short'] = calculate_ema(df['close'], self.ema_short)
            df['ema_long'] = calculate_ema(df['close'], self.ema_long)
            df['rsi'] = calculate_rsi(df['close'], self.rsi_period)
            
            # Get latest values
            current_price = float(df['close'].iloc[-1])
            ema_short_current = float(df['ema_short'].iloc[-1])
            ema_long_current = float(df['ema_long'].iloc[-1])
            rsi_current = float(df['rsi'].iloc[-1])
            
            # Previous values for crossover detection
            ema_short_prev = float(df['ema_short'].iloc[-2])
            ema_long_prev = float(df['ema_long'].iloc[-2])
            
            indicators = {
                'ema_short': ema_short_current,
                'ema_long': ema_long_current,
                'rsi': rsi_current,
                'price': current_price
            }
            
            # Detect crossover
            bullish_cross = (ema_short_prev <= ema_long_prev) and (ema_short_current > ema_long_current)
            bearish_cross = (ema_short_prev >= ema_long_prev) and (ema_short_current < ema_long_current)
            
            signal = 'HOLD'
            
            # Buy signal: bullish crossover + RSI not overbought
            if bullish_cross and rsi_current < 70:
                signal = 'BUY'
                logger.info(f"BUY signal generated", symbol=symbol, price=current_price, 
                          ema_short=ema_short_current, ema_long=ema_long_current, rsi=rsi_current)
            
            # Sell signal: bearish crossover
            elif bearish_cross:
                signal = 'SELL'
                logger.info(f"SELL signal generated", symbol=symbol, price=current_price,
                          ema_short=ema_short_current, ema_long=ema_long_current, rsi=rsi_current)
            
            return {
                'signal': signal,
                'price': current_price,
                'indicators': indicators
            }
            
        except Exception as e:
            logger.error(f"Error generating signal: {str(e)}", symbol=symbol)
            return None
