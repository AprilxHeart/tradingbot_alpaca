"""
Risk management system
"""
from typing import Optional, Dict
from core.logger import get_logger

logger = get_logger(__name__)


class RiskManager:
    """Manage trading risk"""
    
    def __init__(self, max_risk_per_trade: float, stop_loss_pct: float, 
                 take_profit_pct: float, max_open_positions: int):
        self.max_risk_per_trade = max_risk_per_trade
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        self.max_open_positions = max_open_positions
    
    def calculate_position_size(self, account_value: float, entry_price: float, 
                               stop_loss_price: float) -> int:
        """Calculate position size based on risk"""
        try:
            risk_amount = account_value * self.max_risk_per_trade
            price_risk = abs(entry_price - stop_loss_price)
            
            if price_risk == 0:
                logger.warning("Price risk is zero, cannot calculate position size")
                return 0
            
            position_size = int(risk_amount / price_risk)
            
            # Ensure at least 1 share
            position_size = max(1, position_size)
            
            logger.info(f"Position size calculated", 
                       account_value=account_value, 
                       risk_amount=risk_amount,
                       position_size=position_size)
            
            return position_size
            
        except Exception as e:
            logger.error(f"Error calculating position size: {str(e)}")
            return 0
    
    def calculate_stop_loss(self, entry_price: float, side: str) -> float:
        """Calculate stop loss price"""
        if side == 'BUY':
            return entry_price * (1 - self.stop_loss_pct)
        else:  # SELL
            return entry_price * (1 + self.stop_loss_pct)
    
    def calculate_take_profit(self, entry_price: float, side: str) -> float:
        """Calculate take profit price"""
        if side == 'BUY':
            return entry_price * (1 + self.take_profit_pct)
        else:  # SELL
            return entry_price * (1 - self.take_profit_pct)
    
    def can_open_position(self, current_positions: int, symbol: str, 
                         existing_position: Optional[Dict]) -> bool:
        """Check if new position can be opened"""
        
        # Check max positions
        if current_positions >= self.max_open_positions:
            logger.warning(f"Max positions reached", 
                         current=current_positions, 
                         max=self.max_open_positions)
            return False
        
        # Check if already holding this symbol
        if existing_position:
            logger.warning(f"Already holding position", symbol=symbol)
            return False
        
        return True
    
    def validate_trade(self, symbol: str, qty: int, price: float, 
                      account_value: float) -> bool:
        """Validate trade before execution"""
        
        if qty <= 0:
            logger.error(f"Invalid quantity", symbol=symbol, qty=qty)
            return False
        
        if price <= 0:
            logger.error(f"Invalid price", symbol=symbol, price=price)
            return False
        
        trade_value = qty * price
        
        # Check if trade value exceeds account value
        if trade_value > account_value:
            logger.error(f"Trade value exceeds account value", 
                        symbol=symbol, 
                        trade_value=trade_value,
                        account_value=account_value)
            return False
        
        return True
